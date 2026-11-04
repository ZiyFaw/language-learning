#!/usr/bin/env python3
"""Run the unchanged validator in an isolated report root; add field/context diagnostics."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

CONTENT = Path(__file__).resolve().parents[2]
sys.path.append(str(CONTENT / 'tools'))
import annotate
import field_coverage
import validate

PIN = '53e7e5b6d14839510268e970e014d0f1e67edc0c0e86f44bc845ee3513a9079f'
INPUTS = ('manifests/scope.json', 'schemas/asset.schema.json', 'data/lexicon.jsonl',
          'data/support-lexicon.jsonl', 'data/senses.jsonl', 'data/patterns.jsonl',
          'manifests/sources.json', 'manifests/foundation.json', 'data/hsk-mappings.jsonl',
          'reviews/human.jsonl', 'batches/reusable/reusable.json')

# Candidate boundaries are prompts for contextual review, not segmentation rules.
BOUNDARY_CANDIDATES = (
    ('我去', ('我', '去')),
    ('三个人', ('三', '个', '人')),
    ('说一说', ('说', '一', '说')),
    ('孩子先进教室', ('孩子先', '进教室')),
)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None

def boundary_candidates(asset, fields):
    """Report tokens crossing candidate UTF-16 boundaries in actual learner fields."""
    findings = []
    groups = [(['text'], asset.get('text'), asset.get('tokens', []))]
    actual = {tuple(path): value for path, value in fields}
    for field in asset.get('field_annotations', []):
        if isinstance(field, dict) and isinstance(field.get('path'), list):
            try:
                key = tuple(field['path'])
                value = actual.get(key)
            except TypeError:
                continue
            if value is not None:
                groups.append((field['path'], value, field.get('tokens', [])))
    for path, value, tokens in groups:
        if not isinstance(value, str) or not isinstance(tokens, list):
            continue
        for surface, pieces in BOUNDARY_CANDIDATES:
            position = value.find(surface)
            occurrence = 0
            while position >= 0:
                occurrence += 1
                start = annotate.u16(value[:position])
                end = annotate.u16(value[:position + len(surface)])
                boundaries = [start + annotate.u16(''.join(pieces[:i])) for i in range(1, len(pieces))]
                for token in tokens:
                    if not isinstance(token, dict):
                        continue
                    ts, te = token.get('start'), token.get('end')
                    if type(ts) is not int or type(te) is not int:
                        continue
                    crossed = [boundary for boundary in boundaries if ts < boundary < te]
                    if crossed:
                        findings.append({'code': 'candidate_boundary_crossed', 'asset_id': asset.get('id'),
                                         'field_path': path, 'surface': surface, 'occurrence': occurrence,
                                         'span_utf16': [start, end], 'candidate_pieces': list(pieces),
                                         'crossed_boundaries_utf16': crossed, 'crossing_token': token,
                                         'message': 'Candidate only; contextual linguistic review required. No meaning or segmentation selected.'})
                position = value.find(surface, position + 1)
    return findings

def context(asset):
    findings = []
    aid = asset.get('id')
    fields = field_coverage.discover_fields(asset)
    findings.extend(boundary_candidates(asset, fields))
    overrides = asset.get('annotation_overrides', [])
    if not isinstance(overrides, list):
        overrides = [overrides]
    previous = []
    for index, override in enumerate(overrides):
        path = override.get('field_path') if isinstance(override, dict) else None
        try:
            annotate.prepare_overrides(dict(asset, annotation_overrides=previous + [override]), fields)
            previous.append(override)
        except (ValueError, KeyError, TypeError) as exc:
            category = 'learner_field_or_invalid'
            if isinstance(path, list) and path:
                if path[-1] == 'evidence_quote' or path[:2] == ['payload', 'turns']:
                    category = 'canonical_text_mirror_candidate'
                elif path[:2] in (['payload', 'pronunciation_notes'], ['payload', 'authoring_provenance'], ['payload', 'grammar_exceptions']):
                    category = 'english_metadata_candidate'
            findings.append({'code': 'override_invalid', 'asset_id': aid, 'index': index,
                             'field_path': path, 'category': category, 'message': str(exc),
                             'override': override})
    if not isinstance(asset.get('annotation_overrides', []), list):
        findings.append({'code': 'override_container_invalid', 'asset_id': aid, 'message': 'annotation_overrides must be a list'})
    names = [n.get('surface') for n in asset.get('payload', {}).get('named_entities', [])
             if isinstance(n, dict) and isinstance(n.get('surface'), str) and n['surface']]
    groups = [(['text'], asset.get('text', ''), asset.get('tokens', []))]
    groups += [(f.get('path'), f.get('text', ''), f.get('tokens', [])) for f in asset.get('field_annotations', []) if isinstance(f, dict)]
    for path, value, tokens in groups:
        if not isinstance(value, str) or not isinstance(tokens, list):
            continue
        for token in tokens:
            if not isinstance(token, dict):
                continue
            if token.get('gloss') == 'UNRESOLVED':
                findings.append({'code': 'context_unresolved', 'asset_id': aid, 'field_path': path, 'token': token})
            if token.get('entry_id'):
                for name in names:
                    # Compare UTF-16 spans to every exact declared-name occurrence.
                    pos = value.find(name)
                    while pos >= 0:
                        start, end = annotate.u16(value[:pos]), annotate.u16(value[:pos + len(name)])
                        ts, te = token.get('start'), token.get('end')
                        if type(ts) is int and type(te) is int and ts < end and start < te:
                            findings.append({'code': 'declared_name_ranked_binding', 'asset_id': aid,
                                             'field_path': path, 'name': name, 'name_span': [start, end],
                                             'token': token, 'message': 'Review contextual name and lexical binding; no meaning selected.'})
                        pos = value.find(name, pos + 1)
    exception_groups = [(['text'], asset.get('glossed_exceptions', []))]
    exception_groups += [(f.get('path'), f.get('glossed_exceptions', [])) for f in asset.get('field_annotations', []) if isinstance(f, dict)]
    for path, exceptions in exception_groups:
        if isinstance(exceptions, list):
            for item in exceptions:
                if isinstance(item, dict) and item.get('gloss') == 'UNRESOLVED':
                    findings.append({'code': 'context_unresolved_exception', 'asset_id': aid, 'field_path': path, 'exception': item})
    return findings

def check(root, batch, publication=False):
    root, batch = Path(root).resolve(), Path(batch).resolve()
    validator = CONTENT / 'tools/validate.py'
    if digest(validator) != PIN:
        raise ValueError('pinned validator digest mismatch')
    paths = [batch] if batch.is_file() else sorted(batch.rglob('assets.jsonl'))
    if not paths:
        raise ValueError('no batch assets.jsonl files found')
    assets = []
    for p in paths:
        try:
            rows = [json.loads(line) for line in p.read_text(encoding='utf-8').splitlines() if line.strip()]
            assets.extend(a for a in rows if isinstance(a, dict))
        except (ValueError, OSError):
            # The real validator reports the file parse failure and skips the file.
            continue
    with tempfile.TemporaryDirectory(prefix='batch-validator-') as directory:
        temp = Path(directory)
        for name in ('manifests', 'schemas', 'data', 'reviews', 'batches'):
            source = root / name
            if source.exists():
                (temp / name).symlink_to(source, target_is_directory=True)
        # Batch argument is absolute, so its traversal and file selection stay validator-owned.
        result = subprocess.run([sys.executable, str(validator), '--root', str(temp), '--batch', str(batch)] + (['--publication'] if publication else []), capture_output=True, text=True)
        report_file = temp / 'reports/mechanical.json'
        if not report_file.is_file():
            raise RuntimeError(f'validator did not produce report (exit {result.returncode}): {result.stderr}')
        report = json.loads(report_file.read_text(encoding='utf-8'))
    field_issues = field_coverage.check_assets(assets)
    contextual = [finding for asset in assets for finding in context(asset)]
    return {'validator_sha256': digest(validator), 'validator_exit_code': result.returncode,
            'input_sha256': {str(root / p): digest(root / p) for p in INPUTS},
            'tool_sha256': {**{str(CONTENT / 'tools' / p): digest(CONTENT / 'tools' / p) for p in ('validate.py', 'annotate.py', 'field_coverage.py')}, str(Path(__file__).resolve()): digest(Path(__file__).resolve())},
            'batch_files': {str(p): digest(p) for p in paths},
            'assets': [{'id': a.get('id'), 'revision': a.get('revision'), 'content_sha256': validate.content_hash(a)} for a in assets],
            'validator': {k: report[k] for k in ('validator_version', 'dataset_version', 'asset_count', 'mechanical_checks_passed', 'publication_requested', 'publication_approved', 'semantic_checks', 'issues')},
            'field_issues': field_issues, 'contextual_findings': contextual,
            'note': 'Diagnostics only; no linguistic approval or workflow status is assigned.'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=CONTENT)
    parser.add_argument('--batch', type=Path, required=True)
    parser.add_argument('--publication', action='store_true')
    parser.add_argument('--output', type=Path, help='new report file within selected staging job')
    parser.add_argument('--job', help='existing staging job directory name; required with --output')
    args = parser.parse_args()
    try:
        batch = args.batch if args.batch.is_absolute() else args.root / args.batch
        output = None
        if args.output:
            if not args.job or Path(args.job).name != args.job or args.job in ('.', '..'):
                raise ValueError('--output requires a single staging --job name')
            job = (args.root / 'staging' / args.job).resolve(strict=True)
            staging = (args.root / 'staging').resolve(strict=True)
            if job.parent != staging or not job.is_dir():
                raise ValueError('job must be an existing direct staging directory')
            output = args.output if args.output.is_absolute() else job / args.output
            output = output.resolve()
            if output.parent != job or output.suffix != '.json' or output.exists():
                raise ValueError('output must be a new JSON file directly inside selected job')
        report = check(args.root, batch, args.publication)
        text = json.dumps(report, ensure_ascii=False, separators=(',', ':')) + '\n'
        if output:
            with output.open('x', encoding='utf-8') as stream:
                stream.write(text)
        else:
            sys.stdout.write(text)
        return int(not report['validator']['mechanical_checks_passed'] or bool(report['field_issues']) or bool(report['contextual_findings']))
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        print(f'batch check: {exc}', file=sys.stderr)
        return 2

if __name__ == '__main__':
    sys.exit(main())
