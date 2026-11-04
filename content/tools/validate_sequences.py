"""Prospective draft family reservations for all 15 module subsets; not publication eligibility."""
import json,itertools
from pathlib import Path
r=Path(__file__).resolve().parents[1]
assets=[json.loads(l) for f in (r/'batches').glob('*/assets.jsonl') for l in f.read_text().splitlines()]
modules=['listening','reading','speaking','writing'];checks=[]
for sid in sorted({x['sense_id'] for x in assets}):
 group=[x for x in assets if x['sense_id']==sid];intro={x['content_family_id'] for x in group if x['type']=='introduction'}
 families={m:sorted({x['content_family_id'] for x in group if x['type']==m}-intro) for m in modules}
 for n in range(1,5):
  for subset in itertools.combinations(modules,n):
   slots=[(m,k) for m in subset for k in range(5 if m in ['reading','listening'] else 1)];assigned={}
   def match(slot,seen):
    for f in families[slot[0]]:
     if f in seen:continue
     seen.add(f)
     if f not in assigned or match(assigned[f],seen):assigned[f]=slot;return True
    return False
   passed=all(match(s,set()) for s in slots)
   checks.append({'sense_id':sid,'modules':list(subset),'passed':passed,'required_family_slots':len(slots),'reserved':len(assigned),'intro_families_excluded':sorted(intro),'reservation':[{ 'module':slot[0],'slot':slot[1],'family_id':f} for f,slot in sorted(assigned.items())]})
report={'version':'family-reservation-0.1.0','interpretation':'Structural reservation feasibility for draft corpus; three primary plus two receptive replacements, one speaking and one writing family, intro exposure excluded. Does not establish approved inventory, actual learner suitability or linguistic target validity. Runtime must reserve families before serving any module.','checks':checks,'checks_count':len(checks),'passed_count':sum(x['passed'] for x in checks),'passed':all(x['passed'] for x in checks),'publication_approved':False}
(r/'reports/sequence-coverage.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:report[k] for k in ['checks_count','passed_count','passed']}));raise SystemExit(0 if report['passed'] else 1)
