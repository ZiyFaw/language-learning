import json,sys,copy
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(ROOT/'content/production/starter'));import starter
own=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/authors/AUTH-626-626-v2'
S=json.loads((own/'e000626-semantic.preflight.json').read_text())
M={}
for it in S.values():
 for ss in [it['segments']]+[x['segments'] for x in it['field_segments']]:
  for t in ss:M.setdefault(t['surface'],t)
for line in '''建筑现场|jian4 zhu4 xian4 chang3|construction site
在|zai4|at
发言中|fa1 yan2 zhong1|in the statement
什么|shen2 me5|what
有组织的|you3 zu3 zhi1 de5|organized
建造工作|jian4 zao4 gong1 zuo4|construction work
建成后的|jian4 cheng2 hou4 de5|after completion (as modifier)
实体建筑|shi2 ti3 jian4 zhu4|physical building
研究|yan2 jiu1|study; investigate
建造技术|jian4 zao4 ji4 shu4|construction technology
学科|xue2 ke1|academic subject
词|ci2|word
不指|bu4 zhi3|does not refer to
整个|zheng3 ge4|whole
'''.strip().splitlines():
 s,p,g=line.split('|');M[s]={'surface':s,'pinyin':p,'gloss':g,'entry_id':None}
def seg(t):
 out=[];i=0
 while i<len(t):
  if t[i].isspace():i+=1;continue
  if t[i] in '。，：；？！“”、（）':s=t[i];out.append({'surface':s,'entry_id':None,'gloss':None,'pinyin':None});i+=1;continue
  matches=[s for s in M if t.startswith(s,i)]
  if not matches:raise ValueError((t,i,t[i:]))
  s=max(matches,key=len);out.append(copy.deepcopy(M[s]));i+=len(s)
 return out
def bi(z,e):return {'zh':z,'en':e}
text='各位，今天在建筑现场介绍“同心”。这项工程很重要，下月开始。大家明天可以来看计划，也可以提出意见。时间是上午九点，请先登记。'
q={'id':'q1','prompt':bi('发言中，“工程”这个词指什么？','What does the word 工程 refer to in this statement?'),'options':[{'id':'A','text':bi('有组织的建造工作。','Organized construction work.')},{'id':'B','text':bi('建成后的实体建筑。','The physical building after completion.')},{'id':'C','text':bi('研究建造技术的学科。','The academic subject studying construction technology.')}],'answer':'A','evidence_quote':'这项工程很重要','explanation':bi('这里“工程”指整个建造工作，不指实体建筑或学科。','Here 工程 refers to the organized construction undertaking, rather than merely its finished physical result or an academic field. The statement does not establish whether a result is already complete.'),'target_dependent':True}
for kind in ('listening','reading'):
 it=S[kind];it['text']=text;p=it['payload'];p['questions']=[copy.deepcopy(q)]
 p['scenario']=bi('地方说明会上的发言。','An official speaks at a local public-information briefing.')
 p['pinyin']='Ge4 wei4, jin1 tian1 zai4 jian4 zhu4 xian4 chang3 jie4 shao4 “Tong2 xin1”. Zhe4 xiang4 gong1 cheng2 hen3 zhong4 yao4, xia4 yue4 kai1 shi3. Da4 jia1 ming2 tian1 ke3 yi3 lai2 kan4 ji4 hua4, ye3 ke3 yi3 ti2 chu1 yi4 jian4. Shi2 jian1 shi4 shang4 wu3 jiu3 dian3, qing3 xian1 deng1 ji4.'
 p['translation_en']='Everyone, today we are at the construction site to introduce “Together”. This project is important and begins next month. Everyone may come tomorrow to read the plan and may also offer comments. The time is nine in the morning; please register first.'
 p['support_notes']='Before answering, offer only non-target contextual scaffolds; withhold the target gloss and full translation. The site establishes a physical construction domain; it does not distinguish the organized undertaking from a physical result or academic field.'
 p['grammar_scaffolds']=['这 + 项 + 工程 identifies this undertaking; 很 + 重要 is a direct adjective predicate without 是.','在 marks location; 今天/下月/明天 precede the predicate; 可以 means permission/possibility; 来看 is come to read; 也 adds permission; 是 identifies the time; 请 marks a polite request.']
 it['grammar_prerequisites']=['g-svo','g-shi','g-time-before-verb','g-location-zai']
 if kind=='listening':p['turns'][0]['text']=text
 it['segments']=seg(text);it['field_segments']=[{'path':p,'segments':seg(t)} for p,t in starter.field_coverage.discover_fields(it)]
# Fix the speaking scenario's 和 before 同事 from the preflight conjunction to with.
for it in S.values():
 for ss in [it['segments']]+[x['segments'] for x in it['field_segments']]:
  for i,t in enumerate(ss):
   if t['surface']=='和' and i+1<len(ss) and ss[i+1]['surface'] in ('我','同事'):t['gloss']='with'
(own/'e000626-semantic.json').write_text(json.dumps(S,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
print('revised saved source; Han',sum('\u3400'<=c<='\u9fff' for c in text))
