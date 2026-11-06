import json,copy
from pathlib import Path
own=Path(__file__).parent
p=own/'e000626-semantic.json';S=json.loads(p.read_text())
backup=own/'e000626-semantic.redesign-precheck.json';assert not backup.exists();backup.write_bytes(p.read_bytes())
for kind in ('listening','reading'):
 it=S[kind];it['text']=it['text'].replace('下月开始','请大家注意')
 segs=it['segments'];i=next(i for i,t in enumerate(segs) if t['surface']=='下月');assert segs[i+1]['surface']=='开始'
 segs[i:i+2]=[{'surface':'请','entry_id':None,'pinyin':'qing3','gloss':'please'},{'surface':'大家','entry_id':None,'pinyin':'da4 jia1','gloss':'everyone'},{'surface':'注意','entry_id':None,'pinyin':'zhu4 yi4','gloss':'pay attention'}]
 pp=it['payload'];pp['pinyin']=pp['pinyin'].replace('xia4 yue4 kai1 shi3','qing3 da4 jia1 zhu4 yi4')
 pp['translation_en']=pp['translation_en'].replace('This project is important and begins next month.','This project is important; please pay attention.')
 pp['grammar_scaffolds'][1]=pp['grammar_scaffolds'][1].replace('今天/下月/明天','今天/明天')
 if kind=='listening':pp['turns'][0]['text']=it['text']
p.write_text(json.dumps(S,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
print('source finalized before seal; removed temporal distractor-elimination shortcut')
