"""Reproduce the starter direction conflict without changing shared controls.
Uses the release's synthetic engineering fixture; outputs are not lesson assets.
"""
import copy
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter as s
from test_starter import fixture

obj,job,semantic=fixture()
baseline=s.assemble(obj,job,semantic)
assert s.validate_bundle(baseline)==[]
assert len(baseline['assets'][0]['payload']['questions'])==1
assert 'three questions' in baseline['assets'][0]['instructions']['en']
assert '三个问题' in baseline['assets'][0]['instructions']['zh']
candidate=copy.deepcopy(baseline)
listening=next(a for a in candidate['assets'] if a['type']=='listening')
listening['instructions']={'en':'Listen to the recording and answer the one question.','zh':'听录音，回答一个问题。'}
for field in listening['field_annotations']:
    if field['path']==['instructions','zh']:
        field['text']=listening['instructions']['zh']
        for token in field['tokens']:
            if token['surface']=='三':
                token['surface']='一'
errors=s.validate_bundle(candidate)
assert errors == ['receptive instructions must use pinned reviewed component'], errors
# Preserve structurally valid synthetic annotations so equality is the sole failure.
result={'fixture_kind':'released synthetic engineering fixture; not authored or audited lesson output','baseline_valid':True,'required_question_count':1,'forced_instructions':baseline['assets'][0]['instructions'],'accurate_single_question_instructions':listening['instructions'],'exact_component_rejection':'receptive instructions must use pinned reviewed component','other_candidate_errors':errors,'source_hashes':{p:s.file_hash(ROOT/p) for p in ['content/production/starter/starter.py','content/production/starter/asset.schema.json','content/production/components/receptive-directions-v1.json','content/production/starter/templates.json']}}
print(json.dumps(result,ensure_ascii=False,indent=2))
