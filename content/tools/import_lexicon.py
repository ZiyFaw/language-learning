"""Pinned frequency/CEDICT draft import. Does not infer senses, POS, or HSK levels."""
import argparse,gzip,hashlib,json,re,sys
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
CEDICT_SHA='2ec9a065cee371c2ee6a75adda056deef979ee336a7ae45b3d25f2ef2e6d427f'
FREQ_SHA='e079d7aaff1cfb92874850cb3ffbc7b611af939d9d671c1cbda932d968467cdd'
VERSION='zh-Hans-en-3000-0.1.0'
def write(p,rs):p.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rs))
def main():
 p=argparse.ArgumentParser();p.add_argument('--cedict',required=True);p.add_argument('--dependency-path');a=p.parse_args()
 if a.dependency_path:sys.path.insert(0,a.dependency_path)
 import wordfreq,importlib.metadata
 assert importlib.metadata.version('wordfreq')=='3.1.1'
 f=Path(wordfreq.__file__).parent/'data/large_zh.msgpack.gz';assert hashlib.sha256(f.read_bytes()).hexdigest()==FREQ_SHA
 b=Path(a.cedict).read_bytes();assert hashlib.sha256(b).hexdigest()==CEDICT_SHA
 source=defaultdict(list)
 for n,line in enumerate(gzip.decompress(b).decode().splitlines(),1):
  m=re.fullmatch(r'(\S+) (\S+) \[([^]]+)\] /(.*)/',line)
  if m:
   trad,simp,pinyin,gloss=m.groups();source[simp].append({'traditional':trad,'simplified':simp,'pinyin_numbered':pinyin,'glosses':gloss.split('/'),'source_line':n,'source_row':line,'row_sha256':hashlib.sha256(line.encode()).hexdigest()})
 regpath=ROOT/'manifests/id-registry.json';reg=json.loads(regpath.read_text()) if regpath.exists() else {'我':'e000001','你':'e000002','今天':'e000003','明天':'e000004'}
 nextid=max(int(x[1:]) for x in reg.values())+1
 eligible=[];excluded=[];freq=wordfreq.get_frequency_dict('zh','large')
 for rank,(form,value) in enumerate(freq.items(),1):
  reason=None
  if not re.fullmatch('[\u3400-\u9fff]+',form):reason='not_Han_only'
  elif form not in source:reason='no_exact_CEDICT_simplified_headword'
  elif all(all(re.match(r'(surname |variant of |old variant of |archaic variant of |see )',g,re.I) for g in r['glosses']) for r in source[form]):reason='only_name_or_crossreference_glosses'
  if reason:excluded.append({'form':form,'source_rank':rank,'reason':reason});continue
  if form not in reg:reg[form]=f'e{nextid:06d}';nextid+=1
  eid=reg[form];k=len(eligible)+1
  eligible.append({'id':eid,'dataset_version':VERSION,'canonical_form':form,'language':'cmn','script':'Hans','alternate_forms':[],'alternate_form_candidates':[{'form':r['traditional'],'pinyin_numbered':r['pinyin_numbered'],'source_row_sha256':r['row_sha256'],'status':'requires_sense_and_pronunciation_mapping'} for r in source[form] if r['traditional']!=form],'frequency':{'source_id':'wordfreq-3.1.1','dataset_version':'wordfreq-3.1.1-large-zh','source_rank':rank,'teaching_order_rank':k,'measure':'estimated token proportion, centibel bins','value':value,'sense_frequency':None},'source_refs':['wordfreq-3.1.1','cedict-20261103'],'lexical_candidates':source[form],'part_of_speech':None,'sense_inventory_status':'unresolved','homograph_status':'requires editorial review; source records kept distinct','status':'draft','claim_type':'normalized_or_derived','editorial_confidence':'unreviewed','deferred_senses':{'status':'not_yet_adjudicated','reason':'Do not treat dictionary slash glosses as a frozen sense inventory'}})
  if len(eligible)==10000:break
 assert len(eligible)==10000
 regpath.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
 write(ROOT/'data/lexicon.jsonl',eligible[:3000]);write(ROOT/'data/expansion-10000.jsonl',[{'id':e['id'],'canonical_form':e['canonical_form'],'frequency':e['frequency']} for e in eligible]);write(ROOT/'data/exclusions.jsonl',excluded)
 write(ROOT/'data/hsk-mappings.jsonl',[{'id':e['id']+'-'+ed,'entry_id':e['id'],'framework_id':ed,'level':None,'status':'unresolved','reason':'Exact official inventory not imported/verified; never inferred from frequency','source_refs':[]} for e in eligible[:3000] for ed in ['hsk-2010-six-level','gf0025-2021-proficiency-standard','hsk-exam-current-edition-unresolved']])
 write(ROOT/'data/frequency.jsonl',[{'entry_id':e['id'],**e['frequency']} for e in eligible[:3000]])
 # Explicit requirements per entry; senses/patterns pending until curated, never empty=complete.
 write(ROOT/'manifests/entry-inventory.jsonl',[{'entry_id':e['id'],'form':e['canonical_form'],'rank':e['frequency']['teaching_order_rank'],'sense_ids':[],'pattern_ids':[],'sense_inventory_status':'unresolved','required_lower_bound':{'listening':12,'reading':12,'speaking':3,'writing':3,'introduction':1},'rule':'per receptive modality max(12,5*S), >=5 per taught sense; productive 3 and introduction 1 per sense'} for e in eligible[:3000]])
 print(json.dumps({'selected':3000,'expansion':10000,'excluded_through_last_rank':len(excluded),'last_source_rank':eligible[-1]['frequency']['source_rank']}))
if __name__=='__main__':main()
