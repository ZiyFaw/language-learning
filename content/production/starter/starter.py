#!/usr/bin/env python3
"""Central starter draft tooling. No human approval, publication or mastery grant.

The full-bank validator remains byte-identical. Its question-count rule alone
is replaced by this profile's stricter exactly-one rule; all other shared asset
checks run against the centrally versioned starter schema.
"""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'content/tools'))
import validate as common
import field_coverage

PROFILE = 'mandarin-starter-1.0.0'
RELEASE = 'mandarin-starter-20261106-v1'
TYPES = ('listening', 'reading', 'speaking', 'writing', 'introduction')
ASSIGNMENT = 'range-e000601-e000700'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n').encode()


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    """Never overwrite a frozen packet, revision, or audit artifact."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(encoded(value))


def inputs():
    return read(HERE / 'inputs' / (ASSIGNMENT + '.json'))


def pool(entry):
    matches = [p for p in read(HERE / 'reservations.json')['entry_pools'] if p['entry_id'] == entry]
    require(len(matches) == 1, 'entry is not centrally reserved')
    return matches[0]


def objective_hash(obj):
    return digest({k: v for k, v in obj.items() if k != 'review'})


def check_objective(obj):
    p = pool(obj['entry_id'])
    entry = next(r for r in inputs()['entries'] if r['id'] == obj['entry_id'])
    require(obj['sense']['id'] in p['sense_ids'] and obj['sense']['entry_id'] == entry['id'], 'unreserved sense')
    require(obj['pronunciation']['id'] in p['pronunciation_ids'], 'unreserved pronunciation')
    require(obj['patterns'] and len({r['id'] for r in obj['patterns']}) == len(obj['patterns']), 'patterns missing or duplicated')
    require(all(r['id'] in p['pattern_ids'] and r['sense_id'] == obj['sense']['id'] for r in obj['patterns']), 'unreserved/mismatched pattern')
    require(obj.get('meaning_en') and obj.get('usage_constraints') and obj.get('remaining_inventory') == 'unresolved', 'objective must preserve unfinished whole-entry inventory')
    rows = {r['row_sha256']: r for r in entry['lexical_candidates']}
    require(obj.get('source_evidence'), 'objective source evidence required')
    for evidence in obj['source_evidence']:
        require(evidence['row_sha256'] in rows and evidence['source_row'] == rows[evidence['row_sha256']]['source_row'], 'evidence differs from pinned source')
        require(hashlib.sha256(evidence['source_row'].encode()).hexdigest() == evidence['row_sha256'], 'source row checksum')
    require(any(rows[e['row_sha256']]['pinyin_numbered'] == obj['pronunciation']['pinyin_numbered'] for e in obj['source_evidence']), 'target reading differs from source evidence')
    author = obj['author']
    require(author['identity'] and author['requested_model'] and author['reasoning_effort'] == 'high' and 'actual_model' in author, 'lexical author provenance required')
    review = obj['review']
    require(review['objective_sha256'] == objective_hash(obj), 'stale objective screen')
    require(review['reviewer_identity'] and review['reviewer_identity'] != author['identity'], 'objective reviewer must be independent')
    require(review['decision'] == 'screened_for_starter' and review['reasoning_effort'] == 'high' and review['requested_model'] and 'actual_model' in review and review['reviewed_at'], 'objective screening evidence required')
    require(review.get('blocking_findings') == [], 'objective has blocking findings')
    return entry


def check_job(job, obj):
    p = pool(obj['entry_id'])
    require(job['objective_sha256'] == objective_hash(obj), 'job pins wrong objective')
    require(job.get('job_id') and job.get('author_identity') and job.get('requested_model') and 'actual_model' in job and job.get('reasoning_effort') in ('medium', 'high'), 'author job provenance missing')
    require(job['template_id'] in read(HERE / 'profile.json')['template_ids'], 'unknown exercise structure')
    require(set(job['allocations']) == set(TYPES), 'job requires five type allocations')
    for kind, allocated in job['allocations'].items():
        require(allocated['asset_id'] in p['asset_ids'] and f'-{kind}-' in allocated['asset_id'], 'unreserved asset/type')
        require(allocated['family_id'] in p['family_ids'], 'unreserved family')
    require(job['allocations']['reading']['family_id'] == job['allocations']['listening']['family_id'], 'receptive adaptation must share a family')


def u16(text):
    return len(text.encode('utf-16-le')) // 2


def annotate(text, segments, prefix, obj):
    """Offset assembly from author-supplied contextual segmentation; no sense choice."""
    require(isinstance(segments, list), 'annotation segments must be a list')
    tokens, at = [], 0
    for n, segment in enumerate(segments):
        surface = segment['surface']
        require(surface and isinstance(surface, str), 'empty annotation surface')
        while at < len(text) and text[at].isspace():
            at += 1
        require(text.startswith(surface, at), 'segments do not reproduce exact text')
        lexical = any(c.isalnum() for c in surface)
        eid = segment.get('entry_id')
        require(eid in (None, obj['entry_id']), 'support uses explicit contextual glosses; do not invent lexical mappings')
        if lexical:
            require(segment.get('gloss') and segment['gloss'] != 'UNRESOLVED' and segment.get('pinyin'), 'contextual gloss and pinyin required')
        if eid == obj['entry_id']:
            require(segment['pinyin'] == obj['pronunciation']['pinyin_numbered'], 'target token reading differs from frozen objective')
        tokens.append({'id': f'{prefix}-t{n+1}', 'surface': surface, 'start': u16(text[:at]), 'end': u16(text[:at+len(surface)]), 'entry_id': eid, 'gloss': segment.get('gloss'), 'pinyin': segment.get('pinyin'), 'annotation_status': 'author_contextual_pending_independent_review'})
        at += len(surface)
    require(not text[at:].strip(), 'unannotated text tail')
    return tokens


def assemble(obj, job, semantic):
    check_objective(obj)
    check_job(job, obj)
    require(set(semantic) == set(TYPES), 'semantic input must contain all five records')
    assets = []
    for kind in TYPES:
        item = copy.deepcopy(semantic[kind]); allocated = job['allocations'][kind]
        asset = {'id': allocated['asset_id'], 'revision': 1, 'dataset_version': 'zh-Hans-en-3000-0.1.0', 'production_profile': PROFILE, 'type': kind, 'entry_id': obj['entry_id'], 'sense_id': obj['sense']['id'], 'pattern_ids': [p['id'] for p in obj['patterns']], 'content_family_id': allocated['family_id'], 'source_refs': obj['sense']['source_refs'], 'text': item['text'], 'instructions': item['instructions'], 'payload': item['payload'], 'grammar_prerequisites': item['grammar_prerequisites'], 'status': {'generation': 'authored', 'mechanical': 'pending', 'model_review': 'pending', 'human_review': 'pending', 'publication': 'draft'}, 'lineage': {'supersedes': None, 'generator': 'ChatGPT', 'prompt_version': PROFILE}, 'provenance': {**{k: job[k] for k in ('job_id','author_identity','requested_model','actual_model','reasoning_effort','template_id')}, 'job_sha256': digest(job), 'objective_sha256': objective_hash(obj)}}
        text = asset['text']; payload = asset['payload']
        asset['tokens'] = annotate(text, item['segments'], asset['id'], obj)
        asset['field_annotations'] = []
        field_segments = {tuple(f['path']): f['segments'] for f in item['field_segments']}
        required_fields = field_coverage.discover_fields(asset)
        require(set(field_segments) == {tuple(p) for p, _ in required_fields}, 'field segmentation inventory differs from Chinese fields')
        for n, (path, value) in enumerate(required_fields):
            asset['field_annotations'].append({'path': path, 'text': value, 'offset_convention': 'UTF-16-half-open', 'tokens': annotate(value, field_segments[tuple(path)], asset['id']+f'-field{n}', obj)})
        asset['supporting_entry_ids'] = []
        asset['glossed_exceptions'] = [{'surface': t['surface'], 'gloss': t['gloss'], 'reason': 'Author contextual scaffold; independent review pending'} for t in asset['tokens'] if t['entry_id'] is None and any(c.isalnum() for c in t['surface'])]
        han = sum('\u3400' <= c <= '\u9fff' for c in text)
        asset['difficulty'] = {'reference_profile_id': 'foundation-scaffolded-v1', 'han_characters': han, 'estimated_seconds': round(han/3,2) if kind == 'listening' else None, 'assumptions': ['Explicit contextual scaffolds; no learner knowledge inferred from rank', 'Written draft only; 180 Han/minute estimate, no measured audio']}
        if kind in ('reading', 'listening'):
            for q in payload['questions']:
                quote = q['evidence_quote']; at = text.find(quote)
                require(quote and text.count(quote) == 1, 'answer evidence must be a unique exact substring')
                q['evidence_span'] = {'start': u16(text[:at]), 'end': u16(text[:at+len(quote)])}
        if kind == 'listening':
            payload['rate_han_per_minute'] = 180; payload['estimated_seconds'] = round(han/3,2); payload['audio_status'] = 'not_produced'
        if kind == 'reading':
            asset['adaptation_of'] = job['allocations']['listening']['asset_id']
        assets.append(asset)
    bundle = {'profile': PROFILE, 'objective': obj, 'job': job, 'assets': assets, 'history': [], 'audits': [], 'flags': []}
    errors = validate_bundle(bundle)
    require(not errors, '; '.join(errors))
    for a in assets:
        a['status']['mechanical'] = 'passed'
    return bundle


def validate_bundle(bundle):
    errors = []
    def check(ok, message):
        if not ok: errors.append(message)
    try:
        check(bundle['profile'] == PROFILE, 'wrong bundle profile')
        obj, job, assets = bundle['objective'], bundle['job'], bundle['assets']
        entry = check_objective(obj); check_job(job, obj)
        schema = read(HERE/'asset.schema.json')
        sources = common.rows_map(read(ROOT/'content/manifests/sources.json')['sources'])
        issues = common.validate_assets(assets, {entry['id']:entry}, {obj['sense']['id']:obj['sense']}, common.rows_map(obj['patterns']), sources, schema, 'zh-Hans-en-3000-0.1.0')
        # This explicit central profile replaces ONLY the old count rule.
        errors += [x['code']+': '+x['message'] for x in issues if x['severity']=='error' and x['code']!='question_count']
        errors += [x['code']+': '+x['message'] for x in field_coverage.check_assets(assets)]
        check(len(assets)==5 and {a['type'] for a in assets}==set(TYPES), 'exactly five records required')
        bytype = {a['type']:a for a in assets}
        grammar = {r['id'] for r in read(ROOT/'content/manifests/foundation.json')['grammar']}
        for a in assets:
            p = a['payload']; kind = a['type']; provenance = a['provenance']
            check(a['production_profile']==PROFILE, 'wrong asset profile')
            check(a['id']==job['allocations'][kind]['asset_id'] and a['content_family_id']==job['allocations'][kind]['family_id'], 'asset allocation differs from job')
            check(a['pattern_ids']==[p['id'] for p in obj['patterns']] and a['source_refs']==obj['sense']['source_refs'], 'objective dependency drift')
            check(provenance == {**{k:job[k] for k in ('job_id','author_identity','requested_model','actual_model','reasoning_effort','template_id')}, 'job_sha256':digest(job),'objective_sha256':objective_hash(obj)}, 'asset/job provenance drift')
            check(set(a['grammar_prerequisites']) <= grammar, 'unknown grammar prerequisite')
            han = sum('\u3400'<=c<='\u9fff' for c in a['text'])
            check(a['difficulty']['han_characters']==han and a['difficulty']['reference_profile_id']=='foundation-scaffolded-v1', 'wrong difficulty counts/profile')
            if kind in ('listening','reading'):
                check(50<=han<=70 and len(p['questions'])==1, 'starter requires 50–70 Han and one question')
                check([o['id'] for o in p['questions'][0]['options']]==list('ABC'), 'starter options must be A/B/C in order')
                component=next(c for c in read(ROOT/'content/production/components/receptive-directions-v1.json')['components'] if c['modality']==kind)
                check(a['instructions']==component['value'], 'receptive instructions must use pinned reviewed component')
            if kind=='listening':
                check(p['rate_han_per_minute']==180 and p['audio_status']=='not_produced', 'starter is an unaudited audio script')
            if kind=='speaking':
                check(a['text']==p['example_response']['zh'], 'speaking canonical text must be hidden example')
            for f in [{'text':a['text'],'tokens':a['tokens']}] + a['field_annotations']:
                at=0
                for t in f['tokens']:
                    check(not common.utf16_slice(f['text'],at,t['start']).strip(), 'annotation gap')
                    check(common.utf16_slice(f['text'],t['start'],t['end'])==t['surface'] and t['end']>t['start'], 'annotation span mismatch')
                    at=t['end']
                    if any(c.isalnum() for c in t['surface']):
                        check(bool(t.get('pinyin')) and bool(t.get('gloss')) and t['gloss']!='UNRESOLVED', 'unresolved contextual annotation')
                    check(t['entry_id'] in (None,entry['id']), 'unsupported token entry mapping')
                    if t['entry_id']==entry['id']:
                        check(t['surface']==entry['canonical_form'] and t['pinyin']==obj['pronunciation']['pinyin_numbered'], 'target token objective mismatch')
                check(not common.utf16_slice(f['text'],at,u16(f['text'])).strip(), 'annotation tail gap')
            check(any(t['entry_id']==entry['id'] for t in a['tokens']), 'target must be annotated with frozen entry and reading')
        listening, reading = bytype['listening'], bytype['reading']
        check(listening['text']==reading['text'] and listening['payload']['questions']==reading['payload']['questions'], 'adaptation passage/question mismatch')
        check(listening['content_family_id']==reading['content_family_id'] and reading.get('adaptation_of')==listening['id'], 'missing receptive family/adaptation link')
        check_history(bundle)
        require(len({f['id'] for f in bundle['flags']})==len(bundle['flags']), 'duplicate finding IDs')
        known={a['id'] for a in assets}
        for f in bundle['flags']:
            require(f['id'] and f['asset_id'] in known and type(f['revision']) is int and f['revision']>=1 and re.fullmatch('[0-9a-f]{64}',f['content_sha256']) and f['field'] and f['severity'] in ('blocking','review_required') and f['evidence'] and f['next_action'], 'finding must bind an asset revision and concrete concern')
            retained=assets+[a for h in bundle['history'] for a in h['assets']]
            require(any(a['id']==f['asset_id'] and a['revision']==f['revision'] and common.content_hash(a)==f['content_sha256'] for a in retained), 'finding refers to an unavailable revision')
    except (ValueError,KeyError,TypeError,IndexError,StopIteration,AttributeError) as exc:
        errors.append('invalid bundle: '+str(exc))
    return errors


def check_history(bundle):
    previous = None
    for snapshot in bundle['history']:
        require(set(snapshot)=={'objective','job','assets'}, 'invalid historical snapshot')
        require(snapshot['objective']==bundle['objective'], 'objective changes require explicit reconciliation/new pack')
        check_job(snapshot['job'], snapshot['objective'])
        if previous is not None:
            check_revision(previous, snapshot)
        else:
            require(all(a['revision']==1 and a['lineage']['supersedes'] is None for a in snapshot['assets']), 'history must begin at revision 1')
        require(all(a['provenance']['author_identity']==snapshot['job']['author_identity'] and a['provenance']['job_sha256']==digest(snapshot['job']) for a in snapshot['assets']), 'historical author provenance mismatch')
        previous=snapshot
    current = {k:bundle[k] for k in ('objective','job','assets')}
    if previous is None:
        require(all(a['revision']==1 and a['lineage']['supersedes'] is None for a in current['assets']), 'missing retained predecessor')
    else:
        check_revision(previous,current)


def check_revision(previous, current):
    old = {a['id']:a for a in previous['assets']}
    require(set(old)=={a['id'] for a in current['assets']}, 'revision changed stable asset identities')
    require(current['job'].get('predecessor_sha256')==digest(previous), 'repair job lacks exact predecessor')
    for a in current['assets']:
        p=old[a['id']]
        require(a['revision']==p['revision']+1 and a['lineage']['supersedes']==common.content_hash(p), 'revision predecessor hash mismatch')
        require(a['sense_id']==p['sense_id'] and a['entry_id']==p['entry_id'], 'silent objective reassignment')
        require(a['content_family_id']==p['content_family_id'], 'family change requires explicit central reconciliation')
        require(p['provenance']['job_sha256']==digest(previous['job']), 'historical author binding mismatch')


def revise(bundle, job, semantic):
    require(not validate_bundle(bundle), 'cannot revise invalid predecessor')
    previous={k:copy.deepcopy(bundle[k]) for k in ('objective','job','assets')}
    require(job.get('predecessor_sha256')==digest(previous), 'repair job must pin retained predecessor')
    result=assemble(bundle['objective'],job,semantic)
    old={a['id']:a for a in bundle['assets']}
    for a in result['assets']:
        a['revision']=old[a['id']]['revision']+1
        a['lineage']['supersedes']=common.content_hash(old[a['id']])
    result['history']=copy.deepcopy(bundle['history'])+[previous]
    result['flags']=copy.deepcopy(bundle['flags'])
    # Audit evidence is retained separately but cannot count against a new hash.
    result['audits']=copy.deepcopy(bundle['audits'])
    require(not validate_bundle(result), 'revision round trip failed')
    return result


def bindings(bundle):
    return {a['id']:{'revision':a['revision'],'content_sha256':common.content_hash(a)} for a in bundle['assets']}


def blind_packet(bundle, reviewer):
    require(not validate_bundle(bundle), 'mechanical validation required before audit')
    require(reviewer and reviewer not in authors(bundle), 'audit reviewer is not independent')
    items=[]
    for a in bundle['assets']:
        if a['type'] in ('listening','reading'):
            items.append({'asset_id':a['id'],'text':a['text'],'instructions':a['instructions'],'scenario':a['payload']['scenario'],'questions':[{k:q[k] for k in ('id','prompt','options')} for q in a['payload']['questions']]})
    return {'phase':'blind','reviewer_identity':reviewer,'bindings':bindings(bundle),'items':items}


def reveal_packet(bundle, blind, answers):
    require(blind==blind_packet(bundle,blind['reviewer_identity']), 'blind packet does not match current assets')
    require(answers['blind_sha256']==digest(blind) and answers['reviewer_identity']==blind['reviewer_identity'] and answers['recorded_at'], 'blind response binding missing')
    expected={(i['asset_id'],q['id']) for i in blind['items'] for q in i['questions']}
    responses=answers['answers']
    require(len(responses)==len(expected) and {(r['asset_id'],r['question_id']) for r in responses}==expected and all(r['answer'] in ('A','B','C') for r in responses), 'incomplete blind solve')
    return {'phase':'reveal','reviewer_identity':blind['reviewer_identity'],'blind_sha256':digest(blind),'answers_sha256':digest(answers),'bindings':bindings(bundle),'objective':bundle['objective'],'assets':bundle['assets']}


def authors(bundle):
    return {bundle['objective']['author']['identity'], bundle['job']['author_identity']} | {h['job']['author_identity'] for h in bundle['history']}


def audit_pass(bundle, audit):
    try:
        blind, answers, reveal, report = (audit[k] for k in ('blind','answers','reveal','report'))
        require(reveal==reveal_packet(bundle,blind,answers), 'stale audit reveal')
        require(report['reviewer_identity']==blind['reviewer_identity'] and report['reviewer_identity'] not in authors(bundle), 'self review')
        require(report['scope']=='starter_sample' and report['reasoning_effort']=='high' and report['requested_model'] and 'actual_model' in report and report['reviewed_at'], 'audit provenance/scope incomplete')
        require(report['reveal_sha256']==digest(reveal) and report['bindings']==bindings(bundle), 'stale audit hashes')
        require(report['flags_sha256']==digest(bundle['flags']), 'audit does not bind exact findings')
        decisions=report['decisions']
        require(len(decisions)==5 and {d['asset_id'] for d in decisions}==set(bindings(bundle)), 'audit must cover complete pack')
        require(all(d['decision']=='pass' and d.get('blocking_findings')==[] for d in decisions), 'audit blocks pack')
        require(set(report['resolved_flag_ids']) >= {f['id'] for f in bundle['flags']}, 'unresolved flagged cases')
        return True
    except (ValueError,KeyError,TypeError):
        return False


def sample_plan(entry_ids, valid_bundles, seed):
    require(isinstance(seed,str) and seed.strip(), 'recorded audit seed required')
    order=sorted(entry_ids,key=lambda e: hashlib.sha256((seed+'\0'+e).encode()).hexdigest())
    n=math.ceil(.10*len(entry_ids)); base=order[:n]
    eligible={b['objective']['entry_id']:b for b in valid_bundles}
    selected=[e for e in base if e in eligible]
    selected += [e for e in order[n:] if e in eligible][:max(0,n-len(selected))]
    # Deterministic extras cover every actual author identity and structure.
    for key in ('author_identity','template_id'):
        for value in sorted({b['job'][key] for b in valid_bundles}):
            if not any(eligible[e]['job'][key]==value for e in selected):
                selected.append(next(e for e in order if e in eligible and eligible[e]['job'][key]==value))
    flagged=[e for e in order if e in eligible and eligible[e]['flags']]
    return {'seed':seed,'required_base_count':n,'base_selected':base,'unavailable_selected':[e for e in base if e not in eligible],'sampled':selected,'flagged':flagged,'required_audit':sorted(set(selected+flagged))}


def delivery_report(bundles, seed):
    entries=inputs()['entry_ids']; seen=set(); valid=[]; states={e:'unstarted' for e in entries}; failures={}
    all_ids=set()
    for b in bundles:
        eid=b['objective']['entry_id']
        require(eid in entries and eid not in seen, 'duplicate or unassigned pack');seen.add(eid)
        ids={a['id'] for a in b['assets']}
        require(not all_ids.intersection(ids), 'asset ID collision between packs');all_ids.update(ids)
        errors=validate_bundle(b)
        if errors: states[eid]='blocked';failures[eid]=errors
        else: valid.append(b);states[eid]='partial'
    # Cross-pack reuse is also checked: adapters never manufacture fresh families.
    flat=[a for b in valid for a in b['assets'] if a['type'] in ('listening','reading')]
    for i,a in enumerate(flat):
        for other in flat[:i]:
            if a['entry_id']!=other['entry_id'] and common.SequenceMatcher(None,common.normalize_story(a['text']),common.normalize_story(other['text']),autojunk=False).ratio()>=.85:
                failures.setdefault(a['entry_id'],[]).append('cross-entry shared passage requires central family reconciliation')
                failures.setdefault(other['entry_id'],[]).append('cross-entry shared passage requires central family reconciliation')
    valid=[b for b in valid if b['objective']['entry_id'] not in failures]
    plan=sample_plan(entries,valid,seed)
    audited=[]
    for b in valid:
        eid=b['objective']['entry_id']; passed=any(audit_pass(b,a) for a in b['audits'])
        blocking=any(a.get('report',{}).get('bindings')==bindings(b) and any(d.get('decision')!='pass' or d.get('blocking_findings') for d in a.get('report',{}).get('decisions',[])) for a in b['audits'])
        if passed:audited.append(eid)
        if blocking:states[eid]='quarantined'
        elif eid in plan['required_audit'] and not passed:states[eid]='partial'
        elif any(a['status']['publication']=='quarantined' for a in b['assets']):states[eid]='quarantined'
        else:states[eid]='starter_complete'
    for eid in failures:states[eid]='blocked'
    # Missing sample evidence blocks the cohort claim, not just its sampled IDs.
    audit_complete=set(plan['required_audit'])<=set(audited)
    usable=[e for e,s in states.items() if s=='starter_complete'] if audit_complete else []
    if not audit_complete:
        states={e:('partial' if s=='starter_complete' else s) for e,s in states.items()}
    return {'profile':PROFILE,'assigned':100,'usable_starter_packs':len(usable),'usable_entry_ids':usable,'states':states,'failures':failures,'audit_plan':plan,'audit_complete':audit_complete,'audited_packs':len(audited),'authored_records':sum(len(b['assets']) for b in bundles),'mechanically_valid_records':5*len(valid),'audited_records':5*len(audited),'full_independent_approvals':0,'human_approvals':0,'initial_primary_ready':False,'full_reserve_ready':False,'publication_ready':False,'whole_entry_inventory_complete':False}


def package(directory, output, seed, ownership, release_commit):
    directory=Path(directory); output=Path(output)
    require(not output.exists(), 'delivery path must be new')
    paths=sorted(directory.glob('*.json'))
    require(paths, 'bundle directory is empty')
    bundles=[read(p) for p in paths]
    require(not any(p.is_symlink() for p in paths), 'bundle symlinks are not allowed')
    report=delivery_report(bundles,seed)
    require(ownership['assignment_id']==ASSIGNMENT and ownership['release_id']==RELEASE and ownership['run_id'] and re.fullmatch('[0-9a-f]{40}',ownership['claim_commit']), 'ownership binding incomplete')
    require(set(ownership)=={'assignment_id','release_id','run_id','claim_commit'}, 'do not put a token in delivery')
    inventory={}
    for path in paths:
        dest=output/'bundles'/path.name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(path.read_bytes());inventory['bundles/'+path.name]=file_hash(dest)
    require(re.fullmatch('[0-9a-f]{40}',release_commit), 'immutable release commit required')
    import subprocess
    # The supplied immutable release commit, never a moving worker HEAD.
    committed=subprocess.check_output(['git','-C',str(ROOT),'show',release_commit+':content/production/starter/release.json'])
    require(hashlib.sha256(committed).hexdigest()==file_hash(HERE/'release.json'), 'release checkout must have committed exact manifest')
    manifest={'manifest_version':'starter-1.0','release_id':RELEASE,'release_commit':release_commit,'release_manifest_sha256':file_hash(HERE/'release.json'),'assignment_id':ASSIGNMENT,'ownership':ownership,'files':inventory,'seed':seed,'report':report,'integration':'staging_only; full-bank integration and learner publication are not authorized'}
    save(output/'delivery.json',manifest)
    return {'manifest_sha256':file_hash(output/'delivery.json'),'report':report}


def validate_delivery(directory):
    directory=Path(directory).resolve();m=read(directory/'delivery.json')
    require(m['release_id']==RELEASE and m['manifest_version']=='starter-1.0' and re.fullmatch('[0-9a-f]{40}',m['release_commit']), 'wrong delivery release')
    require(m['release_manifest_sha256']==file_hash(HERE/'release.json'), 'release manifest mismatch')
    actual={p.relative_to(directory).as_posix() for p in (directory/'bundles').rglob('*') if p.is_file()}
    require(actual==set(m['files']), 'delivery contains missing or unlisted bundles')
    bundles=[]
    for name,sha in m['files'].items():
        path=directory/name
        require(re.fullmatch(r'bundles/[A-Za-z0-9_.-]+\.json',name) and not path.is_symlink() and path.resolve().is_relative_to(directory), 'unsafe delivery path')
        require(file_hash(path)==sha, 'delivery file hash mismatch')
        bundles.append(read(path))
    require(m['report']==delivery_report(bundles,m['seed']), 'delivery quantities/audit claims differ from evidence')
    require(m['assignment_id']==ASSIGNMENT and m['ownership']['assignment_id']==ASSIGNMENT and m['ownership']['release_id']==RELEASE, 'delivery ownership scope mismatch')
    require(set(m['ownership'])=={'assignment_id','release_id','run_id','claim_commit'} and m['ownership']['run_id'] and re.fullmatch('[0-9a-f]{40}',m['ownership']['claim_commit']), 'invalid ownership binding')
    require(m['integration']=='staging_only; full-bank integration and learner publication are not authorized', 'invalid integration status')
    return m['report']


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    for name in ('objective','validate','blind'):
        q=sub.add_parser(name);q.add_argument('input',type=Path)
        if name=='blind':q.add_argument('--reviewer',required=True);q.add_argument('--output',type=Path,required=True)
    for name in ('assemble','revise'):
        q=sub.add_parser(name);q.add_argument('input',type=Path);q.add_argument('--job',type=Path,required=True);q.add_argument('--semantic',type=Path,required=True);q.add_argument('--output',type=Path,required=True)
    q=sub.add_parser('reveal');q.add_argument('input',type=Path);q.add_argument('--blind',type=Path,required=True);q.add_argument('--answers',type=Path,required=True);q.add_argument('--output',type=Path,required=True)
    q=sub.add_parser('record-audit');q.add_argument('input',type=Path);q.add_argument('--audit',type=Path,required=True);q.add_argument('--output',type=Path,required=True)
    q=sub.add_parser('report');q.add_argument('directory',type=Path);q.add_argument('--seed',required=True)
    q=sub.add_parser('package');q.add_argument('directory',type=Path);q.add_argument('--output',type=Path,required=True);q.add_argument('--seed',required=True);q.add_argument('--ownership',type=Path,required=True);q.add_argument('--release-commit',required=True)
    q=sub.add_parser('delivery');q.add_argument('directory',type=Path)
    args=p.parse_args()
    try:
        import verify_release
        require(not verify_release.verify(), 'release verification failed; run verify_release.py for details')
        if args.command=='objective':check_objective(read(args.input));result={'valid':True}
        elif args.command=='validate':
            errors=validate_bundle(read(args.input));result={'valid':not errors,'errors':errors}
        elif args.command in ('assemble','revise'):
            result=(assemble if args.command=='assemble' else revise)(read(args.input),read(args.job),read(args.semantic));save(args.output,result);result={'output':str(args.output),'sha256':file_hash(args.output)}
        elif args.command=='blind':save(args.output,blind_packet(read(args.input),args.reviewer));result={'sha256':file_hash(args.output)}
        elif args.command=='reveal':save(args.output,reveal_packet(read(args.input),read(args.blind),read(args.answers)));result={'sha256':file_hash(args.output)}
        elif args.command=='record-audit':
            bundle=read(args.input);audit=read(args.audit)
            require(audit['report']['bindings']==bindings(bundle), 'audit must bind current assets')
            bundle['audits'].append(audit);save(args.output,bundle);result={'audit_pass':audit_pass(bundle,audit),'sha256':file_hash(args.output)}
        elif args.command=='report':result=delivery_report([read(p) for p in sorted(args.directory.glob('*.json'))],args.seed)
        elif args.command=='package':result=package(args.directory,args.output,args.seed,read(args.ownership),args.release_commit)
        else:result=validate_delivery(args.directory)
        print(json.dumps(result,ensure_ascii=False,indent=2));return result.get('valid') is False
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print(json.dumps({'valid':False,'error':str(exc)}));return 1


if __name__=='__main__':sys.exit(main())
