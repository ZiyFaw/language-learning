#!/usr/bin/env python3
"""Check prospective family reservation for every non-deferred taught sense."""
import argparse
import itertools
import json
from pathlib import Path

MODULES = ('listening', 'reading', 'speaking', 'writing')

def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()] if path.exists() else []

def check(senses, assets):
    checks = []
    for sense in sorted((s for s in senses if s.get('curriculum_status') not in ('deferred', 'excluded')), key=lambda s: s['id']):
        sid = sense['id']
        group = [a for a in assets if a.get('sense_id') == sid and a.get('status', {}).get('generation') == 'authored' and a.get('status', {}).get('publication') not in ('quarantined', 'withdrawn')]
        intro = {a.get('content_family_id') for a in group if a.get('type') == 'introduction' and a.get('content_family_id')}
        families = {m: sorted({a['content_family_id'] for a in group if a.get('type') == m and a.get('content_family_id')} - intro) for m in MODULES}
        for n in range(1, len(MODULES) + 1):
            for subset in itertools.combinations(MODULES, n):
                slots = [(m, k) for m in subset for k in range(5 if m in ('reading', 'listening') else 1)]
                assigned = {}
                def match(slot, seen):
                    for family in families[slot[0]]:
                        if family in seen:
                            continue
                        seen.add(family)
                        if family not in assigned or match(assigned[family], seen):
                            assigned[family] = slot
                            return True
                    return False
                for slot in slots:
                    match(slot, set())
                checks.append({'sense_id': sid, 'modules': list(subset), 'passed': len(assigned) == len(slots), 'required_family_slots': len(slots), 'reserved': len(assigned), 'intro_families_excluded': sorted(intro), 'reservation': [{'module': slot[0], 'slot': slot[1], 'family_id': family} for family, slot in sorted(assigned.items())]})
    return {'version': 'family-reservation-0.2.0', 'interpretation': 'Structural draft feasibility only; reserves three primary and two replacement families per receptive module and one family per productive module, excluding introduction families. Runtime must reserve families. No semantic or publication approval.', 'checks': checks, 'checks_count': len(checks), 'passed_count': sum(x['passed'] for x in checks), 'passed': bool(checks) and all(x['passed'] for x in checks), 'publication_approved': False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(); root = args.root
    assets = [a for p in sorted((root / 'batches').rglob('assets.jsonl')) for a in read_jsonl(p)]
    report = check(read_jsonl(root / 'data/senses.jsonl'), assets)
    output = root / 'reports/sequence-coverage.json'; output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('checks_count', 'passed_count', 'passed')}))
    return 0 if report['passed'] else 1

if __name__ == '__main__':
    raise SystemExit(main())
