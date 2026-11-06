from pathlib import Path
OWN=Path(__file__).resolve().parent
# Reuse the authored phrase table and candidate definitions, without rerunning its save loop.
exec((OWN/'build-001.py').read_text().split("for entry,semantic in [('e000649',SEM649)")[0])
# Contextual annotation correction: knowing a person is stative in the speaking setup.
table('你认识|ni3 ren4 shi5|you know (this person)')
SEM649['speaking']['payload']['scenario']['zh']=z('临时服务台|：|你认识|志愿者|刘月|。|刘月|会说两种语言|。|来访者|高宁|现在|需要语言帮助|。|三个人|都在场|。')
# An overt nominal subject makes the belief complement fully explicit for the chosen frame.
table('罐子里的饮料|guan4 zi5 li3 de5 yin3 liao4|the drink inside the container')
ip=z('昨天|，|我|以为|罐子里的饮料|是|茶|。|罐子里的饮料|一直|是|咖啡|。')
i=SEM650['introduction'];i['text']=ip;i['payload']['example']={'zh':ip,'pinyin':'zuo2 tian1, wo3 yi3 wei2 guan4 zi5 li3 de5 yin3 liao4 shi4 cha2. guan4 zi5 li3 de5 yin3 liao4 yi4 zhi2 shi4 ka1 fei1.','en':'Yesterday, I thought the drink inside the container was tea. The drink inside the container was coffee throughout.'}
i['payload']['usage_notes'][0]='Use belief holder + 以为 + explicit subject/predicate proposition. 我 is the belief holder; 罐子里的饮料是茶 states the content believed. 罐子里的饮料 (“the drink inside the container”) is the explicit subject, and 是茶 (“is tea”) its predicate. 昨天 supplies earlier time. The modifier phrase 罐子里的 means inside the container; it is locally scaffolded.'
for entry,semantic in [('e000649',SEM649),('e000650',SEM650)]:
 for kind,item in semantic.items():
  item['segments']=segments(item['text'],entry)
  item['field_segments']=[dict(path=path,segments=segments(value,entry)) for path,value in field_coverage.discover_fields(item)]
 s.save(OWN/(entry+'-semantic-002.json'),semantic)
