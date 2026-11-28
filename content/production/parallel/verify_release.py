#!/usr/bin/env python3
"""Verify an immutable production release, without updating any global reports."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import release_compat

CONTROL = Path('content/production/parallel')
KEYS = ('sense_ids', 'pattern_ids', 'pronunciation_ids', 'asset_ids', 'family_ids')

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text())

def verify(root):
    root = Path(root).resolve()
    errors = []
    def require(test, message):
        if not test:
            errors.append(message)
    def pins(mapping):
        for name, expected in mapping.items():
            p = root / name
            require(not p.is_symlink() and p.resolve().is_relative_to(root), 'unsafe input path: '+name)
            require(p.is_file() and digest(p) == expected, 'input hash mismatch: '+name)
    release = read(root / CONTROL / 'release.json')
    assignment_doc = read(root / CONTROL / 'assignments.json')
    pools = read(root / CONTROL / 'reservations.json')
    try:
        release_compat.controls(root, release, assignment_doc, pools)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(str(exc))
    pins(release['input_hashes'])
    require(release['initial_scope']=={'listening_per_entry':3,'reading_per_entry':3,'listening_per_sense':3,'reading_per_sense':3,'speaking_per_sense':3,'writing_per_sense':3,'introduction_per_sense':1},'initial quotas changed')
    reserve = release['full_runtime_reserves']
    require(reserve['primary_families_per_enabled_modality']==3 and reserve['replacement_families_per_enabled_modality']==2,'reserve policy weakened')
    require(release['readiness']['publication_ready'] is False,'false publication readiness')
    legacy = read(root / pools['legacy_reservations']['path'])
    require(digest(root/pools['legacy_reservations']['path'])==pools['legacy_reservations']['sha256'],'legacy reservations changed')
    require(legacy['reservations']==pools['preserved_legacy_reservations'],'historical reservations not preserved')
    occupied={k:set() for k in KEYS}
    for item in legacy['reservations']:
        for k in KEYS:occupied[k].update(item.get(k,[]))
    for table,key in [('senses','sense_ids'),('patterns','pattern_ids'),('pronunciations','pronunciation_ids')]:
        for line in (root/f'content/data/{table}.jsonl').read_text().splitlines():occupied[key].add(json.loads(line)['id'])
    for p in (root/'content/batches').rglob('assets.jsonl'):
        for line in p.read_text().splitlines():
            row=json.loads(line);occupied['asset_ids'].add(row['id']);occupied['family_ids'].add(row['content_family_id'])
    lex={r['id']:r for r in map(json.loads,(root/'content/data/lexicon.jsonl').read_text().splitlines())}
    ids=set();aids=set();registry=read(root/'content/manifests/id-registry.json')
    for a in assignment_doc['assignments']:
        aid=a['assignment_id']; entries=a['entry_ids']
        require(aid not in aids,'duplicate assignment');aids.add(aid)
        require(not ids.intersection(entries),'overlapping assignment');ids.update(entries)
        require(len(entries)==len(set(entries)) and set(entries)<=lex.keys() and set(entries)<=set(registry.values()),'unknown/duplicate stable entry ID')
        bounds=a['range'];require(entries==[f'e{n:06d}' for n in range(int(bounds['start'][1:]),int(bounds['end'][1:])+1)],'range is not inclusive stable IDs')
        require(all(len(c)<=3 for c in a['cohorts']) and sum(a['cohorts'],[])==entries,'invalid bounded cohorts')
        require(a['canonical_write_permission'] is False,'worker global write permission')
        pins(a['input_hashes']);require(digest(root/a['frozen_assignment'])==a['frozen_assignment_sha256'],'frozen assignment hash mismatch')
        frozen=read(root/a['frozen_assignment']);require(frozen['entry_ids']==entries and frozen['input_hashes']==a['input_hashes'],'frozen scope drift')
        rr=[r for r in pools['reservations'] if r['assignment_id']==aid]
        require(len(rr)==1,'missing/duplicate reservation')
        if len(rr)!=1:continue
        r=rr[0];require(r['entry_ids']==entries,'pool scope mismatch')
        for key in KEYS:
            values=r[key];require(len(values)==len(set(values)),'duplicate pool IDs: '+key)
            require(not occupied[key].intersection(values),'ID collision: '+key);occupied[key].update(values)
            require(sum([p[key] for p in r['entry_pools']],[])==values,'entry subpools mismatch: '+key)
        require([p['entry_id'] for p in r['entry_pools']]==entries,'entry subpool scope')
        for ep in r['entry_pools']:
            for key,prefix in [('sense_ids','s'),('pattern_ids','p'),('pronunciation_ids','pr')]:
                require(all(re.fullmatch(prefix+r'\d{6}',x) for x in ep[key]),'invalid namespace '+key)
            for key,prefix in [('asset_ids','a'),('family_ids','f')]:
                pattern=prefix+'-'+ep['entry_id'][1:]+r'-(listening|reading|speaking|writing|introduction)-\d{3}'
                require(all(re.fullmatch(pattern,x) for x in ep[key]),'invalid entry-scoped namespace '+key)
    require(set(r['assignment_id'] for r in pools['reservations'])==aids,'orphan reservation')
    app=release['application_contract']
    for name,expected in app['file_sha256'].items():
        proc=subprocess.run(['git','-C',str(root),'show',app['commit']+':'+name],capture_output=True)
        require(proc.returncode==0 and hashlib.sha256(proc.stdout).hexdigest()==expected,'inspected application hash unavailable/mismatch: '+name)
    return errors

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[3])
    args=parser.parse_args()
    try: errors=verify(args.repo)
    except (OSError,ValueError,KeyError,TypeError) as exc: errors=[str(exc)]
    print(json.dumps({'valid':not errors,'errors':errors},indent=2))
    return bool(errors)

if __name__=='__main__':sys.exit(main())
