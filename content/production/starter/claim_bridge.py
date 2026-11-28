#!/usr/bin/env python3
"""Prepare a claims.py transition for GitHub connector CAS transport.

This does NOT claim anything. Publish the exact ledger on the SAME ownership
branch using a parented commit and update_ref(expected_sha=...). Read back the
ref and ledger. A rejected CAS requires a new inspected snapshot, never retry.
"""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import verify_release
spec=importlib.util.spec_from_file_location('claims',HERE.parent/'parallel/claims.py')
claims=importlib.util.module_from_spec(spec);spec.loader.exec_module(claims)


def prepare(snapshot, expected_sha, identity, operation, expected_state=None, target_state=None, delivery_sha256=None):
    if not re.fullmatch('[0-9a-f]{40}',expected_sha):raise ValueError('exact existing ownership commit required')
    errors=verify_release.verify()
    if errors:raise ValueError('; '.join(errors))
    ledger=copy.deepcopy(claims.validate_snapshot(snapshot))
    assignment=json.loads((HERE/'assignments.json').read_text())['assignments'][0]
    kwargs={'release_id':'mandarin-starter-20261106-v1','run_id':identity['run_id'],'token':identity['token'],'assignment_id':assignment['assignment_id']}
    if operation=='claim':kwargs['entry_ids']=assignment['entry_ids']
    else:
        kwargs.update(expected_state=expected_state)
        if operation=='transition':kwargs.update(target_state=target_state,delivery_sha256=delivery_sha256)
    claims.apply(ledger,operation,**kwargs);claims.validate_snapshot(ledger)
    return {'expected_sha':expected_sha,'ref':claims.REF,'parent':expected_sha,'ledger':ledger,'publication_status':'prepared_only; remote CAS and readback required'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('operation',choices=['claim','transition','release']);p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--expected-sha',required=True);p.add_argument('--identity',type=Path,required=True);p.add_argument('--expected-state');p.add_argument('--target-state');p.add_argument('--delivery-sha256');p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    try:
        result=prepare(json.loads(args.snapshot.read_text()),args.expected_sha,json.loads(args.identity.read_text()),args.operation,args.expected_state,args.target_state,args.delivery_sha256)
        with args.output.open('x') as stream:json.dump(result,stream,sort_keys=True);stream.write('\n')
        print('Prepared candidate only; remote ownership unchanged.');return 0
    except (ValueError,KeyError,OSError) as exc:print(str(exc),file=sys.stderr);return 1


if __name__=='__main__':sys.exit(main())
