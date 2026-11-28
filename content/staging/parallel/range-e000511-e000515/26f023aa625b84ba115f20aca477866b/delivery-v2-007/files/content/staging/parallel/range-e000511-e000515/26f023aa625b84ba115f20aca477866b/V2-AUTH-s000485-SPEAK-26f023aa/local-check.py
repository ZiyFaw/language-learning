from pathlib import Path
import copy, datetime, hashlib, json, re
from jsonschema import Draft202012Validator
JOB=Path(__file__).resolve().parent
ROOT=JOB.parents[4]
ENV=json.loads((JOB/'assignment.json').read_text())
INPUTS=json.loads((JOB/'inputs.json').read_text())
ASSETS=[json.loads(line) for line in (JOB/'assets.jsonl').read_text().splitlines()]
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def fields(obj,path=()):
    if isinstance(obj,dict):
        for key,value in obj.items():
            if key=='author_support_glosses': continue
            here=path+(key,)
            if key in ('zh','mistake','correction') and isinstance(value,str): yield list(here),value
            elif key=='acceptable_patterns' and isinstance(value,list):
                for i,item in enumerate(value):
                    if isinstance(item,str): yield list(here+(i,)),item
            elif isinstance(value,(dict,list)): yield from fields(value,here)
    elif isinstance(obj,list):
        for i,item in enumerate(obj): yield from fields(item,path+(i,))
checks=[]
def check(name,ok,details):
    assert ok,(name,details)
    checks.append({'check':name,'result':'passed','details':details})
check('input_sha256_pins',all(sha(ROOT/path)==expected for path,expected in ENV['input_hashes'].items()),{'matched':len(ENV['input_hashes'])})
check('exact_allocations',[(a['id'],a['content_family_id']) for a in ASSETS]==[(a['asset_id'],a['family_id']) for a in INPUTS['allocated_assets']],{'quantity':3})
derived={'tokens','supporting_entry_ids','glossed_exceptions','difficulty'}
schema=json.loads((ROOT/'schemas/asset.schema.json').read_text())
projection=copy.deepcopy(schema);projection['required']=[k for k in schema['required'] if k not in derived]
errors=[f"{a['id']}: {e.message}" for a in ASSETS for e in Draft202012Validator(projection).iter_errors(a)]
check('semantic_author_schema_projection',not errors,{'errors':errors,'deferred_required_fields':sorted(derived),'scope':'Structural schema check only; original schema unchanged.'})
check('all_allocated_pattern_ids_and_no_others',set.union(*(set(a['pattern_ids']) for a in ASSETS))==set(ENV['pattern_ids']) and all(set(a['pattern_ids'])<=set(ENV['pattern_ids']) for a in ASSETS),'Pattern realization still requires independent review.')
counts={}
for a in ASSETS:
    aid=a['id'];p=a['payload'];fs=list(fields({'instructions':a['instructions'],'payload':p}));joined='\n'.join(v for _,v in fs)
    check(aid+':metadata',a['entry_id']=='e000511' and a['sense_id']=='s000485' and a['type']=='speaking' and a['revision']==1 and a['text']=='' and a['lineage']=={'supersedes':None,'generator':'gpt-6.1-sol','prompt_version':'production-envelope-0.2.0'} and a['status']=={'generation':'authored','mechanical':'pending','model_review':'pending','human_review':'pending','publication':'draft'},'Authored draft; checks and reviews pending.')
    check(aid+':derived_metadata_absent',not (derived|{'field_annotations','evidence_span','counts','duration'}) & set(a),'Coordinator-owned fields omitted.')
    pairs=[a['instructions'],p['scenario'],p['goal'],p['opening'],p['avoidance_redirection'],*p['roles'].values(),*p['opportunities'],*p['model_examples'],p['prepractice_support'],p['prepractice_grammar_notes']]
    check(aid+':bilingual_structure',all(isinstance(d,dict) and all(isinstance(d.get(k),str) and d[k].strip() for k in ('en','zh')) for d in pairs),{'bilingual_pairs':len(pairs)})
    check(aid+':fresh_prompts_and_hidden_models',len(p['opportunities'])>=3 and len({o['zh'] for o in p['opportunities']})==len(p['opportunities']) and p['acceptable_patterns']==[m['zh'] for m in p['model_examples']] and all(p['model_visibility'][k]=='post_attempt_only' for k in ('acceptable_patterns','common_mistakes','model_examples','pattern_explanations')),{'opportunities':len(p['opportunities']),'models':len(p['acceptable_patterns'])})
    prompts='\n'.join(d['zh'] for d in [a['instructions'],p['scenario'],p['opening'],*p['opportunities']])
    check(aid+':full_models_absent_before_attempt',not any(m in prompts for m in p['acceptable_patterns']),'Exact string check only; semantic leakage remains a review question.')
    model_strings=p['acceptable_patterns']+[m[k] for m in p['common_mistakes'] for k in ('mistake','correction')]
    check(aid+':chinese_model_failure_strings',all(re.search('[\u3400-\u9fff]',v) and not re.search('[A-Za-z]',v) for v in model_strings),'English explanations live in separate fields.')
    glosses=p['author_support_glosses'];forms={g['surface'] for g in glosses}|{'书'}
    check(aid+':gloss_integrity',len(glosses)==len({g['surface'] for g in glosses}) and all(g['surface'] in joined and g['gloss'].strip() for g in glosses),'Actual surface occurrence and unique local meanings checked.')
    missing=[]
    for path,value in fs:
        i=0
        while i<len(value):
            if not '\u3400'<=value[i]<='\u9fff': i+=1;continue
            match=next((s for s in sorted(forms,key=len,reverse=True) if value.startswith(s,i)),None)
            if match:i+=len(match)
            else:missing.append({'field_path':path,'context':value[max(0,i-3):i+4]});i+=1
    check(aid+':support_inventory_coverage',not missing,{'missing':missing,'scope':'Coverage against authored local scaffold forms, without assigning tokens or calling annotator. Does not establish contextual approval or learner knowledge.'})
    check(aid+':target_gloss_visibility',not any(g['surface']=='书' for g in glosses) and all(g['visibility']=='post_attempt_only' for g in glosses if g['surface'] in ('看书','读书')),'The target noun is not glossed; target-bearing whole-expression scaffolds are hidden.')
    texts={tuple(path):value for path,value in fs};occupied={}
    for o in a['annotation_overrides']:
        assert set(o)=={'field_path','surface','occurrence','pieces','reason','review_reference'}
        key=tuple(o['field_path']);value=texts[key]
        hits=[m.start() for m in re.finditer(re.escape(o['surface']),value)]
        assert len(hits)>=o['occurrence']>=1
        assert ''.join(o['pieces'])==o['surface'] and all(o['pieces'])
        begin=hits[o['occurrence']-1];end=begin+len(o['surface'])
        assert not any(begin<e and b<end for b,e in occupied.get(key,[]))
        occupied.setdefault(key,[]).append((begin,end))
    check(aid+':field_scoped_override_integrity',True,{'overrides':len(a['annotation_overrides']),'scope':'Field paths, occurrences, piece concatenation and nonoverlap only; no annotation performed.'})
    check(aid+':application_counting_ownership',all(s in p['closing_strategy'] for s in ['application alone','immediate repetition','assisted','turn limit']),'Correction and repeated responses remain assisted; application counts and terminates.')
    counts[aid]={'chinese_fields':len(fs),'glosses':len(glosses),'proposed_overrides':len(a['annotation_overrides'])}
report={'job_id':ENV['job_id'],'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'all_local_checks_passed':True,'inventory_counts':counts,'not_performed':['annotator','global validator','independent model review','human review','audio generation','publication'],'scope_limit':'Local deterministic structural checks do not establish acceptance, linguistic correctness, mastery or publication readiness.'}
(JOB/'local-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'passed_local_checks':len(checks),'inventory_counts':counts,'assets_sha256':sha(JOB/'assets.jsonl'),'report_sha256':sha(JOB/'local-checks.json')},indent=2))
