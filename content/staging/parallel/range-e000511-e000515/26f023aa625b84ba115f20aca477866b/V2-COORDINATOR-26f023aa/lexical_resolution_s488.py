"""Owned merge of one exact independently reviewed lexical successor, no shared changes."""
import functools,hashlib,json,pathlib
C=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content')
B=C/'staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
@functools.lru_cache(maxsize=1)
def verified_pair():
    old_review=B/'V2-REVIEW-LEX-511-512-26f023aa/review.json'
    new_review=B/'V2-REVIEW-LEX-s488-26f023aa/review.json'
    assert h(old_review)=='71d99f4872ca2b88ab665b188e63cf63dedf97cf5b246c4c5ac3539ac3bab260'
    assert h(new_review)=='973bb51d8cd880b2991f96502a6818e85c9e6b3f52d1782d900947f66ec5ff1d'
    old=json.loads(old_review.read_text());new=json.loads(new_review.read_text())
    assert new['original_review']['sha256']==h(old_review)
    assert new['overall_decision']=='approved_joint_lexical_draft_scope_with_mandatory_future_asset_gates'
    tables=[]
    for report in [old,new]:
        table={}
        for raw,sha in report['reviewed_output_hashes'].items():
            p=C/raw if not raw.startswith('content/') else C.parent/raw
            assert h(p)==sha
            if p.stem in ['lexicon','senses','patterns','pronunciations']:
                for row in rows(p):table[row['id']]=row
        tables.append(table)
    before,after=tables
    assert set(after)-set(before)=={'p000967'}
    assert [k for k in after if k in before and before[k]!=after[k]]==['s000488']
    assert before['s000488']['revision']==1 and after['s000488']['revision']==2
    assert before['s000488']['pattern_ids']==['p000966']
    assert after['s000488']['pattern_ids']==['p000966','p000967']
    return before['s000488'],after['s000488']
def select(prev,row):
    if prev is None or prev==row:return row
    old,new=verified_pair()
    assert (prev==old and row==new) or (prev==new and row==old),'Unapproved lexical conflict; no general latest-wins rule'
    return new
