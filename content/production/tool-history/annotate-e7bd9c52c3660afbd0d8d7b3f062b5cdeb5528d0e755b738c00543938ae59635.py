"""Draft dictionary segmentation with exact UTF-16 spans; not linguistic approval."""
import argparse,gzip,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def u16(s):return len(s.encode('utf-16-le'))//2
def rows(p):return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []
def write(p,rs):p.write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in rs))
def chinese_fields(x,path=()):
 if isinstance(x,dict):
  for k,v in x.items():
   if isinstance(v,str) and (k in ('zh','meaning_zh') or k in ('mistake','correction') and len(path)>=3 and path[-3:-1]==('payload','common_mistakes') and type(path[-1]) is int and any('\u3400'<=c<='\u9fff' for c in v)):yield list(path+(k,)),v
   elif isinstance(v,(list,dict)):yield from chinese_fields(v,path+(k,))
 elif isinstance(x,list):
  for k,v in enumerate(x):yield from chinese_fields(v,path+(k,))
def prepare_overrides(asset, fields):
 """Validate every override and return code-point spans keyed by field path."""
 overrides=asset.get('annotation_overrides',[])
 if not isinstance(overrides,list):raise ValueError('annotation_overrides must be a list')
 texts={('text',):asset['text']}
 texts.update((tuple(path),value) for path,value in fields)
 result={}
 for override in overrides:
  if not isinstance(override,dict) or set(override)!={'field_path','surface','occurrence','pieces','reason','review_reference'}:raise ValueError('malformed annotation override')
  path=override['field_path'];surface=override['surface'];occurrence=override['occurrence'];pieces=override['pieces']
  if not isinstance(path,list) or not path or any(not (isinstance(x,str) and x or type(x) is int and x>=0) for x in path):raise ValueError('invalid field_path')
  key=tuple(path)
  if key not in texts:raise ValueError('unknown override field_path')
  if not isinstance(surface,str) or not surface or not isinstance(pieces,list) or not pieces or any(not isinstance(x,str) or not x or any(c.isspace() for c in x) for x in pieces) or ''.join(pieces)!=surface:raise ValueError('invalid override pieces or surface')
  if type(occurrence) is not int or occurrence<1:raise ValueError('invalid override occurrence')
  if any(not isinstance(override[x],str) or not override[x].strip() for x in ('reason','review_reference')):raise ValueError('override requires reason and review_reference')
  text=texts[key];at=-1
  for _ in range(occurrence):
   at=text.find(surface,at+1)
   if at<0:raise ValueError('stale override occurrence')
  end=at+len(surface);spans=result.setdefault(key,[])
  if any(at<other_end and other_start<end for other_start,other_end,_ in spans):raise ValueError('overlapping overrides')
  spans.append((at,end,pieces))
 return result
def main():
 p=argparse.ArgumentParser();p.add_argument('--cedict');p.add_argument('--batch');args=p.parse_args()
 glossfile=ROOT/'manifests/scaffold-glosses.json';glosses=json.loads(glossfile.read_text());persisted_glosses=dict(glosses)
 if args.cedict:
  b=Path(args.cedict).read_bytes();assert hashlib.sha256(b).hexdigest()=='2ec9a065cee371c2ee6a75adda056deef979ee336a7ae45b3d25f2ef2e6d427f'
  for n,line in enumerate(gzip.decompress(b).decode().splitlines(),1):
   m=re.fullmatch(r'(\S+) (\S+) \[([^]]+)\] /(.*)/',line)
   if m and re.fullmatch('[\u3400-\u9fff]+',m[2]) and m[2] not in glosses:
    glosses[m[2]]={'gloss':m[4].replace('/','; '),'reason':'Outside target/support ranking; dictionary gloss candidates require context review','source_evidence':[{'source_id':'cedict-20261103','line_number':n,'source_row':line}],'claim_type':'retrieved_gloss_candidates','review':'pending'}
 lex=rows(ROOT/'data/lexicon.jsonl')+rows(ROOT/'data/support-lexicon.jsonl');byform={r['canonical_form']:r for r in lex};usedgloss=persisted_glosses;foundation=json.loads((ROOT/'manifests/foundation.json').read_text());known=set(foundation['entry_ids'])
 for file in ([ROOT/args.batch/'assets.jsonl'] if args.batch else sorted((ROOT/'batches').glob('*/assets.jsonl'))):
  assets=rows(file)
  for a in assets:
   field_values=list(chinese_fields({'instructions':a['instructions'],'payload':a['payload']}))
   overrides=prepare_overrides(a,field_values)
   local=dict(glosses)
   for x in a['payload'].get('author_support_glosses',[]):
    if x['surface'] in json.dumps(a,ensure_ascii=False):local[x['surface']]={'gloss':x['gloss'],'reason':'Author contextual scaffold; not a quotation from a dictionary candidate','review':'pending','claim_type':'editorial_gloss','source_evidence':[]}
   names=a['payload'].get('named_entities',[])
   for x in names:local[x['surface']]={'gloss':x.get('gloss','fictional person name'),'reason':'Fictional participant label','claim_type':'original_scenario_metadata','review':'model_checked'}
   nameforms={x['surface'] for x in names}
   start={}
   for f in sorted(set(byform)|set(local),key=lambda w:(-len(w),w)):start.setdefault(f[0],[]).append(f)
   def analyze(t,prefix,path):
    tokens=[];i=0;support=set();exceptions=[];forced={}
    repairs={'有时间':['有','时间'],'不明白':['不','明白'],'要不要':['要','不','要'],'明天见面前':['明天','见面','前'],'做不完了':['做','不','完','了'],'小花园':['小','花园'],'四个人':['四','个','人']}
    for phrase,pieces in repairs.items():
     at=t.find(phrase)
     while at>=0:
      pos=at
      for piece in pieces:forced[pos]=piece;pos+=len(piece)
      at=t.find(phrase,at+len(phrase))
    # Explicit spans supersede any overlapping legacy repair, and every forced
    # boundary limits dictionary matches that begin earlier in the text.
    explicit=overrides.get(tuple(path),[])
    forced={pos:piece for pos,piece in forced.items() if not any(pos<end and begin<pos+len(piece) for begin,end,_ in explicit)}
    for begin,end,pieces in explicit:
     pos=begin
     for piece in pieces:forced[pos]=piece;pos+=len(piece)
    boundaries=sorted(forced)
    while i<len(t):
     c=t[i]
     if c.isspace():i+=1;continue
     # Context-specific repair: possession 有 + available time 时间, not 'sometimes' 有时 + 间.
     boundary=next((pos for pos in boundaries if pos>i),len(t))
     f=forced.get(i) or next((f for f in start.get(c,[]) if i+len(f)<=boundary and t.startswith(f,i)),c)
     e=byform.get(f) if f not in nameforms else None;eid=e['id'] if e else None
     token={'id':prefix+'-t'+str(len(tokens)+1),'surface':f,'start':u16(t[:i]),'end':u16(t[:i+len(f)]),'entry_id':eid,'gloss':None,'annotation_status':'automatic_requires_context_review'}
     if not e and c.isalnum():
      g=local.get(f,{'gloss':'UNRESOLVED','reason':'Editorial gloss/segmentation required','review':'pending'});token['gloss']=g['gloss'];exceptions.append({'surface':f,**g});usedgloss[f]=g
     elif e and eid!=a['entry_id']:support.add(eid)
     tokens.append(token);i+=len(f)
    return tokens,support,exceptions
   t=a['text'];tokens,support,exceptions=analyze(t,a['id'],['text']);a['tokens']=tokens;a['glossed_exceptions']=exceptions
   fields=[]
   for n,(path,value) in enumerate(field_values):
    ts,ss,es=analyze(value,a['id']+'-field'+str(n),path);support.update(ss)
    fields.append({'path':path,'text':value,'offset_convention':'UTF-16-half-open','tokens':ts,'supporting_entry_ids':sorted(ss),'glossed_exceptions':es})
   a['field_annotations']=fields;a['supporting_entry_ids']=sorted(support);a['required_known_vocabulary']=sorted(support)
   targetrank=next(x['frequency']['teaching_order_rank'] for x in lex if x['id']==a['entry_id']);byid={x['id']:x for x in lex};a['frequency_support_exceptions']=[{'entry_id':eid,'teaching_order_rank':byid[eid]['frequency']['teaching_order_rank'],'reason':'Scaffolded draft; must teach/gloss or verify learner knowledge before serving'} for eid in sorted(support) if byid[eid]['frequency']['teaching_order_rank']>targetrank]
   han=sum('\u3400'<=c<='\u9fff' for c in t);running=[tok for tok in tokens if any(c.isalnum() for c in tok['surface']) and tok['entry_id']!=a['entry_id']]
   familiar=sum(tok['entry_id'] in known for tok in running)
   a['difficulty']={'reference_profile_id':foundation['id'],'mode':'scaffolded','han_characters':han,'estimated_seconds':round(han/3,2) if a['type']=='listening' else None,'reference_non_target_familiar_ratio':round(familiar/len(running),4) if running else None,'assumptions':['180 Han/minute; pauses and actual audio unverified','Dictionary longest-match is provisional; ambiguous senses/names require editorial review','Familiarity ratio assumes foundation entries known for reference profile only, not actual learners','Chinese prompts/questions have independent field annotations; gloss candidates must be selected and taught before serving'],'annotation_status':'automatic_requires_context_review'}
   if a['type']=='listening':a['payload']['estimated_seconds']=round(han/3,2)
   for q in a['payload'].get('questions',[]):
    quote=q['evidence_quote'];at=t.find(quote)
    if at<0 or t.count(quote)!=1:raise ValueError((a['id'],q['id'],'missing/ambiguous evidence'))
    q['evidence_span']={'start':u16(t[:at]),'end':u16(t[:at+len(quote)])}
   a.pop('annotation_revalidation_required',None)
  write(file,assets)
 # Only observed dictionary evidence is committed, not the full source archive.
 glossfile.write_text(json.dumps(usedgloss,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
