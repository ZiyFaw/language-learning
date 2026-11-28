"""Run only after a new user instruction to resume this stopped assignment.

Default is read-only. --reclaim resumes the same explicitly released owner using
the documented v2 CAS procedure. It never overwrites a competing claim, changes
historical delivery bytes, starts workers, or creates content.
"""
import argparse
import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess

REPO = Path('/workspace/mandarin-release-v2-ab562058')
RELEASE = 'ab5620589f0480211f6684fb8f068981c5f4a1d6'
RELEASE_ID = 'mandarin-parallel-20261105-v2'
ASSIGNMENT = 'range-e000501-e000505'
RUN = 'e5a16837dcb8ae85b7625969c22df8bd'
IDENTITY = Path('/tmp/mandarin-501-505-identity.json')
ENTRIES = [f'e{x:06d}' for x in range(501, 506)]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reclaim', action='store_true')
    args = parser.parse_args()
    assert subprocess.check_output(['git', '-C', str(REPO), 'rev-parse', 'HEAD'], text=True).strip() == RELEASE
    spec = importlib.util.spec_from_file_location('pinned_claims', REPO / 'content/production/parallel/claims.py')
    claims = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(claims)
    head, ledger = claims.read_snapshot(REPO)
    claim = ledger['claims'].get(ASSIGNMENT)
    if not args.reclaim:
        print(json.dumps({'ownership_commit': head, 'assignment_id': ASSIGNMENT, 'claim': claim}, indent=2))
        return
    if not IDENTITY.is_file():
        raise SystemExit('Original secret unavailable: stop for documented coordinator recovery; do not replace this run or its paths.')
    identity = json.loads(IDENTITY.read_text())
    if identity.get('run_id') != RUN or not claim or claim['run_id'] != RUN or claim['release_id'] != RELEASE_ID or claim['entry_ids'] != ENTRIES or claim['token_sha256'] != claims.token_hash(identity['token']):
        raise SystemExit('Owner/scope/token mismatch: inspect newer work and use documented recovery; no claim changed.')
    if claim['status'] != 'released':
        raise SystemExit('Claim is active: preserve its identity and initial claim commit; inspect its actual state instead of reclaiming.')
    prior = {'commit': head, 'claim': claim}
    common = dict(release_id=RELEASE_ID, run_id=RUN, token=identity['token'], assignment_id=ASSIGNMENT)
    initial, _ = claims.mutate(REPO, 'origin', 'claim', expected_sha=head, assignments='content/production/parallel/assignments.json', **common)
    observed, ledger = claims.read_snapshot(REPO)
    claims.verify_claim(ledger, ASSIGNMENT, RELEASE_ID, RUN, identity['token'], 'claimed', ENTRIES)
    working, _ = claims.mutate(REPO, 'origin', 'transition', expected_sha=observed, expected_state='claimed', target_state='working', **common)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    output = Path(__file__).resolve().parent / 'restarts' / (stamp + '.json')
    output.parent.mkdir(exist_ok=True)
    receipt = {'prior_released_claim': prior, 'new_initial_claim_commit': initial, 'working_transition_commit': working, 'run_id': RUN, 'release_commit': RELEASE, 'next_action': 'Create a new delivery wrapper using this new initial claim commit; preserve all old packages and hashes. Reconcile current canonical activity, then continue s000306 from its existing frozen objective. No worker was started by this script.'}
    output.write_text(json.dumps(receipt, indent=2) + '\n')
    base = Path(__file__).resolve().parent.parent
    ownership = json.loads((base / 'delivery-v2-migration/delivery.json').read_text())['ownership']
    ownership['claim_commit'] = initial
    ownership['claim_release_id'] = RELEASE_ID
    ownership_file = output.with_name(stamp + '-ownership.json')
    ownership_file.write_text(json.dumps(ownership, indent=2) + '\n')
    content_root = base.parents[3]
    pointer = {'path': 'content/' + str(ownership_file.relative_to(content_root)), 'sha256': hashlib.sha256(ownership_file.read_bytes()).hexdigest()}
    (Path(__file__).resolve().parent / 'current-ownership-reference.json').write_text(json.dumps(pointer, indent=2) + '\n')
    print(json.dumps({'receipt': str(output), 'new_initial_claim_commit': initial, 'working_transition_commit': working}, indent=2))

if __name__ == '__main__':
    main()
