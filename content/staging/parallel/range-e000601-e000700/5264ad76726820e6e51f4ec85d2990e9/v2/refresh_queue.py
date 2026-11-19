"""Collect exact audit findings without altering any review or content gate."""
import datetime
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parent
ROOT = R.parents[5]
sys.path.insert(0, str(ROOT / "content/production/starter"))
import starter as s
current = {b["objective"]["entry_id"]: b for b in (s.read(p) for p in (R/"current").glob("*.json"))}
items = []
for path in sorted((R / 'audits').glob('*/*-report.json')):
    report = json.loads(path.read_text())
    for decision in report['decisions']:
        aid = decision['asset_id']
        bundle = current['e' + aid.split('-')[1]]
        superseded = report['bindings'][aid] != s.bindings(bundle)[aid]
        status = 'open_editorial'
        if superseded:
            status = 'resolved_by_revision_recheck' if any(s.audit_pass(bundle, a) for a in bundle['audits']) else 'superseded_pending_recheck'
        for severity, key in [('blocking', 'blocking_findings'), ('minor', 'minor_findings')]:
            for n, finding in enumerate(decision.get(key, []), 1):
                items.append({
                    'issue_id': f'{severity}-{report["reviewer_identity"]}-{aid}-{n}',
                    'severity': severity, 'status': status, 'asset_id': aid,
                    **report['bindings'][aid], 'source_report': str(path.relative_to(ROOT)),
                    'finding': finding,
                    'next_action': ('Later editorial work; first-pass repair exhausted. Preserve blocking evidence and obtain a new authorized review cycle.' if severity == 'blocking' and report['bindings'][aid]['revision'] >= 2 else 'Later bounded revision and independent affected recheck; preserve original evidence.'),
                })
queue = {
    'as_of': datetime.datetime.now(datetime.UTC).isoformat(),
    'inherited_queue': 'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/improvement-queue.json',
    'inherited_blockers': ['e000606 exhausted repair', 'e000607 exhausted repair', 'e000618 central report precedence'],
    'items': items,
    'supplemental_dispositions': [str(p.relative_to(ROOT)) for p in sorted((R/'audits').glob('*/*-supplemental-*.json'))],
    'whole_entry_inventory': 'unresolved for all 100 entries',
    'pending_work': 'Run progress.py for missing packs and required audit evidence.',
}
(R/'improvement-queue.json').write_text(json.dumps(queue, ensure_ascii=False, indent=2)+'\n')
print(f'{len(items)} exact revision-bound findings retained')
