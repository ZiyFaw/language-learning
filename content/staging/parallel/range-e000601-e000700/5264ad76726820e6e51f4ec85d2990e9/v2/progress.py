"""Report evidence counts without changing the pinned release's gates."""
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[5]
sys.path.insert(0, str(ROOT / 'content/production/starter'))
import starter as s

bundles = [s.read(p) for p in sorted((RUN / 'current').glob('*.json'))]
new = [b for b in bundles if int(b['objective']['entry_id'][1:]) >= 651]
audited = []
passing = []
quarantined = []
for b in bundles:
    eid = b['objective']['entry_id']
    reports = [a for a in b['audits'] if a.get('report', {}).get('bindings') == s.bindings(b)]
    if reports:
        audited.append(eid)
    blocking = any(any(d.get('decision') != 'pass' or d.get('blocking_findings') for d in a['report'].get('decisions', [])) for a in reports)
    if blocking:
        quarantined.append(eid)
    elif any(s.audit_pass(b, a) for a in reports):
        passing.append(eid)
report = s.delivery_report(bundles, s.read(RUN / 'ledger.json')['audit_seed'])
result = {
    'retained_packs': len(bundles) - len(new),
    'new_packs': len(new),
    'new_records': sum(len(b['assets']) for b in new),
    'current_records': report['authored_records'],
    'mechanically_valid_records': report['mechanically_valid_records'],
    'current_records_with_recorded_audit': 5 * len(audited),
    'unconflicted_current_passing_records': 5 * len(passing),
    'new_audited_entries': [e for e in audited if int(e[1:]) >= 651],
    'new_unconflicted_passing_entries': [e for e in passing if int(e[1:]) >= 651],
    'quarantined_entries': quarantined,
    'unstarted_entries': [e for e, state in report['states'].items() if state == 'unstarted'],
    'required_audits_without_passing_evidence': sorted(set(report['audit_plan']['required_audit']) - set(passing)),
    'release_usable_starter_packs': report['usable_starter_packs'],
    'human_approvals': 0,
    'full_independent_approvals': 0,
    'initial_primary_ready': False,
    'full_reserve_ready': False,
    'publication_ready': False,
}
print(json.dumps(result, ensure_ascii=False, indent=2))
