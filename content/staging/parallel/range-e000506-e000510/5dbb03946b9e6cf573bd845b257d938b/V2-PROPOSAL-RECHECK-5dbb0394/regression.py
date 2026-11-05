"""Reproduce v2 mismatch in a disposable package; no release/tool mutations."""
from pathlib import Path
import hashlib,json,shutil,sys,tempfile
repo=Path('/workspace/mandarin-e000506-e000510');v=Path('/workspace/mandarin-release-v2-506');here=Path(__file__).resolve().parent;b=here.parent
sys.path.insert(0,str(v/'content/production/parallel'));import delivery
source=b/'package-v2-002';assert delivery.validate(source,v)==[]
raw=b/'V2-REVIEW-506-RECEPTIVE-R1-5dbb0394/recheck-1.json';r=json.loads(raw.read_text());r['phase_A_path']=r['answers_A_path'];r['phase_A_sha256']=r['answers_A_sha256'];r['format_assembly']={'original_report':raw.relative_to(repo).as_posix(),'original_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'changes':'Alias answers_A_path/sha256 to delivery phase_A_path/sha256; no decision, source or review input changed.','purpose':'Regression fixture only; never used to claim fresh blind review.'}
normalized=here/'recheck-format-fixture.json';data=(json.dumps(r,ensure_ascii=False,indent=2)+'\n').encode()
if normalized.exists():assert normalized.read_bytes()==data
else:normalized.write_bytes(data)
with tempfile.TemporaryDirectory(prefix='mandarin-v2-recheck-regression-') as td:
 clone=Path(td)/'package';shutil.copytree(source,clone);m=json.loads((clone/'delivery.json').read_text());fresh=(b/'V2-REVIEW-506-L2-R3-BLIND-5dbb0394/review.json').relative_to(repo).as_posix();m['reviews'].remove(fresh);rp=normalized.relative_to(repo).as_posix();m['reviews'].append(rp);m['files'].append({'path':rp,'sha256':hashlib.sha256(data).hexdigest(),'kind':'review'});dest=clone/'files'/rp;dest.parent.mkdir(parents=True);dest.write_bytes(data);(clone/'delivery.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');errors=delivery.validate(clone,v)
 assert any('phase B assignment does not bind original' in e for e in errors),errors
 assert any('blind packet contains non-learner fields' in e for e in errors),errors
 result={'release_commit':'ab5620589f0480211f6684fb8f068981c5f4a1d6','baseline_valid':True,'only_review_route_changed':'Fresh current blind report replaced by actual versioned-helper focused recheck with exact ancestry; alias-only format envelope.','errors':errors,'shared_files_modified':[],'workaround':'Retain focused review as evidence, obtain genuinely fresh blind current-revision review and use that acceptance in the delivery.'};print(json.dumps(result,ensure_ascii=False,indent=2))
