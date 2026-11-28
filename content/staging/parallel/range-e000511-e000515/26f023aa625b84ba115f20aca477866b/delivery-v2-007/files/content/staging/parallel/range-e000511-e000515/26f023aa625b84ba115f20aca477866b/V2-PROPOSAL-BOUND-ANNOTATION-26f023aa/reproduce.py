import pathlib,json,hashlib,copy,subprocess,sys,datetime
C=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content');R=pathlib.Path('/workspace/mandarin-release-v2-511/content');O=pathlib.Path('/tmp/mandarin-v2-overlay-511/content')
B=C/'staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b';D=B/'V2-PROPOSAL-BOUND-ANNOTATION-26f023aa'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def rows(p):return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
sys.path.insert(0,str(R/'tools'));import batch_check,production_queue as q
env=json.loads((D/'assignment.json').read_text());q.validate_envelope(env);q.verify_hashes(C,env['input_hashes'])
source=C/json.loads((D/'inputs.json').read_text())['source'];before=h(source);asset=next(x for x in rows(source) if x['id']=='a-000511-listening-004')
variants={key:copy.deepcopy(asset) for key in ['unchanged','answer_gloss','morphemic_proposal','false_whole_word_id']}
variants['answer_gloss']['payload']['author_support_glosses'].append({'surface':'情书','gloss':'love letter'})
mp=variants['morphemic_proposal'];mp['payload']['author_support_glosses'].append({'surface':'情','gloss':'romantic feeling or affection; bound constituent within the intact established word here'})
mp['payload']['segmentation_notes']='Diagnostic candidate only: token boundaries for qingshu are proposed as morphemic, not independent syntactic words. The intact established compound remains in the text; no arbitrary productive word formation or application mapping is licensed. Requires editorial adjudication under the unchanged contract.'
for field in [['text'],['payload','questions',0,'explanation','zh']]:
    mp.setdefault('annotation_overrides',[]).append({'field_path':field,'surface':'情书','occurrence':1,'pieces':['情','书'],'reason':'DIAGNOSTIC PROPOSAL ONLY: source-supported bound constituents within an intact established lexical word, not a claim of two independent syntactic words. Adjudicator must decide whether existing annotation contract can truthfully represent this.','review_reference':'V2-PROPOSAL-BOUND-ANNOTATION-26f023aa; not accepted production'})
results=[]
for name,a in variants.items():
    p=D/'fixtures'/name/'assets.jsonl';p.parent.mkdir(parents=True,exist_ok=False);p.write_text(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n')
    subprocess.run([sys.executable,str(O/'tools/annotate.py'),'--batch',str(p),'--cedict',str(O/'research/lexical/snapshots/cedict-20261103.txt.gz')],check=True,capture_output=True,text=True)
    if name=='false_whole_word_id':
        a=rows(p)[0]
        for t in a['tokens']:
            if t['surface']=='情书':t.update(entry_id='e000511',gloss=None)
        p.write_text(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n')
    rep=batch_check.check(O,p);write(p.parent/'mechanical-full.json',rep)
    errors=[x for x in rep['validator']['issues'] if x.get('severity')=='error'];passed=not errors and not rep['field_issues'] and not rep['contextual_findings']
    results.append({'case':name,'fixture_path':p.relative_to(C.parent).as_posix(),'fixture_sha256':h(p),'mechanical_passed':passed,'errors':errors,'context_findings':len(rep['contextual_findings']),'semantic_acceptance':False,'production_or_coverage_credit':False})
assert results[0]['mechanical_passed'] is False
assert results[1]['mechanical_passed'] is True
assert results[3]['mechanical_passed'] is False and any(e['code']=='token_form_mismatch' for e in results[3]['errors'])
assert h(source)==before
write(D/'regression-results.json',{'job_id':env['job_id'],'original_source':source.relative_to(C.parent).as_posix(),'original_sha256':before,'original_unchanged':True,'exact_release_commit':'ab5620589f0480211f6684fb8f068981c5f4a1d6','validator_sha256':h(R/'tools/validate.py'),'annotator_sha256':h(R/'tools/annotate.py'),'cases':results,'scope':'Disposable regression diagnostics using copied actual asset; no new asset revision, review or acceptance. Mechanical validity alone never decides the morphemic proposal or target dependence.'})
write(D/'handoff.json',{'job_id':env['job_id'],'worker_identity':env['worker_identity'],'model_actual':None,'producing_method':'deterministic Python with exact current release tools','results_sha256':h(D/'regression-results.json'),'completed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'next_action':'Independent editorial adjudication of actual representation alternatives; preserve current production source and all gate failures. No shared implementation changed.'})
print(json.dumps({'cases':[{k:r[k] for k in ['case','mechanical_passed','context_findings']} for r in results],'original_preserved':True}))
