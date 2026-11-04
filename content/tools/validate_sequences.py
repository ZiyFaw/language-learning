#!/usr/bin/env python3
"""Check prospective family reservation for every non-deferred taught sense."""
import argparse
import itertools
import json
from pathlib import Path

MODULES = ('listening', 'reading', 'speaking', 'writing')


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()] if path.exists() else []


def resolve_families(assets, manifest):
    """Return alias -> representative and explicit unresolved-reference findings.

    Union whole existing families and explicit equivalence IDs, even for assets
    ineligible for reservation. No input record is changed. Missing references
    make the result incomplete; callers must fail the overall report.
    """
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(x, y):
        a, b = sorted((find(x), find(y)))
        parent[b] = a
    by_id = {}
    for asset in assets:
        aid = asset.get('id')
        if aid in by_id:
            raise ValueError(f'Duplicate asset ID: {aid}')
        by_id[aid] = asset
        family = asset.get('content_family_id')
        if family:
            find(family)
    issues = []
    edge_ids = set()
    for edge in manifest.get('edges', []):
        eid = edge['id']
        if eid in edge_ids:
            raise ValueError(f'Duplicate edge ID: {eid}')
        edge_ids.add(eid)
        eq = edge['equivalence_id']
        find(eq)
        for aid in edge['asset_ids']:
            if aid not in by_id:
                issues.append({'code': 'unresolved_edge_asset', 'edge_id': eid, 'asset_id': aid})
            elif not by_id[aid].get('content_family_id'):
                issues.append({'code': 'edge_asset_missing_family', 'edge_id': eid, 'asset_id': aid})
            else:
                union(eq, by_id[aid]['content_family_id'])
    return {alias: find(alias) for alias in sorted(parent)}, issues


def check(senses, assets, family_links=None, prior_exposed_family_ids=None, *, primary_only=False):
    manifest = family_links if family_links is not None else {'edges': []}
    aliases, issues = resolve_families(assets, manifest)
    resolve = lambda family: aliases.get(family, family)
    prior = {resolve(f) for f in (prior_exposed_family_ids or ()) if f}
    checks = []
    for sense in sorted((s for s in senses if s.get('curriculum_status') not in ('deferred', 'excluded')), key=lambda s: s['id']):
        sid = sense['id']
        group = [a for a in assets if a.get('sense_id') == sid and a.get('status', {}).get('generation') == 'authored' and a.get('status', {}).get('publication') not in ('quarantined', 'withdrawn')]
        intro = {resolve(a['content_family_id']) for a in group if a.get('type') == 'introduction' and a.get('content_family_id')}
        families = {m: sorted({resolve(a['content_family_id']) for a in group if a.get('type') == m and a.get('content_family_id')} - intro - prior) for m in MODULES}
        for n in range(1, len(MODULES) + 1):
            for subset in itertools.combinations(MODULES, n):
                slots = [(m, k) for m in subset for k in range((3 if primary_only else 5) if m in ('reading', 'listening') else 1)]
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
                checks.append({'sense_id': sid, 'modules': list(subset), 'passed': len(assigned) == len(slots), 'required_family_slots': len(slots), 'reserved': len(assigned), 'intro_families_excluded': sorted(intro), 'prior_families_excluded': sorted(prior), 'reservation': [{'module': slot[0], 'slot': slot[1], 'family_id': family} for family, slot in sorted(assigned.items())]})
    result = {'version': 'family-reservation-0.4.0', 'family_links_version': manifest.get('version'), 'family_resolution_complete': not issues, 'family_resolution_issues': issues, 'interpretation': 'Structural draft feasibility only; three primary and two replacement families per receptive module and one family per productive module. Introduction and supplied prior-exposure families are excluded. Empty history is a structural first-cycle assumption, not learner history. Runtime must resolve and reserve families. No semantic or publication approval.', 'checks': checks, 'checks_count': len(checks), 'passed_count': sum(x['passed'] for x in checks), 'passed': bool(checks) and not issues and all(x['passed'] for x in checks), 'publication_approved': False}
    if primary_only:
        result['interpretation'] = 'Initial primary availability diagnostic only: three families per receptive module and one per productive module. Introduction and supplied prior-exposure families are excluded. Empty history is a structural first-cycle assumption. No replacement readiness, semantic or publication approval.'
        result['diagnostic'] = 'initial_primary_availability'
        result['replacement_readiness_approved'] = False
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(); root = args.root
    assets = [a for p in sorted((root / 'batches').rglob('assets.jsonl')) for a in read_jsonl(p)]
    family_links = json.loads((root / 'manifests/family-links.json').read_text(encoding='utf-8'))
    report = check(read_jsonl(root / 'data/senses.jsonl'), assets, family_links)
    output = root / 'reports/sequence-coverage.json'; output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('checks_count', 'passed_count', 'passed')}))
    return 0 if report['passed'] else 1

if __name__ == '__main__':
    raise SystemExit(main())
