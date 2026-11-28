#!/usr/bin/env python3
"""Validate a portable delivery against its pinned release and assignment.

This checks the package contract and evidence bindings; it does not integrate or
substitute for corpus validation or editorial review.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys

import jsonschema

HERE = Path(__file__).resolve().parent
CONTROL = 'content/production/parallel/'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def content_hash(asset):
    data = {k: v for k, v in asset.items() if k not in ('status', 'review_refs')}
    return sha(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def structurally_ready(taught, inventories, allassets, accepted, reserve_count, family_root):
    for sense in taught:
        for kind, count in [('listening', reserve_count), ('reading', reserve_count), ('speaking', 3), ('writing', 3), ('introduction', 1)]:
            families = {family_root(a.get('content_family_id')) for a in allassets if a.get('sense_id') == sense and a.get('type') == kind and a.get('id') in accepted}
            if len(families) < count:
                return False
    return bool(taught) and all(i['finalized'] for i in inventories)


def validate(package, repo):
    """Return a list of errors; no writes. package and repo are directory paths."""
    errors = []
    package, repo = Path(package).resolve(), Path(repo).resolve()
    def fail(message):
        errors.append(message)
    def safe(root, name):
        if not isinstance(name, str) or not name or '\\' in name:
            raise ValueError('invalid path')
        p = PurePosixPath(name)
        if p.is_absolute() or any(part in ('', '.', '..') for part in name.split('/')):
            raise ValueError('invalid path: ' + name)
        target = (root / name).resolve()
        if not target.is_relative_to(root) or not target.is_file():
            raise ValueError('missing or unsafe file: ' + name)
        return target
    def read(root, name):
        return safe(root, name).read_bytes()
    def load(root, name):
        return json.loads(read(root, name))
    def rows(name):
        raw = read(package / 'files', name).decode('utf-8')
        result = [json.loads(line) for line in raw.splitlines() if line.strip()]
        if not all(isinstance(x, dict) for x in result):
            raise ValueError('non-object row in ' + name)
        return result
    try:
        manifest = load(package, 'delivery.json')
        schema = json.loads((HERE / 'delivery.schema.json').read_text())
        violations = list(jsonschema.Draft202012Validator(schema).iter_errors(manifest))
        if violations:
            return ['schema: ' + '/'.join(map(str, e.absolute_path)) + ': ' + e.message for e in violations]
        deps = manifest['dependencies']
        for name, digest in deps.items():
            if sha(read(repo, name)) != digest:
                fail('stale dependency: ' + name)
        for name in ('content/tools/validate.py', 'content/schemas/asset.schema.json'):
            if name not in deps:
                fail('missing required validation dependency: ' + name)
        for name in ('release.json', 'assignments.json', 'reservations.json'):
            if CONTROL + name not in deps:
                fail('missing control dependency: ' + name)
        if errors:
            return errors
        release = load(repo, CONTROL + 'release.json')
        assignments = load(repo, CONTROL + 'assignments.json')
        reservations = load(repo, CONTROL + 'reservations.json')
        import release_compat
        try:
            release_compat.controls(repo, release, assignments, reservations)
            release_compat.claim_release(repo, manifest)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            fail(str(exc))
        aid = manifest['assignment_id']
        if manifest['ownership']['release_id'] != release.get('release_id'):
            fail('ownership release mismatch')
        owned_prefix = f"content/staging/parallel/{aid}/{manifest['ownership']['run_id']}/"
        aa = [x for x in assignments['assignments'] if x['assignment_id'] == aid]
        rr = [x for x in reservations['reservations'] if x['assignment_id'] == aid]
        if len(aa) != 1 or len(rr) != 1:
            return errors + ['assignment or reservation missing/duplicate']
        assignment, reserve = aa[0], rr[0]
        for pins in (release['input_hashes'], assignment['input_hashes']):
            for name, digest in pins.items():
                if sha(read(repo, name)) != digest:
                    fail('stale frozen input: ' + name)
        frozen_name = assignment['frozen_assignment']
        if frozen_name not in deps:
            fail('frozen assignment not pinned')
        else:
            frozen = load(repo, frozen_name)
            if frozen.get('assignment_id') != aid or frozen.get('entry_ids') != assignment['entry_ids']:
                fail('frozen assignment mismatch')
        if set(reserve['entry_ids']) != set(assignment['entry_ids']):
            fail('reservation entry mismatch')
        inventory = {}
        for item in manifest['files']:
            name = item['path']
            if not name.startswith(owned_prefix) and (name not in deps or deps[name] != item['sha256']):
                fail('payload outside owned staging or pinned immutable dependency: ' + name)
            if name in inventory:
                fail('duplicate file: ' + name)
            inventory[name] = item['kind']
            if sha(read(package / 'files', name)) != item['sha256']:
                fail('file hash mismatch: ' + name)
        actual = set()
        payload_root = package / 'files'
        if payload_root.exists():
            for p in payload_root.rglob('*'):
                if p.is_symlink():
                    fail('symlink in payload')
                if p.is_file():
                    actual.add(p.relative_to(payload_root).as_posix())
        if actual != set(inventory):
            fail('file inventory does not match payload')
        references = [(x, 'lexical') for x in manifest['lexical_deltas'].values() if x]
        references += [(manifest['assets'], 'asset')] if manifest['assets'] else []
        references += [(x, 'annotation') for x in manifest['annotations']]
        references += [(x, 'evidence') for x in manifest['frozen_author_assignments'] if x not in deps]
        references += [(manifest['family_links'], 'family')] if manifest['family_links'] else []
        for key, kind in [('reviews', 'review'), ('lineage', 'lineage'), ('mechanical_checks', 'mechanical')]:
            references += [(x, kind) for x in manifest[key]]
        for name, kind in references:
            if inventory.get(name) != kind:
                fail('missing or wrong file kind: ' + name)
        if errors:
            return errors
        def bound_file(name, digest):
            if name in inventory:
                return sha(read(package / 'files', name)) == digest
            if name in deps:
                return deps[name] == digest and sha(read(repo, name)) == digest
            return False
        def embedded(name):
            return name if not isinstance(name, str) or name.startswith('content/') else 'content/' + name
        entries = set(assignment['entry_ids'])
        pools = {p['entry_id']: p for p in reserve.get('entry_pools', [])}
        if pools and set(pools) != entries:
            fail('entry reservation pools incomplete')
        # Each report binds the job that produced its reviewed outputs. Earlier
        # authors are recovered from pinned original-review ancestry.
        lexical_authors = {}
        lexical_jobs = {}
        lexical_bindings = manifest.get('lexical_provenance', [])
        if manifest['version'] == '1.0':
            # Infer legacy authors only from one actual, hash-bound job per
            # reviewed report, never from the manifest's claimed identity.
            jobs_by_id = {}
            for candidate in set(deps) | {name for name, kind in inventory.items() if kind == 'evidence'}:
                if not candidate.endswith('.json'):
                    continue
                try:
                    document = load(package / 'files' if candidate in inventory else repo, candidate)
                except (ValueError, OSError, UnicodeDecodeError):
                    continue
                if isinstance(document, dict) and document.get('job_id') and document.get('worker_identity') and document.get('input_hashes'):
                    jobs_by_id.setdefault(document['job_id'], []).append(candidate)
            reports = set()
            for name in manifest['frozen_author_assignments']:
                job = load(package / 'files' if name in inventory else repo, name)
                for raw, digest in job.get('input_hashes', {}).items():
                    path = embedded(raw)
                    if '/frozen/' in path and bound_file(path, digest):
                        freeze = load(package / 'files' if path in inventory else repo, path)
                        report = embedded(freeze.get('review_report'))
                        if bound_file(report, freeze.get('review_sha256')):
                            reports.add(report)
            for item in manifest['sense_inventory']:
                reports.update(ref['path'] for ref in item['review_evidence'] if bound_file(ref['path'], ref['sha256']))
            pending = list(reports)
            while pending:
                path = pending.pop()
                report = load(package / 'files' if path in inventory else repo, path)
                job_id = report.get('repair_job_id') or report.get('author_job')
                matches = jobs_by_id.get(job_id, [])
                if len(matches) != 1:
                    fail('v1 lexical author job missing or ambiguous; migrate to v1.1: ' + str(path))
                else:
                    job_path = matches[0]
                    job_bytes = read(package / 'files' if job_path in inventory else repo, job_path)
                    lexical_bindings.append({'review_path':path, 'assignment_path':job_path, 'assignment_sha256':sha(job_bytes)})
                original = report.get('original_review', {})
                prior = embedded(original.get('path'))
                if report.get('repair_job_id') and bound_file(prior, original.get('sha256')) and prior not in reports:
                    reports.add(prior)
                    pending.append(prior)
        if lexical_bindings:
            for binding in lexical_bindings:
                report_path, job_path = binding['review_path'], binding['assignment_path']
                if not bound_file(job_path, binding['assignment_sha256']) or report_path not in inventory and report_path not in deps:
                    fail('unbound lexical provenance: ' + job_path)
                    continue
                job = load(package / 'files' if job_path in inventory else repo, job_path)
                report = load(package / 'files' if report_path in inventory else repo, report_path)
                key = (report_path, job.get('job_id'))
                if key in lexical_jobs or not job.get('job_id') or not job.get('worker_identity') or job.get('job_id') != (report.get('repair_job_id') or report.get('author_job')):
                    fail('duplicate or mismatched lexical provenance: ' + job_path)
                lexical_jobs[key] = job_path
                lexical_authors.setdefault(report_path, set()).add(job.get('worker_identity'))
                if not job.get('input_hashes'):
                    fail('lexical assignment input pins missing: ' + job_path)
                for raw, digest in job.get('input_hashes', {}).items():
                    if not bound_file(embedded(raw), digest):
                        fail('unbound lexical assignment input: ' + str(raw))
                # The report's reviewed files must fall within the job's
                # declared output ownership and allocated lexical scope. A job
                # ID and worker name alone do not establish authorship.
                outputs = report.get('reviewed_output_hashes', {})
                owned = [embedded(p) for p in job.get('owned_paths', []) if isinstance(p, str) and p.endswith('/')]
                recognized = 0
                scope = {'lexicon.jsonl': 'entry_ids', 'senses.jsonl': 'sense_ids', 'patterns.jsonl': 'pattern_ids', 'pronunciations.jsonl': 'pronunciation_ids'}
                for raw_output, output_hash in outputs.items():
                    output_path = embedded(raw_output)
                    if not any(output_path.startswith(prefix) for prefix in owned) or not bound_file(output_path, output_hash):
                        fail('lexical output outside bound job ownership: ' + str(raw_output))
                        continue
                    field = scope.get(PurePosixPath(output_path).name)
                    if field:
                        recognized += 1
                        records = [json.loads(line) for line in read(package / 'files' if output_path in inventory else repo, output_path).decode('utf-8').splitlines() if line.strip()]
                        if not isinstance(job.get(field), list) or any(row.get('id') not in job[field] or (field != 'entry_ids' and row.get('entry_id') not in job.get('entry_ids', [])) for row in records):
                            fail('lexical output outside job allocation: ' + output_path)
                if not owned or not recognized:
                    fail('lexical job lacks bound reviewed outputs: ' + job_path)
                assignment_hash = report.get('author_assignment_sha256')
                if report.get('author_job') == job.get('job_id') and assignment_hash is not None and assignment_hash != binding['assignment_sha256']:
                    fail('lexical report author assignment hash mismatch: ' + job_path)
                repair_hash = report.get('repair_assignment_sha256')
                if report.get('repair_job_id') == job.get('job_id') and repair_hash is not None and repair_hash != binding['assignment_sha256']:
                    fail('lexical report repair assignment hash mismatch: ' + job_path)
            for report_path in list(lexical_authors):
                report = load(package / 'files' if report_path in inventory else repo, report_path)
                expected = {report.get('repair_job_id') or report.get('author_job')} - {None}
                if not expected or {job for path, job in lexical_jobs if path == report_path} != expected:
                    fail('incomplete lexical author provenance: ' + report_path)
            # A recheck must carry its original review and all of that review's
            # author jobs; otherwise a repair could erase earlier contributors.
            for report_path in list(lexical_authors):
                report = load(package / 'files' if report_path in inventory else repo, report_path)
                seen_reports = {report_path}
                current_path = report_path
                claimed_author = report.get('author_job') if report.get('repair_job_id') else None
                claimed_author_hash = report.get('author_assignment_sha256') if claimed_author else None
                while report.get('repair_job_id'):
                    original = report.get('original_review', {})
                    prior_path = embedded(original.get('path'))
                    if prior_path in seen_reports or not bound_file(prior_path, original.get('sha256')) or prior_path not in lexical_authors:
                        fail('incomplete lexical repair lineage: ' + report_path)
                        break
                    repair_path = lexical_jobs.get((current_path, report.get('repair_job_id')))
                    if repair_path:
                        repair = load(package / 'files' if repair_path in inventory else repo, repair_path)
                        pins = {embedded(k): v for k, v in repair.get('input_hashes', {}).items()}
                        prior = load(package / 'files' if prior_path in inventory else repo, prior_path)
                        if pins.get(prior_path) != original.get('sha256'):
                            fail('lexical repair job does not pin original review: ' + report_path)
                        if not prior.get('reviewed_output_hashes') or any(pins.get(embedded(k)) != v for k, v in prior.get('reviewed_output_hashes', {}).items()):
                            fail('lexical repair job does not pin original outputs: ' + report_path)
                    seen_reports.add(prior_path)
                    lexical_authors[report_path].update(lexical_authors[prior_path])
                    current_path = prior_path
                    report = load(package / 'files' if prior_path in inventory else repo, prior_path)
                if claimed_author and (report.get('repair_job_id') or report.get('author_job') != claimed_author):
                    fail('lexical repair author differs from original ancestry: ' + report_path)
                if claimed_author_hash and lexical_jobs.get((current_path, claimed_author)):
                    original_job = lexical_jobs[(current_path, claimed_author)]
                    if not bound_file(original_job, claimed_author_hash):
                        fail('lexical repair original assignment hash mismatch: ' + report_path)
            for report_path, authors in lexical_authors.items():
                report = load(package / 'files' if report_path in inventory else repo, report_path)
                reviewer = report.get('reviewer_identity') or report.get('procedural_independence', {}).get('reviewer')
                if not reviewer or reviewer in authors:
                    fail('lexical provenance review is not independent: ' + report_path)
                if manifest['version'] == '1.0' and authors != {manifest['author_identity']}:
                    fail('v1 lexical author differs from manifest or is ambiguous; migrate to v1.1: ' + report_path)
        author_jobs = []
        if len(set(manifest['frozen_author_assignments'])) != len(manifest['frozen_author_assignments']):
            fail('duplicate frozen author assignment')
        for name in manifest['frozen_author_assignments']:
            job = load(package / 'files' if name in inventory else repo, name)
            if name not in inventory and name not in deps:
                fail('unbound author assignment: ' + name)
            if not job.get('worker_identity') or (manifest['version'] == '1.0' and job.get('worker_identity') != manifest['author_identity']) or not job.get('input_hashes'):
                fail('author assignment identity or input pins missing: ' + name)
            freeze_found = False
            lexical_freezes = []
            for raw_name, digest in job.get('input_hashes', {}).items():
                input_name = embedded(raw_name)
                if not bound_file(input_name, digest):
                    fail('unbound author input: ' + input_name)
                if '/frozen/' in input_name and bound_file(input_name, digest):
                    freeze_found = True
                    freeze = load(package / 'files' if input_name in inventory else repo, input_name)
                    review_path = embedded(freeze.get('review_report'))
                    if not bound_file(review_path, freeze.get('review_sha256')):
                        fail('frozen lexical review is unbound: ' + input_name)
                    else:
                        lexical_review = load(package / 'files' if review_path in inventory else repo, review_path)
                        reviewer = lexical_review.get('reviewer_identity') or lexical_review.get('procedural_independence', {}).get('reviewer')
                        authors = lexical_authors.get(review_path, set())
                        output_hashes = lexical_review.get('reviewed_output_hashes', {})
                        if not authors or not reviewer or reviewer in authors or lexical_review.get('all_reviewed_output_hashes_match_envelope') is not True or not output_hashes:
                            fail('frozen lexical review lacks independent exact output bindings: ' + input_name)
                        for output_name, output_hash in output_hashes.items():
                            if not bound_file(embedded(output_name), output_hash):
                                fail('unbound lexical review output: ' + str(output_name))
                        frozen_ids = set(freeze.get('ready_sense_ids', []))
                        for table in ('senses.jsonl', 'patterns.jsonl'):
                            reviewed_rows = []
                            for output_name, output_hash in output_hashes.items():
                                output_path = embedded(output_name)
                                if output_path.endswith('/' + table) and bound_file(output_path, output_hash):
                                    reviewed_rows += [json.loads(line) for line in read(package / 'files' if output_path in inventory else repo, output_path).decode('utf-8').splitlines() if line.strip()]
                            relevant = [row for row in freeze.get(table, []) if (row.get('id') if table == 'senses.jsonl' else row.get('sense_id')) in frozen_ids]
                            if any(row not in reviewed_rows for row in relevant):
                                fail('frozen lexical objective differs from independently reviewed output: ' + input_name)
                        approved = {sid for decision in lexical_review.get('entry_decisions', []) if decision.get('decision') == 'frozen_for_draft' for sid in decision.get('frozen_sense_ids', [])}
                        if not frozen_ids <= approved:
                            fail('frozen objectives lack independent lexical approval: ' + input_name)
                    lexical_freezes.append(freeze)
            if not freeze_found:
                fail('author assignment lacks frozen lexical input: ' + name)
            author_jobs.append((job, lexical_freezes, name))
        maps = {'lexicon': 'entry_ids', 'senses': 'sense_ids', 'patterns': 'pattern_ids', 'pronunciations': 'pronunciation_ids'}
        seen = set()
        lexical = {}
        for table, key in maps.items():
            lexical[table] = rows(manifest['lexical_deltas'][table]) if manifest['lexical_deltas'][table] else []
            for row in lexical[table]:
                identifier = row.get('id')
                if identifier in seen or identifier not in reserve[key]:
                    fail('duplicate or unreserved lexical ID: ' + str(identifier))
                seen.add(identifier)
                row_entry = row.get('id') if table == 'lexicon' else row.get('entry_id')
                if row_entry not in entries:
                    fail('lexical entry outside assignment: ' + str(identifier))
                if pools and table != 'lexicon' and identifier not in pools.get(row_entry, {}).get(key, []):
                    fail('lexical ID outside entry subpool: ' + str(identifier))
        sense_entry = {row['id']: row.get('entry_id') for row in lexical['senses']}
        pattern_sense = {row['id']: (row.get('entry_id'), row.get('sense_id')) for row in lexical['patterns']}
        pronunciation_entry = {row['id']: row.get('entry_id') for row in lexical['pronunciations']}
        for row in lexical['lexicon']:
            entry = row.get('id')
            if any(sense_entry.get(sense) != entry for sense in row.get('sense_ids', [])):
                fail('lexicon/sense/entry mismatch: ' + str(entry))
            if any(pronunciation_entry.get(pr) != entry for pr in row.get('pronunciation_ids', [])):
                fail('lexicon/pronunciation/entry mismatch: ' + str(entry))
        for row in lexical['senses']:
            if any(pattern_sense.get(pattern) != (row.get('entry_id'), row.get('id')) for pattern in row.get('pattern_ids', [])):
                fail('sense/pattern/entry mismatch: ' + str(row.get('id')))
        for row in lexical['patterns']:
            if sense_entry.get(row.get('sense_id')) != row.get('entry_id'):
                fail('pattern/sense/entry mismatch: ' + str(row.get('id')))
        for row in lexical['pronunciations']:
            if any(sense_entry.get(sense) != row.get('entry_id') for sense in row.get('sense_ids', [])):
                fail('pronunciation/sense/entry mismatch: ' + str(row.get('id')))
        allassets = rows(manifest['assets']) if manifest['assets'] else []
        asset_schema = load(repo, 'content/schemas/asset.schema.json') if allassets else None
        assets = {}
        for a in allassets:
            identifier = a.get('id')
            if identifier in assets or identifier not in reserve['asset_ids']:
                fail('duplicate or unreserved asset ID: ' + str(identifier))
            assets[identifier] = a
            if asset_schema is not None:
                for issue in jsonschema.Draft202012Validator(asset_schema).iter_errors(a):
                    fail('asset schema ' + str(identifier) + ': ' + issue.message)
            matching_jobs = [(j, freezes) for j, freezes, _ in author_jobs if identifier in j.get('allocated_asset_ids', [])]
            if not matching_jobs:
                fail('asset lacks frozen author assignment: ' + str(identifier))
            elif not any(any(a.get('sense_id') in f.get('ready_sense_ids', []) and all(p in {r.get('id') for r in f.get('patterns.jsonl', []) if r.get('sense_id') == a.get('sense_id')} for p in a.get('pattern_ids', [])) and any(r.get('id') == a.get('sense_id') and r.get('entry_id') == a.get('entry_id') for r in f.get('senses.jsonl', [])) for f in freezes) for _, freezes in matching_jobs):
                fail('asset not supported by frozen lexical objectives: ' + str(identifier))
            pool = pools.get(a.get('entry_id'), {})
            if pools and (identifier not in pool.get('asset_ids', []) or a.get('sense_id') not in pool.get('sense_ids', []) or a.get('content_family_id') not in pool.get('family_ids', [])):
                fail('asset outside entry subpool: ' + str(identifier))
            for _, freezes in matching_jobs:
                for freeze in freezes:
                    if a.get('sense_id') not in freeze.get('ready_sense_ids', []):
                        continue
                    frozen_senses = {r.get('id'): r for r in freeze.get('senses.jsonl', [])}
                    frozen_patterns = {r.get('id'): r for r in freeze.get('patterns.jsonl', [])}
                    delta_senses = {r.get('id'): r for r in lexical['senses']}
                    delta_patterns = {r.get('id'): r for r in lexical['patterns']}
                    if frozen_senses.get(a.get('sense_id')) != delta_senses.get(a.get('sense_id')) or any(frozen_patterns.get(p) != delta_patterns.get(p) for p in a.get('pattern_ids', [])):
                        fail('author frozen objective differs from lexical delta: ' + str(identifier))
            if sense_entry.get(a.get('sense_id')) != a.get('entry_id') or any(pattern_sense.get(p) != (a.get('entry_id'), a.get('sense_id')) for p in a.get('pattern_ids', [])):
                fail('asset sense/pattern/entry mismatch: ' + str(identifier))
            if a.get('entry_id') not in entries or a.get('sense_id') not in reserve['sense_ids'] or a.get('content_family_id') not in reserve['family_ids']:
                fail('asset outside reserved entry/sense/family: ' + str(identifier))
            if type(a.get('revision')) is not int or a['revision'] < 1:
                fail('invalid asset revision: ' + str(identifier))
            if not isinstance(a.get('tokens'), list) or not isinstance(a.get('field_annotations'), list):
                fail('missing asset annotations: ' + str(identifier))
        inventories = manifest['sense_inventory']
        if len({x['entry_id'] for x in inventories}) != len(inventories) or {x['entry_id'] for x in inventories} != entries:
            fail('whole-entry sense inventory required')
        taught = set()
        for item in inventories:
            supported, taught_ids = set(item['supported_sense_ids']), set(item['taught_sense_ids'])
            deferred = {d['sense_id'] for d in item['deferred_senses']}
            if any('exhaust' in d['reason'].lower() or 'pool' in d['reason'].lower() for d in item['deferred_senses']):
                fail('ID exhaustion cannot justify sense deferral: ' + item['entry_id'])
            if not supported <= set(reserve['sense_ids']) or not taught_ids <= supported or supported - taught_ids != deferred or taught_ids & deferred:
                fail('supported senses must be taught or justified rare deferrals: ' + item['entry_id'])
            if pools and not supported <= set(pools.get(item['entry_id'], {}).get('sense_ids', [])):
                fail('sense outside entry subpool: ' + item['entry_id'])
            for ref in item['source_evidence'] + item['review_evidence']:
                if not bound_file(ref['path'], ref['sha256']):
                    fail('unbound inventory evidence: ' + ref['path'])
            if item['finalized']:
                valid_review = False
                for ref in item['review_evidence']:
                    if not bound_file(ref['path'], ref['sha256']):
                        continue
                    report = load(package / 'files' if ref['path'] in inventory else repo, ref['path'])
                    reviewer = report.get('reviewer_identity') or report.get('procedural_independence', {}).get('reviewer')
                    authors = lexical_authors.get(ref['path'], set())
                    decisions = report.get('entry_decisions', [])
                    valid_review |= bool(authors and reviewer and reviewer not in authors and report.get('all_reviewed_output_hashes_match_envelope') is True and any(d.get('entry_id') == item['entry_id'] and d.get('decision') == 'frozen_for_draft' and set(d.get('frozen_sense_ids', [])) == taught_ids for d in decisions))
                if not item['source_evidence'] or not valid_review:
                    fail('finalized inventory lacks source or independent lexical review: ' + item['entry_id'])
            if not item['finalized'] and not any(b['id'] == item['entry_id'] for b in manifest['blocked']):
                fail('unfinalized inventory needs finding: ' + item['entry_id'])
            if taught & taught_ids:
                fail('sense assigned to multiple entries: ' + item['entry_id'])
            for sense in taught_ids:
                if sense in sense_entry and sense_entry[sense] != item['entry_id']:
                    fail('inventory sense/entry mismatch: ' + sense)
            taught |= taught_ids
        for a in allassets:
            if a.get('sense_id') not in taught:
                fail('asset sense not in taught inventory: ' + str(a.get('id')))
        # Merge delivered and pinned canonical family links transitively.
        family_by_asset = {a['id']: a.get('content_family_id') for a in allassets}
        canonical_inventory = 'content/manifests/current-asset-inventory.jsonl'
        if canonical_inventory in release['input_hashes']:
            for line in read(repo, canonical_inventory).decode().splitlines():
                if line.strip():
                    row = json.loads(line)
                    family_by_asset.setdefault(row['id'], row.get('content_family_id'))
        parent = {}
        def find(value):
            parent.setdefault(value, value)
            if parent[value] != value:
                parent[value] = find(parent[value])
            return parent[value]
        def union(left, right):
            parent[find(left)] = find(right)
        def merge_edges(edges, package_edges):
            edge_ids = set()
            for edge in edges:
                if not isinstance(edge, dict) or not edge.get('id') or edge['id'] in edge_ids or not isinstance(edge.get('asset_ids'), list) or len(set(edge['asset_ids'])) < 2:
                    fail('invalid family relationship evidence')
                    continue
                edge_ids.add(edge['id'])
                if package_edges:
                    if edge.get('equivalence_id') not in reserve['family_ids']:
                        fail('unreserved family equivalence ID')
                    if not edge.get('relationship') or not edge.get('reason') or not edge.get('evidence'):
                        fail('family edge lacks relationship evidence')
                    for evidence in edge.get('evidence', []):
                        if not isinstance(evidence, dict) or not bound_file(evidence.get('path'), evidence.get('sha256')):
                            fail('unbound family evidence path/hash')
                    if any(aid not in family_by_asset for aid in edge['asset_ids']):
                        fail('family edge has unknown asset endpoint')
                families = [family_by_asset[aid] for aid in edge['asset_ids'] if aid in family_by_asset and family_by_asset[aid]]
                for family in families[1:]:
                    union(families[0], family)
        canonical_links = 'content/manifests/family-links.json'
        if canonical_links in release['input_hashes']:
            merge_edges(load(repo, canonical_links).get('edges', []), False)
        if manifest['family_links']:
            family = load(package / 'files', manifest['family_links'])
            if not isinstance(family, dict) or set(family) != {'edges'} or not isinstance(family['edges'], list):
                fail('family delta must contain only an edges array')
            else:
                merge_edges(family['edges'], True)
        # Lineage files use original JSONL record bytes, including all intermediate revisions.
        versions = {}
        for name in manifest['lineage']:
            for row in rows(name):
                k = (row.get('id'), row.get('revision'))
                if k in versions:
                    fail('duplicate lineage revision: ' + str(k))
                versions[k] = (row, name)
        for a in allassets:
            current = a
            for revision in range(a.get('revision', 0) - 1, 0, -1):
                predecessor = versions.get((a['id'], revision))
                link = current.get('lineage', {})
                if not predecessor or link.get('supersedes') != f"{a['id']}@{revision}" or link.get('predecessor_source') != predecessor[1] or link.get('predecessor_content_sha256') != content_hash(predecessor[0]):
                    fail('incomplete or stale lineage: ' + a['id'])
                    break
                current = predecessor[0]
        # Every retained revision has exactly one original author/repair job.
        revision_contributors = {}
        revision_sources = {}
        if manifest['version'] == '1.1':
            bindings = {}
            for b in manifest['asset_provenance']:
                key = (b['asset_id'], b['revision'])
                if key in bindings:
                    fail('duplicate asset provenance: ' + str(key))
                bindings[key] = b
            expected = {(a['id'], n) for a in allassets for n in range(1, a.get('revision', 0) + 1)}
            if set(bindings) != expected:
                fail('asset provenance missing or extra revisions')
            author_paths = {name for _, _, name in author_jobs}
            for key in expected & set(bindings):
                aid, revision = key
                record = assets[aid] if revision == assets[aid]['revision'] else versions.get(key, ({}, None))[0]
                b = bindings[key]
                if not record or b['content_sha256'] != content_hash(record) or not bound_file(b['assignment_path'], b['assignment_sha256']):
                    fail('asset provenance has unbound revision or job: ' + str(key))
                    continue
                job = load(package / 'files' if b['assignment_path'] in inventory else repo, b['assignment_path'])
                if not job.get('job_id') or not job.get('worker_identity') or aid not in job.get('allocated_asset_ids', []) or not job.get('input_hashes'):
                    fail('asset provenance job lacks identity, allocation or inputs: ' + str(key))
                for raw, digest in job.get('input_hashes', {}).items():
                    if not bound_file(embedded(raw), digest):
                        fail('unbound revision job input: ' + str(raw))
                source = b['source_path']
                owned = [embedded(p) for p in job.get('owned_paths', []) if isinstance(p, str) and p.endswith('/')]
                if not any(source.startswith(prefix) for prefix in owned) or not bound_file(source, b['source_sha256']):
                    fail('asset revision source is not bound to job ownership: ' + str(key))
                else:
                    source_rows = [json.loads(line) for line in read(package / 'files' if source in inventory else repo, source).decode('utf-8').splitlines() if line.strip()]
                    matches = [row for row in source_rows if row.get('id') == aid and row.get('revision') == revision and content_hash(row) == b['content_sha256']]
                    if len(matches) != 1:
                        fail('asset revision source lacks exact record: ' + str(key))
                    else:
                        revision_sources[key] = (source, b['source_sha256'])
                if revision == 1 and (b['assignment_path'] not in author_paths or not any(name == b['assignment_path'] and any(record.get('sense_id') in f.get('ready_sense_ids', []) and all(p in {r.get('id') for r in f.get('patterns.jsonl', []) if r.get('sense_id') == record.get('sense_id')} for p in record.get('pattern_ids', [])) for f in freezes) for _, freezes, name in author_jobs)):
                    fail('initial asset provenance lacks matching frozen author assignment: ' + aid)
                if revision > 1:
                    predecessor = versions.get((aid, revision - 1))
                    link = record.get('lineage', {})
                    if not predecessor or not link.get('repair_job_id') or link['repair_job_id'] != job.get('job_id') or {embedded(k): v for k, v in job.get('input_hashes', {}).items()}.get(predecessor[1]) != sha(read(package / 'files', predecessor[1])):
                        fail('repair assignment does not bind predecessor and job: ' + str(key))
                revision_contributors[key] = job.get('worker_identity')
        else:
            # V1 has no revision-to-job binding. Even a single named author
            # cannot establish who made a repair; migrate such deliveries to
            # v1.1 with the original repair assignments and revision bindings.
            for a in allassets:
                jobs = [j for j, _, _ in author_jobs if a['id'] in j.get('allocated_asset_ids', [])]
                if len(jobs) != 1 or a.get('revision') != 1:
                    fail('v1 asset author or revision provenance is ambiguous: ' + a['id'])
                else:
                    revision_contributors[(a['id'], 1)] = jobs[0].get('worker_identity')
                    owned = [embedded(p) for p in jobs[0].get('owned_paths', []) if isinstance(p, str) and p.endswith('/')]
                    sources = []
                    for source in inventory:
                        if not source.endswith('.jsonl') or not any(source.startswith(prefix) for prefix in owned):
                            continue
                        try:
                            source_rows = rows(source)
                        except (ValueError, OSError, UnicodeDecodeError):
                            continue
                        if any(row.get('id') == a['id'] and row.get('revision') == 1 and content_hash(row) == content_hash(a) for row in source_rows):
                            sources.append(source)
                    if len(sources) != 1:
                        fail('v1 asset source missing or ambiguous; migrate to v1.1: ' + a['id'])
                    else:
                        revision_sources[(a['id'], 1)] = (sources[0], sha(read(package / 'files', sources[0])))
        # Lexical authors whose approved objectives feed this asset are relevant
        # to its review, in addition to all authors of its retained revisions.
        objective_authors = {}
        for a in allassets:
            authors = objective_authors.setdefault(a['id'], set())
            for job, freezes, _ in author_jobs:
                if a['id'] not in job.get('allocated_asset_ids', []):
                    continue
                for freeze in freezes:
                    if a.get('sense_id') in freeze.get('ready_sense_ids', []):
                        path = embedded(freeze.get('review_report'))
                        authors.update(lexical_authors.get(path, set()))
        def authors_at_revision(aid, revision):
            authors = set(objective_authors.get(aid, set()))
            authors.update(identity for (asset_id, authored_revision), identity in revision_contributors.items()
                           if asset_id == aid and (type(revision) is not int or authored_revision <= revision))
            return authors
        mechanical = set()
        for name in manifest['mechanical_checks']:
            report = load(package / 'files', name)
            if report.get('validator_sha256') != deps.get('content/tools/validate.py') or not report.get('command') or report.get('source') != manifest['assets'] or report.get('source_sha256') != next((f['sha256'] for f in manifest['files'] if f['path'] == manifest['assets']), None):
                fail('mechanical report lacks exact source and validator binding: ' + name)
                continue
            for item in report.get('records', []):
                a = assets.get(item.get('asset_id'))
                if a and item.get('revision') == a['revision'] and item.get('content_sha256') == content_hash(a) and item.get('passed') is True and item.get('issues') == []:
                    mechanical.add(a['id'])
        reviewed, accepted = set(), set()
        for name in manifest['reviews']:
            report = load(package / 'files', name)
            reviewer = report.get('reviewer_identity')
            if not report.get('job_id') or not report.get('reviewer_model') or not report.get('reasoning_effort'):
                fail('review lacks identity and model provenance: ' + name)
            decisions = report.get('assets', [])
            for d in decisions:
                a = assets.get(d.get('asset_id'))
                revision = d.get('revision', d.get('input_revision'))
                if a and revision != a.get('revision'):
                    previous = versions.get((a['id'], revision))
                    if not previous or d.get('input_content_sha256', d.get('content_sha256')) != content_hash(previous[0]):
                        fail('review does not bind retained revision: ' + str(d.get('asset_id')))
                    if not reviewer or reviewer in authors_at_revision(a['id'], revision) or d.get('reviewer_identity', reviewer) != reviewer:
                        fail('review is not independent: ' + a['id'])
                    continue
                if not a or revision != a.get('revision') or d.get('input_content_sha256', d.get('content_sha256')) != content_hash(a):
                    fail('review does not bind current asset: ' + str(d.get('asset_id')))
                    continue
                if not reviewer or reviewer in authors_at_revision(a['id'], revision) or d.get('reviewer_identity', reviewer) != reviewer:
                    fail('review is not independent: ' + a['id'])
                    continue
                reviewed.add(a['id'])
                if d.get('decision') == 'accepted_draft':
                    assignment_path = report.get('assignment_path')
                    if not bound_file(assignment_path, report.get('assignment_sha256')):
                        fail('accepted review lacks pinned reviewer assignment: ' + a['id'])
                    else:
                        review_job = load(package / 'files' if assignment_path in inventory else repo, assignment_path)
                        if (review_job.get('job_id') != report['job_id'] or review_job.get('worker_identity') != reviewer or review_job.get('model') != report['reviewer_model'] or review_job.get('reasoning_effort') != report['reasoning_effort'] or a['id'] not in review_job.get('allocated_asset_ids', [])):
                            fail('reviewer assignment mismatch: ' + a['id'])
                        pins = {embedded(k): v for k, v in review_job.get('input_hashes', {}).items()}
                        if not pins or any(not bound_file(path, digest) for path, digest in pins.items()):
                            fail('reviewer assignment has unbound inputs: ' + a['id'])
                        source = revision_sources.get((a['id'], a['revision']))
                        asset_hash = next((f['sha256'] for f in manifest['files'] if f['path'] == manifest['assets']), None)
                        if pins.get(manifest['assets']) != asset_hash and (not source or pins.get(source[0]) != source[1]):
                            fail('reviewer assignment does not pin exact asset source: ' + a['id'])
                    if a.get('type') in ('reading', 'listening'):
                        phase_a_path, keys_path = report.get('phase_A_path'), report.get('keys_B_path')
                        phase_b_path = report.get('phase_B_assignment_path')
                        if not bound_file(phase_a_path, report.get('phase_A_sha256')) or not bound_file(keys_path, report.get('keys_B_sha256')) or not bound_file(phase_b_path, report.get('phase_B_assignment_sha256')) or report.get('phase_A_unchanged') is not True or not bound_file(assignment_path, report.get('assignment_sha256')):
                            fail('receptive review lacks pinned blind/reveal evidence: ' + a['id'])
                        else:
                            def evidence_json(path):
                                return load(package / 'files' if path in inventory else repo, path)
                            phase_a = evidence_json(phase_a_path)
                            phase_b = evidence_json(phase_b_path)
                            key_assets = evidence_json(keys_path).get('assets', [])
                            blind_raw = review_job.get('lexical_packet')
                            blind_path = embedded(blind_raw)
                            blind_hash = review_job.get('input_hashes', {}).get(blind_raw)
                            if not bound_file(blind_path, blind_hash):
                                fail('blind packet lacks original assignment pin: ' + a['id'])
                            else:
                                blind = evidence_json(blind_path)
                                pins = {embedded(k): v for k, v in phase_b.get('input_hashes', {}).items()}
                                if (phase_b.get('phase') != 'B' or phase_b.get('job_id') != report['job_id'] or phase_b.get('worker_identity') != reviewer or phase_b.get('phase_A_sha256') != report['phase_A_sha256'] or phase_b.get('original_assignment_sha256') != report['assignment_sha256'] or pins.get(assignment_path) != report['assignment_sha256'] or pins.get(phase_a_path) != report['phase_A_sha256'] or pins.get(keys_path) != report['keys_B_sha256']):
                                    fail('phase B assignment does not bind original, answers and keys: ' + a['id'])
                                if phase_a.get('job_id') != report['job_id'] or phase_a.get('worker_identity') != reviewer or phase_a.get('blind_input_sha256') != blind_hash or blind.get('phase') != 'blind_solve':
                                    fail('phase A identity or blind input mismatch: ' + a['id'])
                                # No answer-bearing metadata may enter the blind
                                # packet, even if its bytes were honestly pinned.
                                def bilingual_fields(value):
                                    return value is None or (isinstance(value, dict) and set(value) <= {'en', 'zh'} and all(isinstance(v, str) for v in value.values()))
                                if set(blind) != {'phase', 'assets'}:
                                    fail('blind packet contains non-learner fields: ' + a['id'])
                                blind_assets = blind.get('assets', [])
                                answer_assets = phase_a.get('assets', [])
                                def index(items, key):
                                    if not isinstance(items, list) or not items or not all(isinstance(x, dict) and x.get(key) for x in items):
                                        return {}
                                    result = {x[key]: x for x in items}
                                    return result if len(result) == len(items) else {}
                                ba, aa, ka = index(blind_assets, 'asset_id'), index(answer_assets, 'asset_id'), index(key_assets, 'id')
                                if not ba or set(ba) != set(aa) or set(ba) != set(ka) or a['id'] not in ba:
                                    fail('blind solve or revealed key asset set incomplete: ' + a['id'])
                                for bid, item in ba.items():
                                    answer, keyed = aa.get(bid, {}), ka.get(bid, {})
                                    allowed = {'asset_id', 'input_revision', 'input_content_sha256', 'type', 'text', 'instructions', 'scenario', 'questions'}
                                    if keyed.get('type') == 'listening':
                                        allowed |= {'speakers', 'turns'}
                                    speakers, turns = item.get('speakers', []), item.get('turns', [])
                                    if (set(item) - allowed or ('type' in item and item['type'] != keyed.get('type')) or not bilingual_fields(item.get('instructions')) or not bilingual_fields(item.get('scenario')) or not isinstance(speakers, list) or not all(isinstance(x, dict) and set(x) <= {'id', 'role'} for x in speakers) or not isinstance(turns, list) or not all(isinstance(x, dict) and set(x) <= {'speaker', 'text'} for x in turns)):
                                        fail('blind asset contains non-learner fields: ' + bid)
                                    payload = keyed.get('payload', {})
                                    if 'scenario' in item:
                                        scenario = payload.get('scenario')
                                        projected = {k: scenario[k] for k in ('en', 'zh') if isinstance(scenario, dict) and k in scenario}
                                        if item['scenario'] != projected:
                                            fail('blind scenario differs from revealed asset: ' + bid)
                                    for field, fields in [('speakers', ('id', 'role')), ('turns', ('speaker', 'text'))]:
                                        if field in item:
                                            source = payload.get(field, [])
                                            projected = [{k: row[k] for k in fields if k in row} for row in source if isinstance(row, dict)]
                                            if item[field] != projected:
                                                fail('blind ' + field + ' differ from revealed asset: ' + bid)
                                    if item.get('input_revision') != keyed.get('revision') or item.get('input_content_sha256') != content_hash(keyed) or answer.get('input_revision') != item.get('input_revision') or answer.get('input_content_sha256') != item.get('input_content_sha256'):
                                        fail('blind solve revision/content mismatch: ' + bid)
                                    if bid == a['id'] and content_hash(keyed) != content_hash(a):
                                        fail('revealed key is not current asset: ' + bid)
                                    if item.get('text') != keyed.get('text') or item.get('instructions') != keyed.get('instructions'):
                                        fail('blind packet text differs from revealed asset: ' + bid)
                                    questions = index(item.get('questions', []), 'id')
                                    responses = index(answer.get('answers', []), 'question_id')
                                    keyed_questions = index(keyed.get('payload', {}).get('questions', []), 'id')
                                    if not questions or set(questions) != set(responses) or set(questions) != set(keyed_questions):
                                        fail('blind solve question set incomplete: ' + bid)
                                    for qid, question in questions.items():
                                        response = responses.get(qid, {})
                                        choices = question.get('options', [])
                                        keyed_question = keyed_questions.get(qid, {})
                                        if set(question) != {'id', 'prompt', 'options'} or not bilingual_fields(question.get('prompt')) or not all(isinstance(o, dict) and set(o) == {'id', 'text'} and bilingual_fields(o.get('text')) for o in choices) or question.get('prompt') != keyed_question.get('prompt') or choices != keyed_question.get('options') or response.get('answer') not in [o.get('id') for o in choices if isinstance(o, dict)] or not isinstance(response.get('reasoning'), str) or not response['reasoning'].strip():
                                            fail('blind solve answer or question mismatch: ' + bid)
                    if any(f.get('severity') in ('blocking', 'major') for f in d.get('findings', []) if isinstance(f, dict)):
                        fail('accepted review has blocking findings: ' + a['id'])
                    if a['id'] not in mechanical:
                        fail('accepted draft lacks mechanical checks: ' + a['id'])
                    accepted.add(a['id'])
        for a in allassets:
            status = a.get('status', {})
            if not isinstance(status, dict):
                fail('invalid asset status: ' + str(a.get('id')))
                continue
            if status.get('mechanical') == 'passed' and a['id'] not in mechanical:
                fail('mechanical status lacks evidence: ' + a['id'])
            if status.get('model_review') in ('passed', 'accepted_draft') and a['id'] not in accepted:
                fail('review status lacks accepted current review: ' + a['id'])
            if status.get('human_review') not in (None, 'pending') or status.get('publication') not in (None, 'draft'):
                fail('worker package cannot claim human or publication approval: ' + a['id'])
        authored = {a['id'] for a in allassets if isinstance(a.get('status'), dict) and a['status'].get('generation') == 'authored'}
        if not accepted <= authored:
            fail('accepted draft is not authored')
        # These are local structural diagnostics, not corpus-wide sequence gates.
        def ready(reserve_count):
            return structurally_ready(taught, inventories, allassets, accepted, reserve_count, find)
        quantities = {}
        for q in manifest['quantities']:
            key = (q['entry_id'], q['sense_id'], q['type'])
            if key in quantities:
                fail('duplicate quantity: ' + str(key))
            quantities[key] = q
        kinds = {'listening': 3, 'reading': 3, 'speaking': 3, 'writing': 3, 'introduction': 1}
        expected_keys = {(item['entry_id'], sense, kind) for item in inventories for sense in item['taught_sense_ids'] for kind in kinds}
        if set(quantities) != expected_keys:
            fail('quantities must cover every taught sense and type')
        required = 0
        for entry, sense, kind in expected_keys:
            extras = sum(x['quantity'] for x in release.get('extra_requirements', []) if x.get('entry_id') == entry and x.get('sense_id') == sense and x.get('type') == kind)
            target = kinds[kind] + extras
            subset = {a['id'] for a in allassets if (a.get('entry_id'), a.get('sense_id'), a.get('type')) == (entry, sense, kind)}
            expected = {'required': target, 'authored': len(subset & authored), 'mechanically_valid': len(subset & mechanical), 'model_reviewed': len(subset & reviewed), 'accepted_draft': len(subset & accepted), 'remaining': max(0, target - len(subset & accepted))}
            required += target
            if (entry, sense, kind) in quantities and any(quantities[(entry, sense, kind)][k] != v for k, v in expected.items()):
                fail('incorrect quantity: ' + str((entry, sense, kind)))
        progress = manifest['progress']
        expected = {'required': required, 'authored': len(authored), 'mechanically_valid': len(mechanical), 'model_reviewed': len(reviewed), 'accepted_draft': len(accepted)}
        for key, value in expected.items():
            if progress[key] != value:
                fail('incorrect progress count: ' + key)
        if progress['initial_primary_ready'] or progress['full_reserve_ready']:
            fail('family readiness requires corpus-wide integration checks')
        for key, count in [('initial_primary', 3), ('full_reserve', 5)]:
            if manifest['family_readiness'][key]['structurally_ready'] != ready(count):
                fail('incorrect family structural diagnostic: ' + key)
        if manifest['status'] == 'complete':
            if {row.get('id') for row in lexical['lexicon']} != entries:
                fail('complete delivery missing whole-entry lexicon rows')
            if not taught <= {row.get('id') for row in lexical['senses']}:
                fail('complete delivery missing taught sense records')
            if not ready(3) or any(q['remaining'] for q in quantities.values()) or manifest['blocked'] or manifest['remaining'] or manifest['restart']:
                fail('complete delivery lacks initial draft scope or has unresolved work')
            if not manifest['family_links']:
                fail('complete delivery requires family relationship evidence')
        elif not manifest['remaining'] or not manifest['restart']:
            fail('incomplete delivery needs remaining work and restart actions')
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        fail('invalid delivery: ' + str(exc))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package')
    parser.add_argument('--repo', default=str(HERE.parents[2]))
    args = parser.parse_args()
    errors = validate(args.package, args.repo)
    print(json.dumps({'valid': not errors, 'errors': errors}, ensure_ascii=False, indent=2))
    return bool(errors)


if __name__ == '__main__':
    sys.exit(main())
