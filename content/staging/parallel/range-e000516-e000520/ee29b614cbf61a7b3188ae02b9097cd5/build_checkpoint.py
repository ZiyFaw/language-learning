"""Assemble this run's incomplete checkpoint; never creates approval or content."""
import hashlib
import json
from pathlib import Path
import shutil

BASE = Path(__file__).resolve().parent
REPO = BASE.parents[4]
CONTROL = 'content/production/parallel/'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    package = BASE / 'delivery'
    if package.exists():
        raise SystemExit('Immutable checkpoint already exists; do not overwrite it.')
    state = json.loads((BASE / 'checkpoint-state.json').read_text())
    release = json.loads((REPO / CONTROL / 'release.json').read_text())
    assignment_id = 'range-e000516-e000520'
    frozen_path = CONTROL + 'frozen/' + assignment_id + '.json'
    frozen = json.loads((REPO / frozen_path).read_text())
    pins = dict(frozen['input_hashes'])
    for name in ['release.json', 'assignments.json', 'reservations.json', 'delivery.schema.json']:
        pins[CONTROL + name] = digest(REPO / CONTROL / name)
    pins[frozen_path] = digest(REPO / frozen_path)
    for name in ['content/specifications/product.md', 'content/specifications/implementation.md']:
        pins[name] = digest(REPO / name)
    for path in BASE.rglob('assignment.json'):
        for name, value in json.loads(path.read_text())['input_hashes'].items():
            name = name if name.startswith('content/') else 'content/' + name
            if not (REPO / name).is_relative_to(BASE):
                pins[name] = value
    excluded = {'ledger.json', 'ownership-final.json', 'delivery-validation.json'}
    sources = [p for p in sorted(BASE.rglob('*')) if p.is_file()
               and p.name not in excluded and '__pycache__' not in p.parts]
    files = []
    for source in sources:
        name = source.relative_to(REPO).as_posix()
        destination = package / 'files' / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        files.append({'path': name, 'sha256': digest(source), 'kind': 'evidence'})
    evidence_path = CONTROL + 'inputs/' + assignment_id + '.json'
    inventory = [dict(entry_id=e['entry_id'], supported_sense_ids=[], taught_sense_ids=[],
                      deferred_senses=[], finalized=False,
                      source_evidence=[{'path': evidence_path, 'sha256': pins[evidence_path]}],
                      review_evidence=[]) for e in state['entries']]
    manifest = {
        'version': '1.0', 'assignment_id': assignment_id,
        'author_identity': state['run_id'] + '-lead', 'status': 'incomplete',
        'dependencies': pins, 'files': files,
        'lexical_deltas': dict.fromkeys(['lexicon', 'senses', 'patterns', 'pronunciations']),
        'assets': None, 'annotations': [], 'family_links': None, 'reviews': [],
        'lineage': [], 'mechanical_checks': [], 'sense_inventory': inventory,
        'progress': {'required': 0, 'authored': 0, 'mechanically_valid': 0,
                     'model_reviewed': 0, 'accepted_draft': 0,
                     'initial_primary_ready': False, 'full_reserve_ready': False},
        'blocked': [dict(id=e['entry_id'], severity='blocking',
                        finding='Inventory unresolved; distinct actual author jobs cannot be represented by frozen delivery.py single author_identity. No teaching objectives frozen.',
                        next_action='Integration owner issues reviewed versioned identity-binding amendment; explicit restart/migration decision; finish lexical research and independent review before freezing.')
                    for e in state['entries']],
        'remaining': [
            'All five entries remain unfinished: e000516 回, e000517 如此, e000518 媒体, e000519 才能, e000520 整个.',
            'At least 65 written assets missing: 15 listening, 15 reading, 15 speaking, 15 writing, 5 introductions. These are inventory lower bounds, not frozen one-sense quotas.',
            'Preserved 回 proposal requires lead ID allocation and fresh independent lexical review; no stable IDs used. Research and review remaining entries.',
            'Freeze complete selected inventories and family plans, author each required modality, annotate, mechanically validate, independently review and repair exact revisions, then evaluate all 15 combinations.',
            'Human approval, audio and application publication remain outside this draft completion claim.'
        ],
        'restart': [
            'python content/tools/materialize.py',
            'python content/production/parallel/verify_release.py',
            'python content/production/parallel/delivery.py ' + package.relative_to(REPO).as_posix() + ' --repo .',
            'python ' + (BASE / 'TOOL-PROTOCOL-ee29b614/regression.py').relative_to(REPO).as_posix(),
            'python content/production/parallel/claims.py --repo . snapshot',
            'Read HANDOFF.md, ledger.json and ownership-final.json in this run directory. Stopped incomplete ownership is released after push; do not assume active ownership.',
            'Wait for central reviewed identity-binding amendment and tested review workflow; use an explicitly authorized successor release and documented claim/recovery step. Preserve consumed hashes, review proposal before freeze, and never silently repin.'
        ],
        'ownership': {'release_id': release['release_id'], 'release_commit': state['release_commit'],
                      'run_id': state['run_id'], 'claim_commit': '121ef6749dd993f4b4553564f07eb299b6d45770',
                      'token_sha256': '93af2e6b53ac6f3f85c020890214607b4cba17babc9f8394f0367a61d80197c1'},
        'frozen_author_assignments': [], 'quantities': [], 'canonical_coverage': 0,
        'family_readiness': {'initial_primary': {'structurally_ready': False, 'ready': False},
                             'full_reserve': {'structurally_ready': False, 'ready': False}}
    }
    (package / 'delivery.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'package': str(package), 'files': len(files),
                      'delivery_sha256': digest(package / 'delivery.json')}))


if __name__ == '__main__':
    main()
