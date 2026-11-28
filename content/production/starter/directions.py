"""Select starter-only directions with exact independent review bindings."""
import hashlib
import json
from pathlib import Path

CONTROL = Path('content/production/starter')


def content_hash(component):
    data = {k: v for k, v in component.items() if k != 'content_sha256'}
    return hashlib.sha256((json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',', ':'))+'\n').encode()).hexdigest()


def load(root):
    root = Path(root)
    profile = json.loads((root/CONTROL/'profile.json').read_text())
    config = profile['directions']
    # The release pins both files; accept no path supplied by a production job.
    if config['path'] != 'content/production/starter/receptive-directions-v1.json':
        raise ValueError('starter directions path mismatch')
    document = json.loads((root/config['path']).read_text())
    if document['review_path'] != 'content/production/starter/reviews/directions-v1.json':
        raise ValueError('starter directions review path mismatch')
    report = json.loads((root/document['review_path']).read_text())
    if report['scope'] != 'starter_bilingual_directions_only' or report['independent'] is not True:
        raise ValueError('independent starter directions review required')
    if (not report['reviewer_identity'] or report['reasoning_effort'] != 'high'
            or not report['requested_model'] or 'actual_model' not in report
            or not report['reviewed_at']):
        raise ValueError('directions reviewer provenance missing')
    components = document['components']
    if len(components) != 2 or set(config['component_ids']) != {'listening', 'reading'}:
        raise ValueError('exactly two receptive directions components required')
    selected = {}
    for kind in ('listening', 'reading'):
        matches = [c for c in components if c['id'] == config['component_ids'][kind]]
        if len(matches) != 1:
            raise ValueError('missing or duplicate starter directions component')
        c = matches[0]
        if (c['modality'] != kind or c['question_count'] != profile['receptive_questions']
                or c['question_count'] != 1 or c['option_ids'] != ['A','B','C']
                or c['reuse_boundary']['question_count'] != 1
                or c['reuse_boundary']['modality'] != kind
                or c['reuse_boundary']['approves_asset_content'] is not False
                or c['reuse_boundary']['grants_mastery'] is not False):
            raise ValueError('directions/profile reuse boundary mismatch')
        if set(c['value']) != {'zh','en'} or not all(isinstance(v,str) and v.strip() for v in c['value'].values()):
            raise ValueError('bilingual directions required')
        if c['content_sha256'] != content_hash(c):
            raise ValueError('directions content hash mismatch')
        decisions = [d for d in report['decisions'] if d['component_id'] == c['id']]
        if (len(decisions) != 1 or decisions[0]['revision'] != c['revision']
                or decisions[0]['content_sha256'] != c['content_sha256']
                or decisions[0]['decision'] != 'approved_for_starter_reuse'
                or decisions[0]['blocking_findings'] != []
                or report['reviewer_identity'] == c['author_identity']):
            raise ValueError('directions lack independent exact-revision approval')
        selected[kind] = c
    return selected


def for_modality(root, kind):
    return load(root)[kind]['value']
