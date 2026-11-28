"""Derived supporting lexicon, separate from release target inventory."""
import json,gzip,re,argparse
from pathlib import Path
from collections import defaultdict
r=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--cedict',required=True);args=parser.parse_args()
base={x['id'] for x in map(json.loads,(r/'data/lexicon.jsonl').read_text().splitlines())}
source=defaultdict(list)
for n,line in enumerate(gzip.decompress(Path(args.cedict).read_bytes()).decode().splitlines(),1):
 m=re.fullmatch(r'(\S+) (\S+) \[([^]]+)\] /(.*)/',line)
 if m:source[m[2]].append({'traditional':m[1],'pinyin_numbered':m[3],'glosses':m[4].split('/'),'source_line':n,'source_row':line})
rs=[]
for x in map(json.loads,(r/'data/expansion-10000.jsonl').read_text().splitlines()):
 if x['id'] not in base:
  rs.append({**x,'source_refs':['wordfreq-3.1.1','cedict-20261103'],'lexical_candidates':source[x['canonical_form']],'alternate_forms':[],'role':'support_candidate_not_release_target','status':'draft','sense_inventory_status':'unresolved'})
(r/'data/support-lexicon.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rs))
print(len(rs))
