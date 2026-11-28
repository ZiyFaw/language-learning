#!/usr/bin/env python3
"""Deterministic checks, inventory accounting, and publication gate. No linguistic approval."""
import argparse
import hashlib
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import json
from pathlib import Path
import re
import sys
import unicodedata

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
VERSION = 'mechanical-0.1.0'

def read_json(path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding='utf-8'))

def read_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]

def utf16_slice(text, start, end):
    """Reject negative/out-of-range offsets and splitting surrogate pairs."""
    if type(start) is not int or type(end) is not int or start < 0 or end < start:
        raise ValueError('invalid offset order or type')
    raw = text.encode('utf-16-le')
    if end * 2 > len(raw):
        raise ValueError('offset outside text')
    try:
        raw[:start*2].decode('utf-16-le')
        raw[end*2:].decode('utf-16-le')
        return raw[start*2:end*2].decode('utf-16-le')
    except UnicodeDecodeError as exc:
        raise ValueError('offset splits UTF-16 surrogate pair') from exc

def rows_map(rows):
    return {x['id']:x for x in rows if 'id' in x}

def source_id(ref):
    return ref if isinstance(ref, str) else ref.get('source_id',ref.get('id'))

def normalize_story(text):
    return ''.join(c.lower() for c in text if c.isalnum())

def lexical_forms(entry):
    forms={entry.get('canonical_form',entry.get('form'))}
    for form in entry.get('alternate_forms',[]):
        forms.add(form if isinstance(form,str) else form.get('form',form.get('text',form.get('written_form'))))
    return {s for s in forms if isinstance(s,str) and s}

def content_hash(asset):
    # Mutable workflow statuses are excluded; exact content and revision remain bound.
    data={k:v for k,v in asset.items() if k not in ('status','review_refs')}
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def qualified_review(asset,records):
    return any(r.get('asset_id')==asset.get('id') and r.get('revision')==asset.get('revision') and r.get('content_sha256')==content_hash(asset) and r.get('review_type')=='qualified_human_editorial' and r.get('decision')=='approved' and r.get('reviewer_identity') and r.get('qualification_evidence') and r.get('reviewed_at') and r.get('attestation_reference') for r in records)

def validate_reusable(document,scope,publication=False,reviews=None):
    result={};issues=[];seen=set()
    required={'free_conversation_topics':['title','opening','followups','recent_learning_binding','instructions','closing','termination'], 'feedback_templates':['kind','template','rendering_rule','slots_policy'], 'correction_guides':['kind','title','steps','learner_message','authority'], 'rubric_examples':['task','target','response','proposed_scores','content_explanation','usage_explanation','content_evidence','usage_evidence','reference_visibility','acceptable_variation']}
    for kind in scope.get('reusable',{}):
        records=document.get(kind,[]) if isinstance(document,dict) else []
        stats={'generated':0,'validated':0,'model_reviewed':0,'human_approved':0};result[kind]=stats
        if not isinstance(records,list):
            issues.append({'code':'reusable_schema','asset_id':None,'severity':'error','message':f'{kind} must be array'});continue
        for record in records:
            if not isinstance(record,dict):
                issues.append({'code':'reusable_schema','asset_id':None,'severity':'error','message':f'{kind} record must be object'});continue
            before=len(issues);rid=record.get('id');status=record.get('status',{})
            def bad(message):issues.append({'code':'reusable_schema','asset_id':rid,'severity':'error','message':message})
            if not rid or rid in seen:bad('Missing or duplicate reusable ID')
            seen.add(rid)
            if record.get('dataset_version')!=scope.get('dataset_version'):bad('Reusable dataset version mismatch')
            if type(record.get('revision')) is not int or record['revision']<1:bad('Positive revision required')
            if not isinstance(status,dict):bad('Status must be object');continue
            if status.get('generation')=='authored':stats['generated']+=1
            else:bad('Reusable record not authored')
            for field in required.get(kind,[]):
                nullable_evidence=kind=='rubric_examples' and field in ('content_evidence','usage_evidence')
                if field not in record or (record[field] is None and not nullable_evidence):bad(f'Missing {kind}.{field}')
                elif record[field] is None and nullable_evidence and not record.get('absence_policy'):
                    bad(f'Null {field} requires explicit absence_policy')
            def parity(obj):
                if isinstance(obj,dict):
                    if ('en' in obj or 'zh' in obj) and not (isinstance(obj.get('en'),str) and obj['en'] and isinstance(obj.get('zh'),str) and obj['zh']):bad('Bilingual field requires en and zh')
                    for value in obj.values():parity(value)
                elif isinstance(obj,list):
                    for value in obj:parity(value)
            parity(record)
            if publication or status.get('publication')=='published':
                if not qualified_review(record,reviews or []):bad('Qualified human review evidence required')
                if status.get('publication')!='published':bad('Reusable record is draft')
            if len(issues)==before:stats['validated']+=1
            if status.get('model_review') in ('passed','reviewed','failed','needs_revision','changes_required'):stats['model_reviewed']+=1
            if qualified_review(record,reviews or []):stats['human_approved']+=1
    return result,issues

def validate_assets(assets, lexicon, senses, patterns, sources, schema, dataset_version, publication=False, review_records=None):
    issues=[]
    def issue(code, asset, message, severity='error'):
        issues.append({'code':code,'asset_id':asset.get('id') if isinstance(asset.get('id'),(str,int,type(None))) else repr(asset.get('id')), 'severity':severity,'message':message})
    validator=Draft202012Validator(schema)
    review_records=review_records or []
    for a in assets:
        if not isinstance(a,dict):issue('schema',{},'Asset must be an object')
    assets=[a for a in assets if isinstance(a,dict)]
    counts=Counter(a.get('id') for a in assets if isinstance(a.get('id'),str))
    for dup,count in counts.items():
        if count>1:issue('duplicate_asset_id',{'id':dup},f'{count} records share ID')
    for asset in assets:
        schema_errors=list(validator.iter_errors(asset))
        for error in schema_errors:
            issue('schema',asset,f"{'/'.join(map(str,error.absolute_path))}: {error.message}")
        if any(e.validator=='type' for e in schema_errors):
            continue  # malformed containers cannot safely enter semantic traversal
        if asset.get('dataset_version')!=dataset_version:
            issue('dataset_version',asset,'Asset dataset version differs from scope')
        entry=lexicon.get(asset.get('entry_id'))
        sense=senses.get(asset.get('sense_id'))
        if entry is None:issue('unknown_entry',asset,'Unknown target entry')
        if sense is None:issue('unknown_sense',asset,'Unknown target sense')
        elif sense.get('entry_id')!=asset.get('entry_id'):issue('sense_entry_mismatch',asset,'Sense does not belong to target entry')
        if not asset.get('pattern_ids'):issue('missing_pattern',asset,'Target pattern IDs required')
        for pid in asset.get('pattern_ids',[]):
            pattern=patterns.get(pid)
            if pattern is None:issue('unknown_pattern',asset,f'Unknown pattern {pid}')
            elif pattern.get('sense_id')!=asset.get('sense_id'):issue('pattern_sense_mismatch',asset,f'Pattern {pid} belongs to another sense')
        for ref in asset.get('source_refs',[]):
            sid=source_id(ref)
            if sid not in sources:issue('unknown_source',asset,f'Unknown lexical source {sid}')
            elif publication and sources[sid].get('license') in (None,'unresolved','unknown'):
                issue('unresolved_license',asset,f'Source {sid} license unresolved')
        for sid in asset.get('supporting_entry_ids',[]):
            if sid not in lexicon:issue('unknown_support_entry',asset,f'Unknown support entry {sid}')
        for node in (entry,sense):
            if node and node.get('status') in ('withdrawn','quarantined'):
                issue('withdrawn_dependency',asset,'Target has withdrawn dependency')
        text=asset.get('text','')
        if not isinstance(text,str):continue
        tokens=asset.get('tokens',[])
        previous_end=0; tokenids=set()
        for tok in tokens:
            if not isinstance(tok,dict):continue
            tid=tok.get('id')
            if tid in tokenids:issue('duplicate_token_id',asset,f'Duplicate token {tid}')
            tokenids.add(tid)
            try:
                span=utf16_slice(text,tok.get('start'),tok.get('end'))
                if span!=tok.get('surface'):issue('token_surface',asset,f'Token {tid} differs from exact span')
                if tok.get('start',0)<previous_end:issue('token_overlap',asset,f'Token {tid} overlaps prior token')
                previous_end=tok.get('end',0)
            except (ValueError,TypeError) as exc:issue('token_offset',asset,f'Token {tid}: {exc}')
            eid=tok.get('entry_id')
            if eid and eid not in lexicon:issue('unknown_token_entry',asset,f'Token {tid} references unknown entry {eid}')
            elif eid:
                forms=lexical_forms(lexicon[eid])
                if not forms:issue('token_form_unresolved',asset,f'Entry {eid} has no canonical form evidence')
                elif tok.get('surface') not in forms:issue('token_form_mismatch',asset,f'Token {tid} surface is not a canonical/alternate form of {eid}')
            if eid and eid != asset.get('entry_id') and eid not in asset.get('supporting_entry_ids',[]):
                issue('undeclared_support',asset,f'Token {tid} is not declared support')
            if not eid and any(c.isalnum() for c in tok.get('surface','')) and not tok.get('gloss'):
                issue('unglossed_token',asset,f'Token {tid} lacks lexical resolution or gloss')
        if text and not tokens:issue('missing_tokens',asset,'Nonempty canonical text requires annotations')
        canonical=entry.get('canonical_form',entry.get('form')) if entry else None
        if canonical and isinstance(canonical,str) and asset.get('type')!='speaking' and canonical not in text:
            issue('target_absent',asset,'Canonical target form absent from assessed text; explicitly reviewed alternate/construction handling required')
        for tok in tokens:
            if tok.get('gloss')=='UNRESOLVED':issue('unresolved_annotation',asset,f"Token {tok.get('id')} gloss remains unresolved")
        for exception in asset.get('glossed_exceptions',[]):
            if exception.get('gloss')=='UNRESOLVED':issue('unresolved_annotation',asset,f"Exception {exception.get('surface')} gloss remains unresolved")
        payload=asset.get('payload',{})
        if not isinstance(payload,dict):continue
        kind=asset.get('type')
        if kind in ('reading','listening'):
            questions=payload.get('questions',[])
            if len(questions)!=3:issue('question_count',asset,'Exactly three questions required')
            if not any(q.get('target_dependent') is True for q in questions if isinstance(q,dict)):
                issue('target_question',asset,'At least one target-dependent question required')
            qids=set()
            for q in questions:
                if not isinstance(q,dict):continue
                qid=q.get('id')
                if qid in qids:issue('duplicate_question_id',asset,f'Duplicate question {qid}')
                qids.add(qid)
                options=q.get('options',[])
                oids=[o.get('id') for o in options if isinstance(o,dict)]
                if len(oids)!=len(set(oids)):issue('duplicate_option_id',asset,f'Question {qid} duplicate option')
                if q.get('answer') not in oids:issue('invalid_answer',asset,f'Question {qid} answer not in options')
                quote=q.get('evidence_quote','')
                if not quote or text.count(quote)!=1:issue('evidence_quote',asset,f'Question {qid}: evidence must be nonempty unique exact substring')
                span=q.get('evidence_span',{})
                try:
                    if utf16_slice(text,span.get('start'),span.get('end'))!=quote:
                        issue('evidence_span',asset,f'Question {qid}: offsets do not reproduce quote')
                except (ValueError,TypeError,AttributeError) as exc:issue('evidence_span',asset,f'Question {qid}: {exc}')
            if kind=='listening':
                turns=payload.get('turns',[])
                if '\n'.join(t.get('text','') for t in turns)!=text:issue('transcript_turns',asset,'Canonical transcript differs from newline-joined turns')
                speakerids={s.get('id') for s in payload.get('speakers',[]) if isinstance(s,dict)}
                if any(t.get('speaker') not in speakerids for t in turns):issue('unknown_speaker',asset,'Turn references undeclared speaker')
                rate=payload.get('rate_han_per_minute')
                han=sum('\u3400'<=c<='\u9fff' for c in text)
                if isinstance(rate,(int,float)) and rate>0:
                    expected=round(60*han/rate,2)
                    observed=payload.get('estimated_seconds')
                    if not isinstance(observed,(int,float)) or abs(observed-expected)>.1:issue('duration_estimate',asset,f'Estimate must be {expected} seconds from Han count and rate')
                    if not 15<=expected<=30:issue('duration_range',asset,f'Estimated speech duration {expected} outside 15–30 seconds','warning')
        if kind=='writing':
            if payload.get('reference_response')!=text:issue('reference_response',asset,'Canonical text differs from reference response')
            if payload.get('reference_visibility')!='post_submission_only':issue('reference_visibility',asset,'Reference must be hidden before submission')
        if kind=='introduction' and payload.get('example',{}).get('zh')!=text:
            issue('intro_example',asset,'Canonical text differs from example.zh')
        status=asset.get('status',{})
        if status.get('generation')!='authored':issue('not_authored',asset,'Generated templates/plans are not authored assets')
        if status.get('publication')=='published' or publication:
            if not qualified_review(asset,review_records):
                issue('human_review_evidence_required',asset,'No qualified-human approval record bound to immutable content hash and revision')
            if status.get('human_review')!='approved':issue('human_review_required',asset,'Publication requires recorded qualified human approval')
            if status.get('mechanical')!='passed':issue('mechanical_required',asset,'Publication requires mechanical pass')
            if status.get('model_review') not in ('passed','reviewed'):issue('model_review_required',asset,'Publication requires completed independent review')
            if status.get('publication')!='published':issue('draft_publication',asset,'Asset remains draft')
            if kind=='listening' and payload.get('audio_status')!='approved':issue('audio_required',asset,'Publication requires produced and approved audio')
    # Near-duplicate candidate search by shared character trigrams; avoids quadratic global scan.
    index=defaultdict(set); normalized=[]
    for i,asset in enumerate(assets):
        norm=normalize_story(asset.get('text','') if isinstance(asset.get('text'),str) else '')
        normalized.append(norm)
        if len(norm)<20 or asset.get('type') not in ('reading','listening'):continue
        grams={norm[j:j+3] for j in range(len(norm)-2)}
        candidates=Counter(k for gram in grams for k in index[gram])
        for j,shared in candidates.items():
            prior=assets[j]; other=normalized[j]
            if shared < min(len(grams),max(1,len(other)-2))*.45:continue
            ratio=SequenceMatcher(None,norm,other,autojunk=False).ratio()
            if ratio>=.85:
                same=asset.get('content_family_id')==prior.get('content_family_id')
                issue('near_duplicate_same_family' if same else 'near_duplicate_unlinked_family',asset,f"Similarity {ratio:.3f} to {prior.get('id')}; inspect family and quota eligibility",'warning' if same else 'error')
        for gram in grams:index[gram].add(i)
    return issues

def coverage_report(assets,lexicon,senses,patterns,scope,issues,reusable=None):
    reusable=reusable or {}
    assets=[a for a in assets if isinstance(a,dict) and isinstance(a.get('status'),dict) and isinstance(a.get('pattern_ids'),list)]
    invalid={i['asset_id'] for i in issues if i['severity']=='error'}
    counts=Counter(a.get('type') for a in assets if a.get('status',{}).get('generation')=='authored')
    per_entry=defaultdict(Counter);per_sense=defaultdict(Counter);valid=Counter();reviewed=Counter();human=Counter()
    families=defaultdict(set);patterns_covered=defaultdict(set)
    for a in assets:
        if a.get('status',{}).get('generation')!='authored':continue
        kind=a.get('type');per_entry[a.get('entry_id')][kind]+=1;per_sense[a.get('sense_id')][kind]+=1
        families[(a.get('sense_id'),kind)].add(a.get('content_family_id'))
        for p in a.get('pattern_ids',[]):patterns_covered[p].add(kind)
        if a.get('id') not in invalid:valid[kind]+=1
        if a.get('status',{}).get('model_review') in ('passed','reviewed','failed','needs_revision','changes_required'):reviewed[kind]+=1
        if a.get('status',{}).get('human_review')=='approved':human[kind]+=1
    quotas=scope.get('quotas',{}); rows=[];required=Counter();missing=Counter()
    byentry=defaultdict(list)
    for sid,s in senses.items():
        if s.get('curriculum_status') not in ('deferred','excluded'):byentry[s.get('entry_id')].append(sid)
    for eid in lexicon:
        sids=byentry[eid];n=max(1,len(sids))
        need={k:max(quotas.get(f'{k}_per_entry',12),quotas.get(f'{k}_per_sense',5)*n) for k in ('listening','reading')}
        need.update({k:quotas.get(f'{k}_per_sense',3 if k!='introduction' else 1)*n for k in ('speaking','writing','introduction')})
        for extra in scope.get('extra_requirements',[]):
            if extra.get('entry_id')==eid:need[extra['type']]+=extra['quantity']
        required.update(need); shortages={k:max(v-per_entry[eid][k],0) for k,v in need.items()};missing.update(shortages)
        sr=[]
        for sid in sids:
            req={k:quotas.get(f'{k}_per_sense',5 if k in ('listening','reading') else 1 if k=='introduction' else 3) for k in need}
            sr.append({'sense_id':sid,'required':req,'generated':dict(per_sense[sid]),'missing':{k:max(v-per_sense[sid][k],0) for k,v in req.items()},'distinct_receptive_families':{k:len(families[(sid,k)]) for k in ('listening','reading')}})
        rows.append({'entry_id':eid,'sense_inventory_resolved':bool(sids),'required':need,'generated':dict(per_entry[eid]),'missing':shortages,'senses':sr})
    minentries=scope.get('entry_count_required',len(lexicon));knownsense=len(senses)
    unallocated=max(0,minentries-len(lexicon))
    floor={k:quotas.get(f'{k}_per_entry',12) for k in ('listening','reading')}
    floor.update({k:quotas.get(f'{k}_per_sense',1 if k=='introduction' else 3) for k in ('speaking','writing','introduction')})
    required.update({k:v*unallocated for k,v in floor.items()});missing.update({k:v*unallocated for k,v in floor.items()})
    patternrows=[]
    for p,record in patterns.items():
        deferred=record.get('curriculum_status') in ('deferred','excluded')
        modalities=record.get('required_modalities',['listening','reading','speaking','writing']) if not deferred else []
        patternrows.append({'pattern_id':p,'required_modalities':modalities,'minimum_per_modality':1,'covered_modalities':sorted(patterns_covered[p]),'missing_modalities':sorted(set(modalities)-patterns_covered[p])})
    reuse={k:{'required':n,'generated':reusable.get(k,{}).get('generated',0),'validated':reusable.get(k,{}).get('validated',0),'model_reviewed':reusable.get(k,{}).get('model_reviewed',0),'human_approved':reusable.get(k,{}).get('human_approved',0),'missing':max(0,n-reusable.get(k,{}).get('generated',0))} for k,n in scope.get('reusable',{}).items()}
    complete=(len(lexicon)>=minentries and all(r['sense_inventory_resolved'] for r in rows) and not any(missing.values()) and all(not any(s['missing'].values()) for r in rows for s in r['senses']) and all(s['distinct_receptive_families'][k]>=5 for r in rows for s in r['senses'] for k in ('listening','reading')) and not any(r['missing_modalities'] for r in patternrows) and not any(r['missing'] or r['validated']<r['required'] for r in reuse.values()) and not invalid)
    return {'entries_required':minentries,'entries_catalogued':len(lexicon),'entries_with_sense_records':sum(bool(byentry[e]) for e in lexicon),'senses_catalogued':knownsense,'generated':dict(counts),'mechanically_valid':dict(valid),'model_reviewed_status':dict(reviewed),'human_approved_status':dict(human),'required_from_current_inventory':dict(required),'missing_from_current_inventory':dict(missing),'required_is_lower_bound':bool(unallocated) or any(not r['sense_inventory_resolved'] for r in rows),'unallocated_required_entries':unallocated,'reusable':reuse,'authored_scope_complete':complete,'per_entry':rows,'patterns':patternrows}

def run(root=ROOT,batch=None,publication=False):
    root=Path(root);scope=read_json(root/'manifests/scope.json',{})
    schema=read_json(root/'schemas/asset.schema.json',{})
    targetlexicon=rows_map(read_jsonl(root/'data/lexicon.jsonl'));lexicon={**rows_map(read_jsonl(root/'data/support-lexicon.jsonl')),**targetlexicon};senses=rows_map(read_jsonl(root/'data/senses.jsonl'));patterns=rows_map(read_jsonl(root/'data/patterns.jsonl'))
    registry=read_json(root/'manifests/sources.json',{'sources':[]});sources=rows_map(registry.get('sources',[]) if isinstance(registry,dict) else registry)
    paths=([Path(batch)] if Path(batch or '').is_file() else list((root/Path(batch)).rglob('assets.jsonl'))) if batch else list((root/'batches').rglob('assets.jsonl'))
    assets=[];parseissues=[]
    for path in sorted(paths):
        try: assets.extend(read_jsonl(path))
        except (ValueError,OSError) as exc:parseissues.append({'code':'parse_error','asset_id':None,'severity':'error','message':f'{path}: {exc}'})
    review_records=read_jsonl(root/'reviews/human.jsonl')
    issues=parseissues+validate_assets(assets,lexicon,senses,patterns,sources,schema,scope.get('dataset_version'),publication,review_records)
    reusable,reuseissues=validate_reusable(read_json(root/'batches/reusable/reusable.json',{}),scope,publication,review_records)
    issues.extend(reuseissues)
    safe_assets=[a for a in assets if isinstance(a,dict) and not any(e.validator=='type' for e in Draft202012Validator(schema).iter_errors(a))]
    for name,rows in [('lexicon',read_jsonl(root/'data/lexicon.jsonl')),('senses',read_jsonl(root/'data/senses.jsonl')),('patterns',read_jsonl(root/'data/patterns.jsonl'))]:
        for id,count in Counter(x.get('id') for x in rows).items():
            if count>1:issues.append({'code':'duplicate_lexical_id','asset_id':None,'severity':'error','message':f'{name} {id}: {count} duplicates'})
    for sid,source in sources.items():
        if not source.get('license') and source.get('selection_status',source.get('status')) not in ('candidate','rejected','not_selected'):
            issues.append({'code':'source_license_missing','asset_id':None,'severity':'error','message':f'{sid}: license metadata missing'})
    foundation=read_json(root/'manifests/foundation.json',{})
    grammarids={g['id'] for g in foundation.get('grammar',[])}
    for a in safe_assets:
        if a.get('entry_id') not in targetlexicon:issues.append({'code':'target_outside_scope','asset_id':a.get('id'),'severity':'error','message':'Supporting lexicon cannot expand target quotas'})
        for gid in a.get('grammar_prerequisites',[]):
            if gid not in grammarids:issues.append({'code':'unknown_grammar','asset_id':a.get('id'),'severity':'error','message':f'Unknown grammar prerequisite {gid}'})
        profile=a.get('difficulty',{}).get('reference_profile_id')
        if profile!=foundation.get('id'):issues.append({'code':'unknown_reference_profile','asset_id':a.get('id'),'severity':'error','message':f'Unknown reference learner profile {profile}'})
        for field in a.get('field_annotations',[]):
            try:
                actual_field=a
                for key in field['path']:actual_field=actual_field[key]
                if actual_field!=field['text']:raise ValueError('Annotated field differs from payload')
                previous=0
                for token in field['tokens']:
                    if utf16_slice(field['text'],token['start'],token['end'])!=token['surface']:raise ValueError('Field token offset/surface mismatch')
                    if utf16_slice(field['text'],previous,token['start']).strip():raise ValueError('Field annotation gap')
                    previous=token['end']
                    if token.get('entry_id') and token['entry_id'] not in lexicon:raise ValueError('Unknown field supporting entry')
                    if token.get('gloss')=='UNRESOLVED':raise ValueError('Unresolved field gloss')
                if utf16_slice(field['text'],previous,len(field['text'].encode('utf-16-le'))//2).strip():raise ValueError('Field annotation tail gap')
            except (ValueError,KeyError,TypeError,IndexError) as exc:issues.append({'code':'field_annotation','asset_id':a.get('id'),'severity':'error','message':str(exc)})
        if a.get('type')=='speaking' and not a.get('field_annotations'):issues.append({'code':'speaking_prompt_annotations','asset_id':a.get('id'),'severity':'error','message':'Speaking requires Chinese prompt field annotations'})
        text=a.get('text','')
        observed=a.get('difficulty',{}).get('han_characters')
        actual=sum('\u3400'<=c<='\u9fff' for c in text)
        if observed!=actual:issues.append({'code':'han_count','asset_id':a.get('id'),'severity':'error','message':f'Han count {observed} differs from {actual}'})
        # Annotated tokens must account for every non-whitespace character.
        spans=[]
        for t in a.get('tokens',[]):
            if type(t.get('start')) is int and type(t.get('end')) is int:spans.append((t['start'],t['end']))
        at=0
        for start,end in sorted(spans):
            try:
                if utf16_slice(text,at,start).strip():raise ValueError('unannotated non-whitespace gap')
            except ValueError as exc:issues.append({'code':'token_coverage','asset_id':a.get('id'),'severity':'error','message':str(exc)})
            at=end
        try:
            if utf16_slice(text,at,len(text.encode('utf-16-le'))//2).strip():raise ValueError('unannotated non-whitespace tail')
        except ValueError as exc:issues.append({'code':'token_coverage','asset_id':a.get('id'),'severity':'error','message':str(exc)})
    lexical_unresolved=[]
    for kind,records in [('entry',targetlexicon),('sense',senses),('pattern',patterns)]:
        for rid,record in records.items():
            if kind=='sense' and record.get('entry_id') not in lexicon:
                issues.append({'code':'orphan_sense','asset_id':None,'severity':'error','message':rid})
            if kind=='pattern' and record.get('sense_id') not in senses:
                issues.append({'code':'orphan_pattern','asset_id':None,'severity':'error','message':rid})
            for ref in record.get('source_refs',[]):
                if source_id(ref) not in sources:issues.append({'code':'unknown_lexical_source','asset_id':None,'severity':'error','message':f'{rid}: {source_id(ref)}'})
            for evidence in record.get('source_evidence',[]):
                if not isinstance(evidence,dict):
                    issues.append({'code':'lexical_evidence_shape','asset_id':None,'severity':'error','message':rid});continue
                line=evidence.get('line_text');expected=evidence.get('line_sha256_utf8_without_newline')
                if line is not None and expected and hashlib.sha256(line.encode('utf-8')).hexdigest()!=expected:
                    issues.append({'code':'lexical_evidence_checksum','asset_id':None,'severity':'error','message':rid})
                if evidence.get('source_id') not in sources:
                    issues.append({'code':'lexical_evidence_source','asset_id':None,'severity':'error','message':rid})
            for candidate in record.get('lexical_candidates',[]):
                row=candidate.get('source_row');expected=candidate.get('row_sha256')
                if row and expected and hashlib.sha256(row.encode('utf-8')).hexdigest()!=expected:
                    issues.append({'code':'dictionary_row_checksum','asset_id':None,'severity':'error','message':rid})
            if record.get('unresolved_claims') or record.get('sense_inventory_status')=='unresolved' or record.get('unresolved_issues') or record.get('status') in ('unresolved','pending_research') or record.get('editorial_status') in ('unresolved','pending_research'):
                lexical_unresolved.append(rid)
            if kind=='entry':
                freq=record.get('frequency',{})
                if isinstance(freq,dict) and freq.get('dataset_version') and freq['dataset_version']!=scope.get('frequency_dataset_version',freq['dataset_version']):
                    issues.append({'code':'frequency_version','asset_id':None,'severity':'error','message':rid})
                mappings=record.get('hsk_mappings',[])
                for mapping in mappings:
                    if not mapping.get('edition') or not mapping.get('status'):
                        issues.append({'code':'hsk_edition_status','asset_id':None,'severity':'error','message':f'{rid}: mapping needs edition and explicit status'})
                    if mapping.get('status')=='unresolved':lexical_unresolved.append(rid)
    mappings=read_jsonl(root/'data/hsk-mappings.jsonl');hsk_unresolved=[]
    for mapping in mappings:
        rid=mapping.get('id');eid=mapping.get('entry_id')
        if eid not in lexicon:issues.append({'code':'hsk_unknown_entry','asset_id':None,'severity':'error','message':str(rid)})
        if not mapping.get('framework_id') or mapping.get('status') not in ('resolved','listed','not_listed','unresolved'):
            issues.append({'code':'hsk_version_status','asset_id':None,'severity':'error','message':f'{rid}: edition-specific framework and explicit mapping status required'})
        if mapping.get('status')=='unresolved':hsk_unresolved.append(rid)
        if mapping.get('status') in ('resolved','listed','not_listed') and not mapping.get('source_refs'):
            issues.append({'code':'hsk_evidence_missing','asset_id':None,'severity':'error','message':f'{rid}: factual listed/not-listed mapping needs inspected source evidence'})
        for ref in mapping.get('source_refs',[]):
            if source_id(ref) not in sources:issues.append({'code':'hsk_source_missing','asset_id':None,'severity':'error','message':str(rid)})
    expected_frequency=scope.get('frequency_dataset_version')
    if lexicon and not expected_frequency:
        issues.append({'code':'frequency_pin_missing','asset_id':None,'severity':'error','message':'Scope must specify frequency_dataset_version to validate imported ranking consistency'})
    for eid,entry in lexicon.items():
        freq=entry.get('frequency',{})
        if not isinstance(freq,dict) or not freq.get('dataset_version') or not freq.get('source_id'):
            issues.append({'code':'frequency_record_missing','asset_id':None,'severity':'error','message':eid})
    coverage=coverage_report(safe_assets,targetlexicon,senses,patterns,scope,issues,reusable)
    coverage['hsk_mapping_records']=len(mappings)
    coverage['unresolved_hsk_mappings']=len(hsk_unresolved)
    if publication and hsk_unresolved:
        issues.append({'code':'hsk_unresolved_publication','asset_id':None,'severity':'error','message':f'{len(hsk_unresolved)} HSK mappings unresolved; release includes HSK metadata'})
    coverage['unresolved_lexical_record_ids']=sorted(set(lexical_unresolved))
    coverage['source_pin_status']=scope.get('source_pin_status','missing')
    coverage['sense_inventory_status']=scope.get('sense_inventory_status','missing')
    if scope.get('source_pin_status') in (None,'pending') or scope.get('sense_inventory_status') in (None,'pending_research') or lexical_unresolved:
        coverage['authored_scope_complete']=False
    if publication and (not coverage['authored_scope_complete'] or not sources):
        issues.append({'code':'incomplete_publication_scope','asset_id':None,'severity':'error','message':'Publication scope or source evidence remains incomplete'})
    report={'validator_version':VERSION,'dataset_version':scope.get('dataset_version'),'checked_files':[str(p.relative_to(root)) if p.is_relative_to(root) else str(p) for p in paths],'asset_count':len(assets),'mechanical_checks_passed':not any(i['severity']=='error' for i in issues),'publication_requested':publication,'publication_approved':False,'semantic_checks':'Not established by mechanical checks: Mandarin naturalness, target-sense correctness, English/Chinese equivalence, answer sufficiency, semantic diversity, lexical claims and human approval require separate review.','issues':issues,'coverage':coverage}
    out=root/'reports/mechanical.json';out.parent.mkdir(exist_ok=True);out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('asset_count','mechanical_checks_passed','publication_requested')},ensure_ascii=False))
    print(json.dumps({'authored_scope_complete':coverage['authored_scope_complete'],'issue_count':len(issues),'generated':coverage['generated']},ensure_ascii=False))
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',type=Path,default=ROOT);parser.add_argument('--batch');parser.add_argument('--publication',action='store_true');args=parser.parse_args()
    report=run(args.root,args.batch,args.publication)
    sys.exit(0 if report['mechanical_checks_passed'] and (not args.publication or report['coverage']['authored_scope_complete']) else 1)
