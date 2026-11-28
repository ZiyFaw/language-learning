#!/usr/bin/env python3
"""Reproduce unchanged delivery validator on original and manifest-only correction."""
import hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path

BASE = Path('/workspace/mandarin-e000501-e000505/content/staging/parallel/range-e000501-e000505/e5a16837dcb8ae85b7625969c22df8bd')
PACKAGE = BASE / 'delivery-v2-user-stop-s000305'
REPO = Path('/workspace/mandarin-release-v2-ab562058')
VALIDATOR = REPO / 'content/production/parallel/delivery.py'
ASSIGNMENT = Path(__file__).with_name('assignment.json')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
for p, digest in json.loads(ASSIGNMENT.read_text())['input_hashes'].items():
    assert sha(Path(p)) == digest, f'input pin mismatch: {p}'
assert subprocess.check_output(['git', '-C', str(REPO), 'rev-parse', 'HEAD'], text=True).strip() == 'ab5620589f0480211f6684fb8f068981c5f4a1d6'
assert sha(VALIDATOR) == '67844039b9cc862c1d6931f18fb56283b42284c26e65f3874897469d3f275ea8'
def validate(pkg):
    result = subprocess.run([sys.executable, str(VALIDATOR), str(pkg), '--repo', str(REPO)], text=True, capture_output=True, check=False)
    assert result.returncode in (0, 1), result.stderr
    return json.loads(result.stdout)
original = validate(PACKAGE)
assert len(original['errors']) == 2 and all(e.startswith('missing or wrong file kind: staging/') for e in original['errors']), original
with tempfile.TemporaryDirectory(prefix='lineage-path-regression-') as tmp:
    copy = Path(tmp) / 'package'
    shutil.copytree(PACKAGE, copy)
    manifest_file = copy / 'delivery.json'
    manifest = json.loads(manifest_file.read_text())
    bad = [p for p in manifest['lineage'] if not p.startswith('content/')]
    assert len(bad) == 2
    manifest['lineage'] = [p if p.startswith('content/') else 'content/' + p for p in manifest['lineage']]
    for p in bad:
        items = [x for x in manifest['files'] if x['path'] == 'content/' + p]
        assert len(items) == 1 and items[0]['kind'] == 'evidence'
        items[0]['kind'] = 'lineage'
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    corrected = validate(copy)
    affected = ['a-000502-speaking-001', 'a-000502-speaking-002', 'a-000502-speaking-003', 'a-000502-writing-002', 'a-000502-writing-003']
    for aid in affected:
        assert 'incomplete or stale lineage: ' + aid in corrected['errors'], corrected
    print(json.dumps({'original': original, 'manifest_only_correction': corrected, 'source_pins_verified': True}, ensure_ascii=False, indent=2))
