#!/usr/bin/env python3
"""Verify PR #67's five screened objectives without editing or repinning them."""
import argparse
import json
from pathlib import Path
import starter


def verify(directory):
    migration=starter.read(starter.HERE/'migration-v2.json')
    results=[]
    for original,expected in migration['compatible_frozen_objectives'].items():
        path=Path(directory)/Path(original).name
        if starter.file_hash(path)!=expected:
            raise ValueError('historical objective byte hash mismatch: '+original)
        obj=starter.read(path)
        entry=starter.check_objective(obj)
        results.append({'entry_id':entry['id'],'form':entry['canonical_form'],'original_path':original,'sha256':expected,'objective_sha256':starter.objective_hash(obj),'screen_reused':True})
    return {'compatible':True,'source_checkpoint_commit':migration['prior_checkpoint_commit'],'objects_preserved':results,'new_approvals':0,'lesson_assets':0}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--directory',type=Path,required=True);args=parser.parse_args()
    print(json.dumps(verify(args.directory),ensure_ascii=False,indent=2))
