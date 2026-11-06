#!/usr/bin/env python3
"""Read-only verification of starter release pins and additive allocations."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import directions

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
KEYS=('sense_ids','pattern_ids','pronunciation_ids','asset_ids','family_ids')


def verify(root=ROOT):
    root=Path(root).resolve();here=root/'content/production/starter';errors=[]
    def require(test,message):
        if not test:errors.append(message)
    def read(p):return json.loads((root/p).read_text())
    release=json.loads((here/'release.json').read_text())
    require(release['release_id']=='mandarin-starter-20261106-v2','wrong release')
    for name,expected in release['input_hashes'].items():
        path=root/name
        require(not path.is_symlink() and path.resolve().is_relative_to(root),'unsafe input path')
        require(path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==expected,'input hash mismatch: '+name)
    assignments=read('content/production/starter/assignments.json')
    require(release['allocation_release_id']=='mandarin-starter-20261106-v1','allocation lineage mismatch')
    require(assignments['release_id']==release['allocation_release_id'] and len(assignments['assignments'])==1,'assignment release mismatch')
    migration=read('content/production/starter/migration-v2.json')
    require(migration['target_release_id']==release['release_id'] and migration['source_release_commit']==release['previous_release_commit'],'migration release mismatch')
    old_manifest=read(migration['source_release_manifest'])
    for name,digest in migration['preserved_input_hashes'].items():
        require(old_manifest['input_hashes'].get(name)==digest and release['input_hashes'].get(name)==digest,'preserved input changed: '+name)
    require({'content/production/starter/assignments.json','content/production/starter/reservations.json','content/production/starter/inputs/range-e000601-e000700.json'}<=set(migration['preserved_input_hashes']),'migration allocation/source pins missing')
    profile=read('content/production/starter/profile.json')
    require(profile['id']==release['profile_id']=='mandarin-starter-1.0.1','profile identity mismatch')
    try:
        selected=directions.load(root)
        templates=read('content/production/starter/templates.json')['templates']
        require([t['id'] for t in templates]==profile['template_ids'],'template inventory mismatch')
        for template in templates:
            for kind in ('listening','reading'):
                require(template['instructions'][kind]==selected[kind]['value'],'template/directions mismatch: '+kind)
        schema=read('content/production/starter/asset.schema.json')
        require(schema['properties']['production_profile']['const']==profile['id'],'asset schema profile mismatch')
        for rule in schema['allOf']:
            if rule['if']['properties']['type']['const'] in ('listening','reading'):
                questions=rule['then']['properties']['payload']['properties']['questions']
                require(questions['minItems']==questions['maxItems']==profile['receptive_questions']==1,'schema/profile question-count mismatch')
    except (KeyError,ValueError,TypeError,OSError) as exc:
        errors.append(str(exc))
    a=assignments['assignments'][0];entries=[f'e{i:06}' for i in range(601,701)]
    require(a['entry_ids']==entries and a['assignment_id']=='range-e000601-e000700','exact range mismatch')
    require(sum(a['cohorts'],[])==entries and all(len(c)<=5 for c in a['cohorts']),'invalid cohorts')
    require(a['canonical_write_permission'] is False,'canonical write authorization forbidden')
    require(assignments['concurrency']=={'max_active_assignments':6,'max_author_workers_per_assignment':1,'max_review_workers_per_assignment':1,'max_active_entries_per_assignment':5,'global_integration_writers':1},'unapproved concurrency migration')
    source=[]
    for n in (9,10):
        source += [json.loads(l) for l in (root/f'content/_shards/data/lexicon.jsonl/part-{n:04}.txt').read_text().splitlines()]
    source=[r for r in source if r['id'] in entries]
    packet=read(a['input_packet'])
    require(packet['entry_ids']==entries and packet['entries']==source,'frozen lexical source drift')
    require(source[0]['canonical_form']=='联系' and source[-1]['canonical_form']=='声音','range forms mismatch')
    older=read('content/production/parallel/assignments.json')
    require(not set(entries).intersection(e for item in older['assignments'] for e in item['entry_ids']),'existing allocation overlaps')
    legacy=read('content/production/parallel/reservations.json')
    oldest=read('content/production/id-reservations.json')
    occupied={k:set() for k in KEYS}
    for p in legacy['reservations']+oldest['reservations']:
        for k in KEYS:occupied[k].update(p.get(k,[]))
    for table,key in [('senses','sense_ids'),('patterns','pattern_ids'),('pronunciations','pronunciation_ids')]:
        occupied[key].update(json.loads(l)['id'] for l in (root/f'content/data/{table}.jsonl').read_text().splitlines())
    for line in (root/'content/manifests/current-asset-inventory.jsonl').read_text().splitlines():
        asset=json.loads(line);occupied['asset_ids'].add(asset['id']);occupied['family_ids'].add(asset['content_family_id'])
        require(asset['entry_id'] not in entries,'existing target assets require reconciliation')
    reservations=read(a['reservations'])
    require(reservations['entry_ids']==entries and reservations['release_id']==release['allocation_release_id'],'reservation release/scope mismatch')
    require([p['entry_id'] for p in reservations['entry_pools']]==entries,'entry pool inventory mismatch')
    for p in reservations['entry_pools']:
        for key in KEYS:
            ids=p[key]
            require(len(ids)==len(set(ids)) and not occupied[key].intersection(ids),'reservation collision: '+key)
            occupied[key].update(ids)
            prefix={'sense_ids':'s','pattern_ids':'p','pronunciation_ids':'pr'}.get(key)
            pattern=prefix+r'\d{6}' if prefix else ('a' if key=='asset_ids' else 'f')+'-'+p['entry_id'][1:]+r'-(listening|reading|speaking|writing|introduction)-\d{3}'
            require(all(re.fullmatch(pattern,x) for x in ids),'invalid reserved namespace')
    require(all(release['readiness'][k] is False for k in ('publication_ready','initial_primary_ready','full_reserve_ready')),'false readiness')
    return errors


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',type=Path,default=ROOT);args=p.parse_args()
    try:errors=verify(args.repo)
    except (OSError,KeyError,TypeError,ValueError) as exc:errors=[str(exc)]
    print(json.dumps({'valid':not errors,'errors':errors},indent=2));return bool(errors)


if __name__=='__main__':sys.exit(main())
