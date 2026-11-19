"""Collect exact audit findings without altering any review or content gate."""
import datetime
import json
from pathlib import Path

R = Path(__file__).resolve().parent
ROOT = R.parents[5]
items = []
for path in sorted((R / 'audits').glob('*/*-report.json')):
    report = json.loads(path.read_text())
    for decision in report['decisions']:
        aid = decision['asset_id']
        for severity, key in [('blocking', 'blocking_findings'), ('minor', 'minor_findings')]:
            for n, finding in enumerate(decision.get(key, []), 1):
                items.append({
                    'issue_id': f'{severity}-{report["reviewer_identity"]}-{aid}-{n}',
                    'severity': severity, 'status': 'open_editorial', 'asset_id': aid,
                    **report['bindings'][aid], 'source_report': str(path.relative_to(ROOT)),
                    'finding': finding,
                    'next_action': 'Bounded revision and independent affected recheck; preserve original evidence.',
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
