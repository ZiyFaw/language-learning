import argparse,datetime,hashlib,json,pathlib,shutil,subprocess,sys
C=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content')
R=pathlib.Path('/workspace/mandarin-release-v2-511/content')
O=pathlib.Path('/tmp/mandarin-v2-overlay-511/content')
B=C/'staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b'
def read(p):return json.loads(p.read_text())
def rows(p):return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def write_rows(p,x):p.write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in x))
p=argparse.ArgumentParser();p.add_argument('job');p.add_argument('--reannotate',action='store_true');a=p.parse_args();d=B/a.job;env=read(d/'assignment.json')
sys.path.insert(0,str(R/'tools'));import production_queue as q,prepare_annotation_batch,batch_check,validate
q.validate_envelope(env);q.verify_hashes(C,env['input_hashes'])
source=d/'assets.jsonl';original=rows(source);assert set(x['id'] for x in original)==set(env['allocated_asset_ids'])
dest=d/'assembled';dest.mkdir(exist_ok=a.reannotate);target=dest/'assets.jsonl'
if not a.reannotate:shutil.copyfile(source,target)
tables={n:{} for n in ['lexicon.jsonl','senses.jsonl','patterns.jsonl','pronunciations.jsonl']}
lex_sources={}
for freeze in sorted((B/'frozen').glob('v2-*.json')):
    f=read(freeze);rp=C/f['review_report'];assert h(rp)==f['review_sha256'];review=read(rp)
    for raw,sha in review['reviewed_output_hashes'].items():
        path=C/raw if not raw.startswith('content/') else C.parent/raw
        assert h(path)==sha
        if path.name not in tables:continue
        lex_sources[path.relative_to(C).as_posix()]=sha
        for row in rows(path):
            prev=tables[path.name].get(row['id']);assert prev is None or prev==row
            tables[path.name][row['id']]=row
for name,delta in tables.items():
    baseline=rows(R/'data'/name);known={x['id'] for x in baseline}
    write_rows(O/'data'/name,[delta.get(x['id'],x) for x in baseline]+[x for id,x in delta.items() if id not in known])
prune=prepare_annotation_batch.prepare(C,str(dest.relative_to(C)),write=True)
cmd=[sys.executable,str(O/'tools/annotate.py'),'--batch',str(target),'--cedict',str(O/'research/lexical/snapshots/cedict-20261103.txt.gz')]
proc=subprocess.run(cmd,capture_output=True,text=True)
if proc.returncode:print(proc.stderr);raise RuntimeError('annotation failed')
report=batch_check.check(O,target)
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat();n=len(list(d.glob('mechanical-full-*.json')))+1
write(d/f'mechanical-full-{n}.json',report)
errors=report['validator']['issues'];field=report['field_issues'];context=report['contextual_findings']
records=[]
for row in rows(target):
    issues=[x for x in errors if x.get('severity')=='error' and x.get('asset_id') in [None,row['id']]]
    issues += [x for x in field if x.get('asset_id') in [None,row['id']]]
    issues += [x for x in context if x.get('asset_id') in [None,row['id']]]
    records.append({'asset_id':row['id'],'revision':row['revision'],'content_sha256':validate.content_hash(row),'passed':not issues,'issues':issues})
mechanical={'validator_sha256':h(R/'tools/validate.py'),'command':'Python API batch_check.check(disposable_overlay, owned_assembled_source); full unchanged-tool logs preserved','source':target.relative_to(C.parent).as_posix(),'source_sha256':h(target),'records':records}
write(d/f'mechanical-{n}.json',mechanical)
write(d/f'assembly-{n}.json',{'timestamp':stamp,'raw_author_source':source.relative_to(C).as_posix(),'raw_author_sha256':h(source),'assembled_source':target.relative_to(C).as_posix(),'assembled_sha256':h(target),'annotation_command':cmd,'prune':prune,'lexical_overlay_sources':lex_sources,'global_aggregate_files_committed':False,'semantic_source_policy':'Raw author source preserved; deterministic metadata assembly before initial independent review. No review/approval manufactured.'})
l=read(B/'v2-ledger.json');j=l['jobs'][a.job];j['state']='mechanical_validation';j['author_completed_at']=stamp;j['raw_author_sha256']=h(source);j['handoff_sha256']=h(d/'handoff.json');j['assembled_source']=target.relative_to(C).as_posix();j['assembled_sha256']=h(target);j['mechanical_report']=(d/f'mechanical-{n}.json').relative_to(C).as_posix();j['mechanical_passed']=all(x['passed'] for x in records);j['mechanical_at']=stamp;write(B/'v2-ledger.json',l)
print(json.dumps({'job':a.job,'passed':j['mechanical_passed'],'assets':len(records),'validator_errors':[x for x in errors if x.get('severity')=='error'],'field_issues':field,'contextual_findings_count':len(context),'context_summary':[{'asset_id':x.get('asset_id'),'code':x['code'],'field_path':x.get('field_path'),'surface':x.get('token',{}).get('surface',x.get('exception',{}).get('surface',x.get('surface'))),'message':x.get('message')} for x in context]},ensure_ascii=False,indent=2))
