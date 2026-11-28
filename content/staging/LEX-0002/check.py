"""Check the staged lexical proposal without changing canonical files."""
import gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'staging/LEX-0002'
sha=lambda b:hashlib.sha256(b).hexdigest()
job=json.loads((ROOT/'production/jobs/LEX-0002.json').read_text());packet=json.loads((OUT/'inputs.json').read_text())
report={'job_id':'LEX-0002','status':'passed','checks':[]}
def record(name,detail):report['checks'].append({'name':name,'status':'passed','detail':detail})
for name,expected in job['input_hashes'].items():assert sha((ROOT/name).read_bytes())==expected,name
record('assignment_input_hashes',job['input_hashes'])
src=next(s for s in json.loads((ROOT/'manifests/sources.json').read_text())['sources'] if s['source_id']=='cedict-20261103')
raw=(ROOT/src['artifact_location']).read_bytes();text=gzip.decompress(raw)
assert sha(raw)==src['sha256'] and sha(text)==src['decompressed_sha256']
record('pinned_artifact_hashes',{'path':src['artifact_location'],'compressed_sha256':sha(raw),'decompressed_sha256':sha(text)})
lines=text.decode().splitlines();rows=[]
for e in packet['entries']:
 for c in e['lexical_candidates']:
  row=lines[c['source_line']-1];assert row==c['source_row'] and sha(row.encode())==c['row_sha256']
  matches=[(i+1,l) for i,l in enumerate(lines) if not l.startswith('#') and len(l.split(' '))>2 and l.split(' ')[1]==e['canonical_form']]
  assert matches==[(c['source_line'],row)]
  rows.append({'entry_id':e['id'],'line_1_based':c['source_line'],'line_sha256':sha(row.encode()),'all_exact_simplified_headword_rows':len(matches)})
record('source_rows_and_homograph_scan',rows)
R={name:[json.loads(l) for l in (OUT/(name+'.jsonl')).read_text().splitlines()] for name in ('lexicon','senses','patterns','pronunciations')}
M={name:{r['id']:r for r in rs} for name,rs in R.items()}
for name,rs in R.items():assert len(rs)==len(M[name]),name
assert len(R['lexicon'])==3 and len(R['senses'])==4 and len(R['patterns'])==9 and len(R['pronunciations'])==3
record('jsonl_parse_counts_and_unique_ids',{n:len(rs) for n,rs in R.items()})
for name,key in [('lexicon','entry_ids'),('senses','sense_ids'),('patterns','pattern_ids'),('pronunciations','pronunciation_ids')]:assert set(M[name])<=set(job[key]),name
record('reserved_id_pools','All IDs are in the assignment reservation; unused IDs are not allocated by this job.')
for e in packet['entries']:
 r=M['lexicon'][e['id']];assert r['frequency']==e['frequency'] and r['teaching_order_rank']==e['frequency']['teaching_order_rank'];assert r['lexical_candidates']==e['lexical_candidates']
 assert r['source_refs']==e['source_refs']
 assert set(r['sense_ids'])=={x['id'] for x in R['senses'] if x['entry_id']==r['id']}
 assert set(r['pronunciation_ids'])=={x['id'] for x in R['pronunciations'] if x['entry_id']==r['id']}
 assert r['part_of_speech_by_sense']=={x['id']:x['part_of_speech'] for x in R['senses'] if x['entry_id']==r['id']}
for s in R['senses']:
 assert s['entry_id'] in M['lexicon'] and set(s['pattern_ids'])=={x['id'] for x in R['patterns'] if x['sense_id']==s['id']}
for p in R['patterns']:
 assert p['sense_id'] in M['senses'] and p['entry_id']==M['senses'][p['sense_id']]['entry_id']
for p in R['pronunciations']:
 assert p['entry_id'] in M['lexicon'];assert set(p['sense_ids'])=={x['id'] for x in R['senses'] if x['entry_id']==p['entry_id']}
record('references_frequency_and_candidate_preservation','Entry/sense/pattern/pronunciation links are closed and bidirectional; exact input frequencies, ordering, candidates and source_refs are preserved.')
for kind,rs in R.items():
 template=json.loads((ROOT/'batches/lexical-0001'/(kind+'.jsonl')).read_text().splitlines()[0])
 for r in rs:
  assert set(template)<=set(r),(kind,r['id'],'missing structural keys')
  for k in template:
   if k not in ('frequency','teaching_order_rank'):assert type(r[k])==type(template[k]),(kind,r['id'],k,'development field type differs')
  assert r['dataset_version']==job['dataset_version'] and r['revision']==1 and r['human_review']=='pending' and r['status']=='draft'
  for evidence in r['source_evidence']:
   assert lines[evidence['line_number_1_based']-1]==evidence['line_text']
   assert sha(evidence['line_text'].encode())==evidence['line_sha256_utf8_without_newline']
   assert evidence['artifact_sha256']==src['sha256']
record('record_structure_and_nested_evidence','Every LEX-0001 development key is retained and types match except assignment-filled frequency/rank replacing development nulls; nested source lines/hashes match the artifact. Structure comparison does not confer approval.')
f=json.loads((OUT/'freeze-proposal.json').read_text())
for name,key in [('lexicon','entry_ids'),('senses','sense_ids'),('patterns','pattern_ids'),('pronunciations','pronunciation_ids')]:
 assert set(f[key])==set(M[name])
 if key!='entry_ids':assert set(f['unused_reserved_ids'][key])==set(job[key])-set(M[name])
assert f['canonical_freeze_performed'] is False and f['human_review']=='pending' and f['model_review']=='pending'
record('freeze_proposal_consistency','Proposal lists match records; unused reserved IDs remain unused; no canonical freeze or approval asserted.')
allowed={x['id'] for x in json.loads((ROOT/'manifests/foundation.json').read_text())['grammar']}
for p in R['patterns']:
 assert set(p['grammar_prerequisites'])<=allowed
 assert p['scaffold_rules']['mastery_presumed'] is False
for pid in ['p000010','p000014']:assert M['patterns'][pid]['unresolved_grammar']
record('scaffold_declarations','Declared grammar IDs exist. Numeral/classifier and bound-morpheme constructions explicitly remain unresolved; no learner mastery presumed.')
report['limitations']=['Checks establish structure, hashes and referential consistency, not Mandarin naturalness, sense boundaries, source rights clearance or human/model approval.','Repository regression suite is separately reported in handoff.json; it is not a dedicated lexical schema validator.']
(OUT/'evidence-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':'passed','checks':len(report['checks']),'counts':{n:len(rs) for n,rs in R.items()}},indent=2))
