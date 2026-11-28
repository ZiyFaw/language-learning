"""Mechanical coverage for Chinese learner-facing fields; no linguistic approval."""
import argparse
import json
from pathlib import Path
import re
import sys

HAN = re.compile(r'[\u3400-\u9fff\uf900-\ufaff\U00020000-\U000323af]')
LATIN = re.compile(r'[A-Za-z]')
# These subtrees describe annotations or provenance, not learner-facing content.
SKIP = {'field_annotations', 'annotation_overrides', 'tokens', 'glossed_exceptions',
        'source', 'sources', 'source_evidence', 'metadata', 'author_support_glosses'}


def _enumerate(container, path=()):
    """Yield (path, text, mixed) in insertion order, restricted to payload/prompt content."""
    if isinstance(container, dict):
        for key, value in container.items():
            if key in SKIP:
                continue
            here = path + (key,)
            if isinstance(value, str) and key in ('zh', 'meaning_zh'):
                yield list(here), value, False
            elif (isinstance(value, str) and key in ('mistake', 'correction')
                  and len(path) >= 3 and path[-3:-1] == ('payload', 'common_mistakes')
                  and type(path[-1]) is int and HAN.search(value)):
                yield list(here), value, False
            elif key == 'acceptable_patterns' and isinstance(value, list):
                for i, item in enumerate(value):
                    if isinstance(item, str) and HAN.search(item):
                        yield list(here + (i,)), item, bool(LATIN.search(item))
                    elif isinstance(item, (dict, list)):
                        yield from _enumerate(item, here + (i,))
            elif isinstance(value, (dict, list)):
                yield from _enumerate(value, here)
    elif isinstance(container, list):
        for i, value in enumerate(container):
            if isinstance(value, (dict, list)):
                yield from _enumerate(value, path + (i,))


def chinese_fields(container, path=()):
    """Yield (list path, text), including mixed patterns so they cannot disappear."""
    for p, text, _ in _enumerate(container, tuple(path)):
        yield p, text


def discover_fields(asset):
    """Discover only instructions and payload; never canonical text or metadata."""
    return list(chinese_fields({k: asset[k] for k in ('instructions', 'payload') if k in asset}))


def _slice(text, start, end):
    if type(start) is not int or type(end) is not int or start < 0 or end < start:
        raise ValueError('invalid offset order or type')
    raw = text.encode('utf-16-le')
    if end * 2 > len(raw):
        raise ValueError('offset outside text')
    try:
        raw[:start * 2].decode('utf-16-le')
        raw[end * 2:].decode('utf-16-le')
        return raw[start * 2:end * 2].decode('utf-16-le')
    except UnicodeDecodeError as exc:
        raise ValueError('offset splits UTF-16 surrogate pair') from exc


def check_assets(assets):
    """Return standard issue dictionaries. Does not mutate assets or consult files."""
    issues = []
    for asset in assets:
        aid = asset.get('id')
        def issue(code, message):
            issues.append({'asset_id': aid, 'code': code, 'severity': 'error', 'message': message})
        content = {k: asset[k] for k in ('instructions', 'payload') if k in asset}
        fields = list(_enumerate(content))
        required = {tuple(p): text for p, text, _ in fields}
        for p, _, mixed in fields:
            if mixed:
                issue('mixed_model_text', f'{p}: Chinese and English model text must be separated for semantic repair')
        seen = set()
        annotations = asset.get('field_annotations', [])
        if not isinstance(annotations, list):
            issue('field_annotations_invalid', 'field_annotations must be a list')
            annotations = []
        for annotation in annotations:
            if not isinstance(annotation, dict):
                issue('field_path_invalid', 'field annotation must be an object')
                continue
            path = annotation.get('path')
            if not isinstance(path, list) or not path or any(not (isinstance(x, str) and x or type(x) is int and x >= 0) for x in path):
                issue('field_path_invalid', f'invalid path: {path!r}')
                continue
            key = tuple(path)
            if key in seen:
                issue('field_path_duplicate', f'duplicate path: {path}')
            seen.add(key)
            if key not in required:
                issue('field_path_unknown', f'unknown path: {path}')
                continue
            value = required[key]
            if annotation.get('text') != value:
                issue('field_text_mismatch', f'{path}: annotation text differs from field')
            if annotation.get('offset_convention') != 'UTF-16-half-open':
                issue('field_offsets', f'{path}: expected UTF-16-half-open offset convention')
            try:
                tokens = annotation.get('tokens')
                if not isinstance(tokens, list):
                    raise ValueError('tokens must be a list')
                previous = 0
                for token in tokens:
                    if not isinstance(token, dict):
                        raise ValueError('token must be an object')
                    start, end, surface = token['start'], token['end'], token['surface']
                    if type(start) is not int or type(end) is not int or start < previous or end <= start:
                        raise ValueError('tokens must have ordered nonempty nonoverlapping spans')
                    if _slice(value, previous, start).strip():
                        raise ValueError('unannotated gap')
                    if not isinstance(surface, str) or _slice(value, start, end) != surface:
                        raise ValueError('token offset/surface mismatch')
                    previous = end
                if _slice(value, previous, len(value.encode('utf-16-le')) // 2).strip():
                    raise ValueError('unannotated tail')
            except (ValueError, KeyError, TypeError, UnicodeError) as exc:
                issue('field_tokens', f'{path}: {exc}')
        for path in required:
            if path not in seen:
                issue('field_path_missing', f'missing path: {list(path)}')
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--batch', required=True, help='JSONL file or directory containing assets.jsonl')
    parser.add_argument('--report', type=Path, help='write issue JSON to this local path')
    args = parser.parse_args()
    batch = Path(args.batch)
    if not batch.is_absolute():
        batch = args.root / batch
    if batch.is_dir():
        batch /= 'assets.jsonl'
    try:
        with batch.open(encoding='utf-8') as stream:
            assets = [json.loads(line) for line in stream if line.strip()]
        issues = check_assets(assets)
        output = json.dumps(issues, ensure_ascii=False, indent=2) + '\n'
        if args.report:
            args.report.write_text(output, encoding='utf-8')
        else:
            sys.stdout.write(output)
        return bool(issues)
    except (OSError, ValueError, TypeError) as exc:
        print(f'field coverage: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
