#!/usr/bin/env python3
"""Read-only verification of this run's evidence; no content acceptance is inferred."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

RELATIVE_BASE = Path('content/staging/parallel/range-e000506-e000510/5dbb03946b9e6cf573bd845b257d938b')
REQUIRED_ENVELOPE = {
    'job_id', 'batch_id', 'role', 'model', 'reasoning_effort', 'worker_identity',
    'dataset_version', 'source_manifest_version', 'schema_version', 'prompt_version',
    'validator_version', 'input_hashes', 'entry_ids', 'sense_ids', 'pronunciation_ids',
    'pattern_ids', 'allocated_asset_ids', 'required_outputs', 'lexical_packet',
    'evidence_excerpts', 'allowed_vocabulary_reference', 'grammar_prerequisites',
    'scaffold_rules', 'development_examples', 'owned_paths', 'validation_commands',
    'explicit_exclusions', 'handoff_path', 'unresolved_issue_format', 'task',
}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True)
    args = parser.parse_args()
    repo = Path(args.repo).resolve()
    base = repo / RELATIVE_BASE
    errors = []
    counts = {'envelopes': 0, 'input_pins': 0, 'reviewed_output_pins': 0,
              'handoff_output_pins': 0, 'source_objects': 0, 'revised_patterns': 0}
    def check(condition, message):
        if not condition:
            errors.append(message)
    def path(raw):
        p = Path(raw)
        check(not p.is_absolute() and '..' not in p.parts, 'unsafe reference: ' + str(raw))
        return repo / (p if p.parts and p.parts[0] == 'content' else Path('content') / p)
    def verify_pin(raw, expected, label):
        p = path(raw)
        check(p.is_file() and digest(p.read_bytes()) == expected, label + ': ' + raw)
    snapshot = repo / 'content/research/lexical/snapshots/cedict-20261103.txt.gz'
    snapshot_hash = digest(snapshot.read_bytes())
    lines = gzip.decompress(snapshot.read_bytes()).decode('utf-8').splitlines()
    def source_walk(value):
        if isinstance(value, dict):
            if {'line_number_1_based', 'line_text', 'line_sha256_utf8_without_newline'} <= value.keys():
                counts['source_objects'] += 1
                n, text = value['line_number_1_based'], value['line_text']
                check(isinstance(n, int) and 0 < n <= len(lines) and lines[n-1] == text, 'source line text mismatch')
                check(digest(text.encode()) == value['line_sha256_utf8_without_newline'], 'source line hash mismatch')
                if 'artifact_sha256' in value:
                    check(value['artifact_sha256'] == snapshot_hash, 'source artifact hash mismatch')
            if {'source_line', 'source_row', 'row_sha256'} <= value.keys():
                counts['source_objects'] += 1
                n, text = value['source_line'], value['source_row']
                check(isinstance(n, int) and 0 < n <= len(lines) and lines[n-1] == text, 'source packet row mismatch')
                check(digest(text.encode()) == value['row_sha256'], 'source packet row hash mismatch')
            for child in value.values():
                source_walk(child)
        elif isinstance(value, list):
            for child in value:
                source_walk(child)
    for job in sorted(base.iterdir()):
        if not job.is_dir() or not (job / 'assignment.json').is_file():
            continue
        envelope = json.loads((job / 'assignment.json').read_text())
        counts['envelopes'] += 1
        check(REQUIRED_ENVELOPE <= envelope.keys(), 'incomplete envelope: ' + job.name)
        check(not envelope['allocated_asset_ids'], 'unexpected asset allocation: ' + job.name)
        for raw, expected in envelope['input_hashes'].items():
            counts['input_pins'] += 1
            verify_pin(raw, expected, 'input pin mismatch')
        for p in sorted(job.iterdir()):
            if p.suffix == '.json':
                obj = json.loads(p.read_text())
                source_walk(obj)
                if p.name == 'review.json':
                    for raw, expected in obj.get('reviewed_output_hashes', {}).items():
                        counts['reviewed_output_pins'] += 1
                        verify_pin(raw, expected, 'review output mismatch')
                    check(obj.get('all_reviewed_output_hashes_match_envelope') is True, 'review hash verification not true: ' + job.name)
                    ind = obj.get('procedural_independence', {})
                    check(ind.get('author') != ind.get('reviewer') and ind.get('author_conversation_received') is False,
                          'independence not established: ' + job.name)
                    if obj.get('assignment_sha256'):
                        verify_pin(obj['assignment_path'], obj['assignment_sha256'], 'review assignment mismatch')
                if p.name == 'handoff.json':
                    outputs = obj.get('outputs', {})
                    if isinstance(outputs, dict):
                        for name, info in outputs.items():
                            expected = info.get('sha256') if isinstance(info, dict) else info
                            if not isinstance(expected, str) or len(expected) != 64:
                                continue
                            out = job / name
                            if not out.is_file():
                                out = path(name)
                            counts['handoff_output_pins'] += 1
                            check(out.is_file() and digest(out.read_bytes()) == expected, 'handoff output mismatch: ' + name)
            elif p.suffix == '.jsonl':
                for raw in p.read_bytes().splitlines():
                    row = json.loads(raw)
                    source_walk(row)
                    previous = row.get('lineage', {}).get('supersedes') or row.get('predecessor')
                    if p.name == 'patterns.jsonl' and row.get('revision', 1) > 1:
                        counts['revised_patterns'] += 1
                        check(isinstance(previous, dict), 'missing revised lexical predecessor: ' + row['id'])
                        if isinstance(previous, dict) and 'path' in previous:
                            prior_file = path(previous['path'])
                            check(digest(prior_file.read_bytes()) == previous.get('file_sha256', previous.get('sha256')), 'predecessor file mismatch: ' + row['id'])
                            prior_lines = prior_file.read_bytes().splitlines()
                            if 'line_number_1_based' in previous:
                                prior = prior_lines[previous['line_number_1_based']-1]
                            else:
                                matches = [line for line in prior_lines if json.loads(line).get('id') == previous['record_id']]
                                check(len(matches) == 1, 'ambiguous lexical predecessor: ' + row['id'])
                                prior = matches[0]
                            check(digest(prior) == previous['record_sha256_utf8_without_newline'], 'predecessor record hash mismatch: ' + row['id'])
                            prior_row = json.loads(prior)
                            check(prior_row['id'] == row['id'] and prior_row['revision'] + 1 == row['revision'], 'lexical revision chain mismatch: ' + row['id'])
    allocations = json.loads((base / 'allocations.json').read_text())
    reservations = json.loads((repo / 'content/production/parallel/reservations.json').read_text())
    reserved = next(r for r in reservations['reservations'] if r['assignment_id'] == 'range-e000506-e000510')
    pools = {p['entry_id']: p for p in reserved['entry_pools']}
    uses = allocations['used_ids']
    check(len({r['id'] for r in uses}) == len(uses), 'duplicate allocated ID use')
    for use in uses:
        check(use['id'] in pools[use['entry_id']][use['kind']], 'ID outside entry subpool: ' + use['id'])
    check(not allocations['asset_ids_allocated'] and not allocations['family_ids_allocated'], 'unexpected lesson/family allocation')
    print(json.dumps({'valid': not errors, 'checks': counts, 'errors': errors,
                      'scope': 'Evidence, lexical hash, reservation and revision checks only; no linguistic, asset, human or publication approval.'}, indent=2))
    return bool(errors)

if __name__ == '__main__':
    raise SystemExit(main())
