#!/usr/bin/env python3
"""Prepare immutable review assignments. All paths in specs are root-relative."""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
import re
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def encode_compact(obj):
    return (json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8')


def module(root, name):
    spec = importlib.util.spec_from_file_location('packet_' + name, root / 'tools' / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def path(root, name):
    if not isinstance(name, str) or not name or Path(name).is_absolute() or '..' in Path(name).parts:
        raise ValueError('unsafe relative path: ' + repr(name))
    p = (root / name).resolve()
    if not p.is_relative_to(root.resolve()):
        raise ValueError('path escapes root: ' + name)
    return p


def read_json(root, name):
    return json.loads(path(root, name).read_bytes())


def pinned(root, hashes, queue):
    queue.verify_hashes(root, hashes)


def load_sources(root, sources, queue):
    if not isinstance(sources, dict) or not sources:
        raise ValueError('explicit source path/hash mapping required')
    pinned(root, sources, queue)
    assets = []
    for name in sources:
        for line in path(root, name).read_text(encoding='utf-8').splitlines():
            if line.strip():
                assets.append(json.loads(line))
    if not assets or len({a['id'] for a in assets}) != len(assets):
        raise ValueError('empty or duplicate source assets')
    return assets


def source_index(root, sources):
    index = {}
    for name, sha in sources.items():
        for line in path(root, name).read_text(encoding='utf-8').splitlines():
            if line.strip():
                index[json.loads(line)['id']] = {'path': name, 'sha256': sha}
    return index


def compact(asset, queue, source):
    # Semantic fields remain intact; token indexes are scoped to this record.
    # Full source is pinned for candidates, evidence metadata and token offsets.
    derived = {'tokens', 'field_annotations', 'supporting_entry_ids',
               'required_known_vocabulary', 'frequency_support_exceptions',
               'glossed_exceptions', 'review_refs', 'annotation_overrides'}
    body = {k: copy.deepcopy(v) for k, v in asset.items() if k not in derived}
    if isinstance(body.get('payload'), dict):
        body['payload'].pop('author_support_glosses', None)
    table, lookup = [], {}
    def stream(tokens):
        ids = []
        for token in tokens:
            binding = {k: v for k, v in token.items()
                       if k not in {'id', 'start', 'end', 'lexical_candidates', 'candidates', 'source_evidence'}}
            key = json.dumps(binding, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
            if key not in lookup:
                lookup[key] = len(table); table.append(binding)
            ids.append(lookup[key])
        return ids
    fields = []
    if asset.get('tokens'):
        fields.append({'path': ['text'], 'bindings': stream(asset['tokens'])})
    for field in asset.get('field_annotations', []):
        record = {'path': field['path'], 'bindings': stream(field['tokens'])}
        current = body
        try:
            for part in field['path']:
                current = current[part]
        except (KeyError, IndexError, TypeError):
            current = None
        if current != field.get('text'):
            record['text'] = field.get('text')
        fields.append(record)
    return {'content_sha256': queue.content_hash(asset), 'source': source,
            'asset': body, 'bindings': table, 'fields': fields}


def union(jobs, key):
    result = []
    for job in jobs:
        for value in job[key]:
            if value not in result:
                result.append(value)
    return result


def job_prefix(jid, scope=None):
    if scope is None:
        return f'staging/{jid}'
    if not isinstance(scope, dict) or set(scope) != {'assignment_id', 'run_id'}:
        raise ValueError('parallel scope requires assignment_id and run_id')
    for value in scope.values():
        if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', value):
            raise ValueError('invalid parallel scope')
    return f"staging/parallel/{scope['assignment_id']}/{scope['run_id']}/{jid}"


def frozen_prefix(env):
    jid = env['job_id']
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', jid):
        raise ValueError('invalid job_id')
    owned = env['owned_paths']
    if len(owned) != 1 or not isinstance(owned[0], str):
        raise ValueError('expected one owned job path')
    prefix = owned[0].removesuffix('/')
    parts = prefix.split('/')
    if prefix != job_prefix(jid) and not (len(parts) == 5 and parts[:2] == ['staging', 'parallel'] and prefix == job_prefix(jid, {'assignment_id': parts[2], 'run_id': parts[3]})):
        raise ValueError('invalid owned job path')
    if owned[0] != prefix + '/' or env['handoff_path'] != prefix + '/handoff.json':
        raise ValueError('inconsistent owned job paths')
    return prefix


def write_set(root, files):
    # Exclusive create, roll back only files created by this call if any fails.
    created = []
    try:
        for name, data in files.items():
            parts = Path(name).parts
            if not ((len(parts) == 3 and parts[0] == 'staging') or (len(parts) == 6 and parts[:2] == ('staging', 'parallel'))) or any((root.joinpath(*parts[:i])).is_symlink() for i in range(1, len(parts) + 1)):
                raise ValueError('output must be directly in non-symlink job staging')
            p = path(root, name)
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open('xb') as stream:
                created.append(p)
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
    except BaseException:
        for p in reversed(created):
            p.unlink(missing_ok=True)
        raise


def prepare(root, spec, write=False):
    root = Path(root).resolve()
    q = module(root, 'production_queue')
    jid = spec['job_id']
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', jid):
        raise ValueError('invalid job_id')
    if not isinstance(spec.get('worker_identity'), str) or not spec['worker_identity'].strip():
        raise ValueError('explicit worker_identity required')
    prefix = job_prefix(jid, spec.get('parallel_scope'))
    paths = spec['author_jobs']
    if not isinstance(paths, dict) or not paths:
        raise ValueError('author job path/hash mapping required')
    pinned(root, paths, q)
    jobs = [read_json(root, p) for p in paths]
    for job in jobs:
        author = job.get('worker_identity')
        if not isinstance(author, str) or not author.strip():
            raise ValueError('explicit author worker_identity required')
        if author.strip() == spec['worker_identity'].strip():
            raise ValueError('reviewer must differ from author')
        q.validate_envelope(job)
        pinned(root, job['input_hashes'], q)
    assets = load_sources(root, spec['sources'], q)
    allocations = {}
    for job in jobs:
        for asset_id in job['allocated_asset_ids']:
            if asset_id in allocations:
                raise ValueError('asset allocated to multiple author jobs: ' + asset_id)
            allocations[asset_id] = job
    if set(a['id'] for a in assets) != set(allocations):
        raise ValueError('source IDs must exactly match author job allocations')
    source_refs = source_index(root, spec['sources'])
    for asset in assets:
        job = allocations[asset['id']]
        source = path(root, source_refs[asset['id']]['path'])
        source_name = Path(source_refs[asset['id']]['path'])
        if not any(source_name != Path(owned) and source_name.is_relative_to(Path(owned))
                   and source != path(root, owned) and source.is_relative_to(path(root, owned))
                   for owned in job['owned_paths']):
            raise ValueError('asset source outside author owned paths: ' + asset['id'])
        if (asset['entry_id'] not in job['entry_ids'] or asset['sense_id'] not in job['sense_ids']
                or not set(asset['pattern_ids']) <= set(job['pattern_ids'])):
            raise ValueError('asset targets do not match allocating job: ' + asset['id'])
    for key in ('dataset_version', 'source_manifest_version', 'schema_version', 'prompt_version', 'validator_version'):
        if len({j[key] for j in jobs}) != 1:
            raise ValueError('author job version mismatch: ' + key)
    base = copy.deepcopy(jobs[0])
    hashes = {}
    for job in jobs:
        for k, v in job['input_hashes'].items():
            if k in hashes and hashes[k] != v:
                raise ValueError('conflicting frozen input hashes: ' + k)
            hashes[k] = v
    for k, v in {**paths, **spec['sources']}.items():
        if k in hashes and hashes[k] != v:
            raise ValueError('conflicting source hashes: ' + k)
        hashes[k] = v
    validator = 'tools/validate.py'
    if digest(path(root, validator).read_bytes()) != base['validator_version']:
        raise ValueError('current validator differs from author jobs')
    hashes[validator] = base['validator_version']
    queue_path = 'tools/production_queue.py'
    hashes[queue_path] = digest(path(root, queue_path).read_bytes())
    receptive = all(a.get('type') in ('reading', 'listening') for a in assets)
    if any(a.get('type') in ('reading', 'listening') for a in assets) and not receptive:
        raise ValueError('mixed receptive and productive assets')
    source_refs = source_index(root, spec['sources'])
    packet = q.blind(assets) if receptive else {'phase': 'productive_review', 'records': [compact(a, q, source_refs[a['id']]) for a in assets], 'lookup': 'Use each pinned source path and hash for offsets, dictionary candidates and omitted derived metadata.'}
    packet_name = f'{prefix}/inputs.json'
    packet_bytes = encode(packet) if receptive else encode_compact(packet)
    hashes[packet_name] = digest(packet_bytes)
    base.update(job_id=jid, batch_id=jid, role='independent_linguistic_review',
                model=spec['model'], reasoning_effort=spec['reasoning_effort'],
                worker_identity=spec['worker_identity'], state='independent_review',
                input_hashes=hashes, lexical_packet=packet_name,
                owned_paths=[f'{prefix}/'], handoff_path=f'{prefix}/handoff.json',
                validation_commands=[f'python -m json.tool {prefix}/handoff.json'],
                reserved_id_fields=[], source_hashes=copy.deepcopy(spec['sources']), evidence_excerpts=union(jobs, 'evidence_excerpts'),
                grammar_prerequisites=union(jobs, 'grammar_prerequisites'),
                development_examples=union(jobs, 'development_examples'),
                required_outputs=({'phase_A_answers': len(assets), 'review.json': 1, 'handoff.json': 1} if receptive else {'review.json': 1, 'handoff.json': 1}),
                task=('Phase A only: solve independently from this packet. Record answers, rationale and concerns in answers_A.json. Do not open source assets, keys, sibling paths or author output. Stop for Phase B; no approval claims.' if receptive else 'Independently review exact revisions and semantic fields, Chinese prompts and models, contextual annotations, target dependence, scaffolding and family diversity. Record findings and decisions in review.json and handoff.json; do not fabricate approval.'))
    if spec.get('product_policy'):
        if not isinstance(spec['product_policy'], str):
            raise ValueError('product_policy must be text')
        base['product_policy'] = spec['product_policy']
        base['task'] += ' Product policy supplied for this review: ' + spec['product_policy']
    base['task'] += ' This is independent review; do not claim human approval.'
    for key in q.ID_FIELDS:
        base[key] = union(jobs, key)
    q.validate_envelope(base)
    files = {packet_name: packet_bytes, f'{prefix}/assignment.json': encode(base)}
    if write:
        write_set(root, files)
    return files


def reveal(root, assignment, assignment_sha256, write=False, answers_sha256=None):
    root = Path(root).resolve(); q = module(root, 'production_queue')
    if digest(path(root, assignment).read_bytes()) != assignment_sha256:
        raise ValueError('stale assignment')
    env = read_json(root, assignment); q.validate_envelope(env); pinned(root, env['input_hashes'], q)
    jid = env['job_id']; prefix = frozen_prefix(env); expected = f'{prefix}/assignment.json'
    if assignment != expected or env.get('phase') == 'B':
        raise ValueError('expected original Phase A assignment')
    if env['lexical_packet'] != f'{prefix}/inputs.json':
        raise ValueError('unexpected Phase A packet path')
    packet = read_json(root, env['lexical_packet'])
    if packet.get('phase') != 'blind_solve':
        raise ValueError('not a blind Phase A packet')
    answer = f'{prefix}/answers_A.json'
    answers = path(root, answer).read_bytes()
    if (prefix != job_prefix(jid) and answers_sha256 is None) or (answers_sha256 is not None and digest(answers) != answers_sha256):
        raise ValueError('trusted Phase A answers hash required or mismatched')
    response = json.loads(answers)
    if (not isinstance(response, dict) or response.get('job_id') != jid or response.get('worker_identity') != env['worker_identity'] or response.get('blind_input_sha256') != env['input_hashes'][env['lexical_packet']]):
        raise ValueError('Phase A identity or packet hash mismatch')
    rows = response.get('assets')
    if not isinstance(rows, list) or len(rows) != len(packet['assets']):
        raise ValueError('incomplete Phase A assets')
    indexed = {r.get('asset_id'): r for r in rows if isinstance(r, dict)}
    if len(indexed) != len(rows):
        raise ValueError('invalid or duplicate Phase A assets')
    for item in packet['assets']:
        row = indexed.get(item['asset_id'], {})
        if row.get('input_revision') != item['input_revision'] or row.get('input_content_sha256') != item['input_content_sha256']:
            raise ValueError('Phase A asset revision/hash mismatch')
        answers_by_question = row.get('answers')
        if not isinstance(answers_by_question, list) or len(answers_by_question) != len(item['questions']):
            raise ValueError('incomplete Phase A questions')
        by_id = {a.get('question_id'): a for a in answers_by_question if isinstance(a, dict)}
        if len(by_id) != len(answers_by_question):
            raise ValueError('invalid or duplicate Phase A questions')
        for question in item['questions']:
            response_item = by_id.get(question['id'], {})
            if response_item.get('answer') not in [o['id'] for o in question['options']] or not isinstance(response_item.get('reasoning'), str) or not response_item['reasoning'].strip():
                raise ValueError('Phase A answer and reasoning required')
    # Sources were pinned in the original assignment. Match exact blind revision/hash.
    sources = env['source_hashes']
    assets = load_sources(root, sources, q)
    if q.blind(assets) != packet:
        raise ValueError('Phase A packet does not match pinned sources')
    key = f'{prefix}/keys_B.json'; assignment_b = f'{prefix}/phase-B-assignment.json'
    compact_name = f'{prefix}/phase-B-inputs.json'
    source_refs = source_index(root, sources)
    compact_bytes = encode_compact({'phase': 'B', 'lookup': 'Use each pinned source path and hash for offsets, dictionary candidates and omitted derived metadata.', 'records': [compact(a, q, source_refs[a['id']]) for a in assets]})
    kb = encode({'assets': assets})
    env.update(phase='B', phase_A_sha256=digest(answers),
               original_assignment_sha256=digest(path(root, assignment).read_bytes()),
               task='Phase B: compare persisted independent answers with the compact Phase B input and revealed keys. Review exact revisions, annotations, naturalness, target dependence, scaffolds and all findings; use pinned full sources for targeted lookup. Return review.json and handoff.json; no fabricated approvals.')
    if env.get('product_policy'):
        env['task'] += ' Product policy supplied for this review: ' + env['product_policy']
    env['task'] += ' This is independent review; do not claim human approval.'
    env['input_hashes'].update({assignment: env['original_assignment_sha256'], answer: digest(answers), key: digest(kb), compact_name: digest(compact_bytes)})
    q.validate_envelope(env)
    files = {key: kb, compact_name: compact_bytes, assignment_b: encode(env)}
    if write:
        write_set(root, files)
    return files


def recheck(root, assignment, assignment_sha256, sources, previous, write=False):
    root = Path(root).resolve(); q = module(root, 'production_queue')
    if digest(path(root, assignment).read_bytes()) != assignment_sha256:
        raise ValueError('stale assignment')
    env = read_json(root, assignment); q.validate_envelope(env); pinned(root, env['input_hashes'], q)
    jid = env['job_id']; prefix = frozen_prefix(env)
    if not re.fullmatch(re.escape(prefix) + r'/(?:assignment|phase-B-assignment|recheck-[1-9][0-9]*-assignment)\.json', assignment):
        raise ValueError('expected review or recheck assignment')
    if prefix != job_prefix(jid) and assignment == f'{prefix}/assignment.json' and read_json(root, env['lexical_packet']).get('phase') == 'blind_solve':
        raise ValueError('receptive recheck requires completed Phase B assignment')
    if assignment == f'{prefix}/phase-B-assignment.json':
        original = f'{prefix}/assignment.json'
        answer = f'{prefix}/answers_A.json'
        if env.get('phase') != 'B' or original not in env['input_hashes'] or answer not in env['input_hashes']:
            raise ValueError('invalid Phase B assignment')
        expected_b = reveal(root, original, env['input_hashes'][original], answers_sha256=env['input_hashes'][answer])
        if expected_b[assignment] != path(root, assignment).read_bytes():
            raise ValueError('Phase B assignment does not match reveal')
    old = {a['id']: a for a in load_sources(root, previous, q)}
    original = env['source_hashes']
    if previous != original:
        raise ValueError('prior sources must match original assignment')
    new = load_sources(root, sources, q)
    if not set(a['id'] for a in new) <= set(old) or not new:
        raise ValueError('recheck IDs must be original review targets')
    for a in new:
        before = old[a['id']]
        if a['revision'] != before['revision'] + 1 or a.get('lineage', {}).get('supersedes') != f"{a['id']}@{before['revision']}" or q.content_hash(a) == q.content_hash(before):
            raise ValueError('invalid changed revision or lineage: ' + a['id'])
    n = 1
    while path(root, f'{prefix}/recheck-{n}-inputs.json').exists() or path(root, f'{prefix}/recheck-{n}-assignment.json').exists() or path(root, f'{prefix}/recheck-{n}.json').exists():
        n += 1
    name = f'{prefix}/recheck-{n}-inputs.json'
    source_refs = source_index(root, sources)
    packet = {'method': 'nonblinded_repair_recheck', 'lookup': 'Use each pinned source path and hash for offsets, dictionary candidates and omitted derived metadata.', 'records': [dict(compact(a, q, source_refs[a['id']]), prior_revision=old[a['id']]['revision'], prior_content_sha256=q.content_hash(old[a['id']])) for a in new]}
    data = encode_compact(packet)
    for source, sha in sources.items():
        if source in env['input_hashes'] and env['input_hashes'][source] != sha:
            raise ValueError('recheck must use new immutable source paths')
    env['input_hashes'].update(sources)
    env['source_hashes'] = copy.deepcopy(sources)
    env['input_hashes'][assignment] = digest(path(root, assignment).read_bytes())
    env['input_hashes'][name] = digest(data)
    env.update(lexical_packet=name, review_method='nonblinded_repair_recheck', repair_round=n,
               allocated_asset_ids=[a['id'] for a in new],
               required_outputs={f'recheck-{n}.json': 1, 'handoff.json': 1},
               task=f'Nonblinded repair recheck {n}: verify exact prior and current revisions, lineage, original findings and regressions. Review semantic fields, contextual annotations and scaffolds. Return recheck-{n}.json; do not manufacture approval.')
    if env.get('product_policy'):
        env['task'] += ' Product policy supplied for this review: ' + env['product_policy']
    env['task'] += ' This is independent review; do not claim human approval.'
    q.validate_envelope(env)
    files = {name: data, f'{prefix}/recheck-{n}-assignment.json': encode(env)}
    if write:
        write_set(root, files)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--write', action='store_true', help='create files exclusively; default prints proposed files')
    sub = parser.add_subparsers(dest='action', required=True)
    a = sub.add_parser('prepare'); a.add_argument('spec')
    a = sub.add_parser('reveal'); a.add_argument('assignment'); a.add_argument('assignment_sha256'); a.add_argument('--answers-sha256')
    a = sub.add_parser('recheck'); a.add_argument('assignment'); a.add_argument('assignment_sha256'); a.add_argument('spec')
    args = parser.parse_args()
    if args.action == 'prepare':
        files = prepare(args.root, read_json(args.root, args.spec), args.write)
    elif args.action == 'reveal':
        files = reveal(args.root, args.assignment, args.assignment_sha256, args.write, args.answers_sha256)
    else:
        spec = read_json(args.root, args.spec)
        files = recheck(args.root, args.assignment, args.assignment_sha256, spec['sources'], spec['previous'], args.write)
    print(json.dumps({p: digest(data) for p, data in files.items()}, indent=2))


if __name__ == '__main__':
    main()
