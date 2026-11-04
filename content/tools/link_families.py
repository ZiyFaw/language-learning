#!/usr/bin/env python3
"""Conservatively link reviewed leakage groups. Default is read-only dry-run; --apply writes versioned corrections."""
import argparse
from collections import defaultdict
import copy
import hashlib
import json
from pathlib import Path
import tempfile

ROOT=Path(__file__).resolve().parents[1]
VERSION='family-linker-0.1.0'

def digest(data):return hashlib.sha256(data).hexdigest()
def canonical(record):return json.dumps(record,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def load_rows(path):return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]
def jsonl(rows):return ''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in rows).encode('utf-8')
def atomic_write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,prefix='.'+path.name,delete=False) as handle:
        handle.write(data);temp=Path(handle.name)
    temp.replace(path)

class UnionFind:
    def __init__(self,keys):self.parent={k:k for k in keys}
    def find(self,x):
        while self.parent[x]!=x:
            self.parent[x]=self.parent[self.parent[x]];x=self.parent[x]
        return x
    def join(self,x,y):
        a,b=sorted((self.find(x),self.find(y)));self.parent[b]=a

def plan(root):
    root=Path(root);manifest=json.loads((root/'manifests/family-links.json').read_text())
    files=sorted((root/'batches').glob('**/assets.jsonl'));snapshots={p:p.read_bytes() for p in files}
    rows={p:load_rows(p) for p in files};assets={};paths={}
    for path,records in rows.items():
        for record in records:
            rid=record['id']
            if rid in assets:raise ValueError(f'Duplicate asset ID: {rid}')
            if record['dataset_version']!=manifest['dataset_version']:raise ValueError(f'Dataset version mismatch: {rid}')
            assets[rid]=record;paths[rid]=path
    uf=UnionFind(assets);oldfamilies=defaultdict(list)
    for rid,asset in assets.items():oldfamilies[asset['content_family_id']].append(rid)
    for members in oldfamilies.values():
        for rid in members[1:]:uf.join(members[0],rid)
    edges=manifest['edges'];edgeids=set()
    for edge in edges:
        if edge['id'] in edgeids:raise ValueError(f"Duplicate edge ID: {edge['id']}")
        edgeids.add(edge['id'])
        left,right=edge['asset_ids']
        if left not in assets or right not in assets:raise ValueError(f"Missing exact referenced asset: {edge['asset_ids']}")
        for evidence in edge['evidence']:
            review=json.loads((root/evidence['path']).read_text())
            if review.get('review_id')!=evidence['review_id']:raise ValueError(f"Review identity mismatch: {evidence['path']}")
            findings={f.get('id',f.get('finding_id')) for f in review.get('findings',[])}
            if evidence['finding_id'] not in findings:raise ValueError(f"Missing review finding: {evidence}")
        uf.join(left,right)
    groups=defaultdict(list)
    for rid in assets:groups[uf.find(rid)].append(rid)
    proposed=copy.deepcopy(assets);changes=[];family_records=[];alias_to_ids=defaultdict(set)
    for members in sorted(groups.values(),key=lambda m:sorted(m)[0]):
        members=sorted(members);member_set=set(members)
        related=[e for e in edges if set(e['asset_ids'])<=member_set]
        explicit_ids=sorted({e['equivalence_id'] for e in related})
        old_ids=sorted({assets[a]['content_family_id'] for a in members})
        # Explicit IDs are pinned in the manifest, not recomputed from mutable text.
        new_id=explicit_ids[0] if explicit_ids else old_ids[0]
        for rid in members:
            old=assets[rid];alias_to_ids[old['content_family_id']].add(new_id)
            if old['content_family_id']==new_id:continue
            new=proposed[rid];new['content_family_id']=new_id;new['revision']=old['revision']+1
            lineage=copy.deepcopy(old.get('lineage',{}));lineage['supersedes']=f"{rid}@{old['revision']}"
            lineage['family_linkage']={'tool_version':VERSION,'manifest_version':manifest['version'],'edge_ids':[e['id'] for e in related],'previous_family_id':old['content_family_id'],'reason':'Reviewed conservative cross-modal exposure exclusion; no text or assessment-key change.'}
            new['lineage']=lineage
            # Strong preservation check: all fields except the three permitted changes remain equal.
            before={k:v for k,v in old.items() if k not in ('revision','content_family_id','lineage')}
            after={k:v for k,v in new.items() if k not in ('revision','content_family_id','lineage')}
            if before!=after:raise AssertionError(f'Unexpected content/status mutation: {rid}')
            changes.append({'asset_id':rid,'path':str(paths[rid].relative_to(root)),'prior_revision':old['revision'],'new_revision':new['revision'],'prior_family_id':old['content_family_id'],'new_family_id':new_id,'prior_record_sha256':digest(canonical(old)),'new_record_sha256':digest(canonical(new))})
        family_records.append({'id':new_id,'version':manifest['version'],'dataset_version':manifest['dataset_version'],'member_asset_ids':members,'asset_versions':{rid:proposed[rid]['revision'] for rid in members},'prior_family_aliases':old_ids,'equivalence_id_aliases':explicit_ids,'relationship':'conservative_exposure_exclusion' if related else 'existing_author_family','edge_ids':[e['id'] for e in related],'evidence':[x for e in related for x in e['evidence']],'editorial_approval':'pending','runtime_rule':'Prior exposure to any family member excludes all members from fresh unassisted assessment for that cycle; this grouping does not claim identical meanings or grant mastery.'})
    if any(len(ids)!=1 for ids in alias_to_ids.values()):raise AssertionError('A prior family split across equivalence groups')
    if len({f['id'] for f in family_records})!=len(family_records):raise AssertionError('Duplicate resulting family IDs')
    for edge in edges:
        if len({proposed[r]['content_family_id'] for r in edge['asset_ids']})!=1:raise AssertionError('Edge not transitively unified')
    report={'tool_version':VERSION,'manifest_version':manifest['version'],'dataset_version':manifest['dataset_version'],'mode':'dry_run','asset_count':len(assets),'explicit_edge_count':len(edges),'family_count':len(family_records),'changed_asset_count':len(changes),'checks':{'unique_asset_ids':True,'exact_edge_references_exist':True,'review_findings_exist':True,'prior_family_members_not_split':True,'transitive_consistency':True,'text_questions_payload_statuses_unchanged':True},'changes':changes,'source_snapshots':{str(p.relative_to(root)):digest(raw) for p,raw in snapshots.items()},'human_review':'not_obtained','publication_approval':False}
    return {'root':root,'manifest':manifest,'rows':rows,'snapshots':snapshots,'assets':assets,'proposed':proposed,'families':family_records,'report':report}

def apply(prepared):
    root=prepared['root'];report=prepared['report'];changes=report['changes']
    if not changes and (root/'data/content-families.jsonl').exists():
        report['mode']='already_linked_no_write'
        return report
    # Coordinator must freeze writers. Fail if any input changed since planning.
    for path,raw in prepared['snapshots'].items():
        if path.read_bytes()!=raw:raise RuntimeError(f'Concurrent asset edit detected: {path}')
    backups=defaultdict(list)
    for change in changes:
        path=root/change['path'];backups[path.parent/'revisions/coordinator-family-prior.jsonl'].append(prepared['assets'][change['asset_id']])
    archive_updates={}
    for path,prior in backups.items():
        existing=load_rows(path) if path.exists() else []
        keyed={(r['id'],r['revision']):r for r in existing}
        for record in prior:
            key=(record['id'],record['revision'])
            if key in keyed and keyed[key]!=record:raise RuntimeError(f'Conflicting prior revision archive: {key}')
            if key not in keyed:existing.append(record);keyed[key]=record
        archive_updates[path]=jsonl(existing)
    # Persist all recovery records before changing any current asset file.
    for path,data in archive_updates.items():atomic_write(path,data)
    changed_paths={root/c['path'] for c in changes}
    for path in sorted(changed_paths):
        atomic_write(path,jsonl([prepared['proposed'][r['id']] for r in prepared['rows'][path]]))
    atomic_write(root/'data/content-families.jsonl',jsonl(prepared['families']))
    report['mode']='applied';report['revision_archives']=[str(p.relative_to(root)) for p in sorted(archive_updates)]
    atomic_write(root/'reports/family-repair.json',(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',type=Path,default=ROOT);parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    prepared=plan(args.root);report=apply(prepared) if args.apply else prepared['report']
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
