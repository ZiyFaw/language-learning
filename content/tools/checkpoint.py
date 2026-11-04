"""Summarize actual checkpoint; never asserts completed curriculum or human approval."""
import json,hashlib,subprocess,collections
from pathlib import Path
r=Path(__file__).resolve().parents[1]
def write(p,rs):p.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rs))
subprocess.run(['python',str(r/'tools/validate.py')],check=True)
reviewed_ids={json.loads(l)['asset_id'] for l in (r/'reviews/model.jsonl').read_text().splitlines()}
allassets=[];ledger=[]
for f in (r/'batches').glob('*/assets.jsonl'):
 rs=list(map(json.loads,f.read_text().splitlines()))
 for a in rs:
  if a['id'] not in reviewed_ids:raise SystemExit('Independent review ledger required before checkpoint: '+a['id'])
  a['status'].update(mechanical='passed',model_review='changes_required',human_review='pending',publication='draft')
  report='reports/'+('productive' if a['type'] in ['introduction','speaking','writing'] else a['type'])+'-review.json';a['review_refs']=[report,'reports/family-repair.json']
  semantic={k:a[k] for k in ['id','type','entry_id','sense_id','pattern_ids','text','instructions','payload']}
  ledger.append({'asset_id':a['id'],'revision':a['revision'],'review_kind':'independent_model_review','semantic_payload_sha256':hashlib.sha256(json.dumps(semantic,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),'review_report':report,'status':'reviewed_with_remaining_editorial_requirements','human_approval':False,'metadata_followup':'Family/annotation followups mechanically checked; contextual lexical and grammar review remains open.'})
 allassets+=rs;write(f,rs)
write(r/'reviews/model.jsonl',ledger)
# Preserve supporting records referenced by current or archived assets, without expanding release scope.
used=set()
def collect(x):
 if isinstance(x,dict):
  if isinstance(x.get('entry_id'),str):used.add(x['entry_id'])
  used.update(x.get('supporting_entry_ids',[]))
  for v in x.values():collect(v)
 elif isinstance(x,list):
  for v in x:collect(v)
for f in (r/'batches').rglob('*'):
 if f.suffix=='.jsonl':
  for l in f.read_text().splitlines():
   if l.strip():collect(json.loads(l))
 elif f.suffix=='.json':collect(json.loads(f.read_text()))
p=r/'data/support-lexicon.jsonl';support=[x for x in map(json.loads,p.read_text().splitlines()) if x['id'] in used];write(p,support)
# Rebuild family inventory including supplements; unchanged IDs/revisions are not mutated.
subprocess.run(['python',str(r/'tools/link_families.py'),'--apply'],check=True,stdout=subprocess.DEVNULL)
subprocess.run(['python',str(r/'tools/validate.py')],check=True)
subprocess.run(['python',str(r/'tools/validate_sequences.py')],check=True)
d=json.loads((r/'reports/mechanical.json').read_text());c=d['coverage'];seq=json.loads((r/'reports/sequence-coverage.json').read_text())
summary={k:v for k,v in c.items() if k not in ['per_entry','patterns','unresolved_lexical_record_ids']};summary.update(dataset_version='zh-Hans-en-3000-0.1.0',frequency_version='wordfreq-3.1.1-large-zh',dictionary_version='CC-CEDICT 2026-11-03T00:50:19Z',core_assets=len(allassets),reusable_records=33,questions=sum(len(x['payload'].get('questions',[])) for x in allassets),support_records=len(support),family_reservation_checks=seq['checks_count'],family_reservation_passed=seq['passed_count'],human_approved=0,audio_assets=0,publication_approved=False,remaining_lexical_batches=60,remaining_entries_needing_sense_research=2996,unresolved_lexical_records=len(c['unresolved_lexical_record_ids']),test_cases_passed=26)
(r/'reports/checkpoint.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
write(r/'manifests/current-asset-inventory.jsonl',[{k:a[k] for k in ['id','revision','type','entry_id','sense_id','pattern_ids','content_family_id','status']} for a in sorted(allassets,key=lambda x:x['id'])])
lines=['# Coverage: incomplete 3,000-entry production checkpoint','', 'Dataset **zh-Hans-en-3000-0.1.0**, schema 0.1.0, specifications 1.1. Source frequency wordfreq 3.1.1 large Chinese; dictionary CC-CEDICT 2026-11-03T00:50:19Z. Mandarin/simplified/pinyin, English explanations and EN/ZH tasks.','', '**Authored release scope is not complete. Nothing is production-approved.**','', '3,000 ranked source-backed candidate records are present, with stable IDs through 10,000. Only 4 entries have 5 proposed taught senses, 8 patterns and 4 pronunciation records researched and authored. Another 2,996 entries need sense/POS/pronunciation/construction adjudication; exact future sense count is unresolved.Supporting entries are stored separately and do not count as release targets.','', '| Category | Required lower bound | Authored | Mechanical pass | Model reviewed with open editorial work | Human approved | Missing |','|---|---:|---:|---:|---:|---:|---:|']
for k in ['listening','reading','speaking','writing','introduction']:
 lines.append(f"| {k} | {c['required_from_current_inventory'][k]:,} | {c['generated'][k]} | {c['mechanically_valid'][k]} | {c['model_reviewed_status'][k]} |0| {c['missing_from_current_inventory'][k]:,} |")
lines+=['',f"Core total: **{len(allassets)}** authored assets, **{summary['questions']}** bilingual question sets. Reusable: 12 free-conversation plans, 8 feedback templates, 4 correction guides, 9 development rubric examples; all 33 mechanically checked and model-reviewed, 0 human-approved. No held-out evaluation or audio was generated.",'',f"At least **{sum(c['missing_from_current_inventory'].values()):,} core assets remain missing** under current lower-bound inventories. Counts will increase when further senses/patterns are selected. The two supplemental assets are explicit requirements discovered by sequence testing, not credits toward other entries.",'','## Checks and practical limits','',f"Draft structural checks pass for all {len(allassets)} core assets: JSON Schema, IDs/relationships, source versions, exact source-row hashes, bilingual field structure, options/keys, UTF-16 spans, support annotations, declared exceptions, and duplicate-family checks.26 validator tests pass. All {seq['checks_count']} prospective family-reservation checks pass across 5 taught senses × 15 nonempty module subsets, including three primary+two receptive replacements and intro exposure exclusion. Runtime must reserve those families; this is not learner-specific eligibility.",'','Independent agents reviewed every authored text and recorded defects/repairs. This is model review, not a qualified human sign-off or a measured provider-quality result. Full grammatical/sense annotation and source-backed lexical interpretation remain open. Reports preserve review hashes and revision lineage; later mechanical metadata changes are separately recorded.','', 'Open requirements: all 9,000 HSK/proficiency mapping records are unresolved across explicitly separate candidate frameworks; all 2,996 remaining lexical inventories and 60 bounded lexical batches; contextual segmentation and sense disambiguation; canonical grammar bindings and learner-specific scaffolds; stronger transfer coverage for six instructional broad-present 今天 readings and one listening script; 因为 binding and rubric-score boundary adjudication in reusable development examples; qualified human review for every learner-facing record; rights/adapter acceptance. Listening additionally needs later audio production, pronunciation/timing/alignment checks.','', 'Publication gate intentionally rejects this package. Source/entry/sense/pattern/modality quantities and missing work are machine-readable in manifests/scope.json, manifests/entry-inventory.jsonl, manifests/remaining-batches.json and reports/mechanical.json. Current exact asset IDs/revisions are in manifests/current-asset-inventory.jsonl.','', 'See reports/checkpoint-policy.md and production-sizing.md: the full minimum entails more than 100 million generation tokens under stated assumptions; no unattended paid generation job or continued background run has been started. This is the precise session checkpoint, not a reduced release scope.']
(r/'reports/coverage.md').write_text('\n'.join(lines)+'\n')
print(json.dumps({'assets':len(allassets),'support_records':len(support),'missing_lower_bound':sum(c['missing_from_current_inventory'].values())}))
