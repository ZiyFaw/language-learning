"""Repairs from independent review, preserving annotated v1. Run once before reannotation."""
import json,copy
from pathlib import Path
root=Path(__file__).parent;p=root/'assets.jsonl';raw=p.read_bytes()
archive=root/'revisions/assets-v1.jsonl';archive.parent.mkdir(exist_ok=True)
if not archive.exists():archive.write_bytes(raw)
assets=[json.loads(l) for l in raw.decode().splitlines()];changed=[]
families={
'a-000001-introduction-001':'f-book-taking-home',
'a-000002-introduction-001':'f-book-taking-home',
'a-000004-speaking-002':'f-meeting-next-day-work',
'a-000004-writing-002':'f-meeting-next-day-work',
'a-000003-introduction-002':'f-present-learning-three-years',
'a-000003-speaking-004':'f-present-learning-three-years',
'a-000003-writing-004':'f-present-learning-three-years',
'a-000003-speaking-005':'f-present-shop-five-years',
'a-000003-writing-005':'f-present-shop-five-years',
'a-000003-speaking-006':'f-present-street-photos-decade',
'a-000003-writing-006':'f-present-street-photos-decade'}
expectations={
'a-000001-writing-001':('Write one to three short sentences stating your activity choice and a clear reason.','请写一到三个短句，说明你选择做什么，并给出清楚的理由。'),
'a-000001-writing-002':('Write one to three short sentences making a request and explaining why you need the help.','请写一到三个短句，提出请求，并说明为什么需要帮助。'),
'a-000001-writing-003':('Write one to three short sentences identifying your item and explaining why you need it.','请写一到三个短句，说清楚你的东西是什么，并说明为什么需要它。'),
'a-000002-writing-001':('Write one to three short sentences giving your friend advice and explaining why it fits the situation.','请写一到三个短句，给朋友一个建议，并说明这个建议为什么合适。'),
'a-000002-writing-002':('Write one to three short sentences giving your ownership guess and evidence for it.','请写一到三个短句，说明你觉得书是谁的，并给出依据。'),
'a-000002-writing-003':('Write one to three short sentences inviting your friend and explaining why the plan fits them.','请写一到三个短句，邀请朋友，并说明这个安排为什么适合他。'),
'a-000003-writing-001':('Write one to three short sentences choosing today’s activity and giving a reason.','请写一到三个短句，选今天要做的事，并说明原因。'),
'a-000003-writing-002':('Write one to three short sentences choosing a time today and explaining why.','请写一到三个短句，选今天的一个时间，并说明原因。'),
'a-000003-writing-003':('Write one to three short sentences naming the activity you will skip today, explaining why, and stating what you will do instead.','请写一到三个短句，说明今天不做什么、为什么不做，以及改做什么。'),
'a-000003-writing-004':('Write one to three short sentences comparing past and present ability and explaining why the change matters.','请写一到三个短句，比较过去和现在的能力，并说明这个变化为什么重要。'),
'a-000003-writing-005':('Write one to three short sentences comparing the shop’s early and present stages and explaining a benefit of the change.','请写一到三个短句，比较小店刚开始和现在的情况，并说明变化带来的一个好处。'),
'a-000003-writing-006':('Write one to three short sentences comparing the street’s past and present, stating which you prefer and why.','请写一到三个短句，比较街道的过去和现在，说明更喜欢哪个，并给出理由。'),
'a-000004-writing-001':('Write one to three short sentences identifying a preparation and explaining how it helps tomorrow’s plan.','请写一到三个短句，说清楚要做什么准备，并说明它对明天的计划有什么用。'),
'a-000004-writing-002':('Write one to three short sentences proposing a meeting tomorrow and explaining why you want to change the plan.','请写一到三个短句，建议明天见面，并说明为什么要改变计划。'),
'a-000004-writing-003':('Write one to three short sentences choosing tomorrow’s activity and explaining why it suits the situation.','请写一到三个短句，选择明天要做的事，并说明为什么适合这个情况。')}
grammar={
'a-000001-introduction-001':[('带回 directional/result complement',['text','payload.example.zh'])],
'a-000002-introduction-001':[('带回 directional/result complement',['text','payload.example.zh']),('可以 permission',['text','payload.example.zh'])],
'a-000003-introduction-002':[('能 ability',['text','payload.example.zh']),('用 + language/manner',['text','payload.example.zh'])],
'a-000001-speaking-001':[('准备好 result complement',['payload.opportunities[1].zh'])],
'a-000001-speaking-003':[('着 continuing state',['payload.opportunities[2].zh'])],
'a-000002-speaking-001':[('还是 alternative question',['payload.opportunities[0].zh'])],
'a-000002-speaking-003':[('要…了 imminent event',['payload.opening.zh'])],
'a-000003-speaking-004':[('duration + 了',['payload.opening.zh']),('把 disposal construction',['payload.goal.zh','instructions.zh'])],
'a-000004-writing-001':[('为 + purpose',['payload.task.zh','instructions.zh']),('所以 result clause',['text','payload.reference_response'])]}
for a in assets:
 before=copy.deepcopy(a)
 if a['id'] in expectations:
  en,zh=expectations[a['id']];a['payload']['expectations']={'en':en,'zh':zh}
 for construction,fields in grammar.get(a['id'],[]):
  a.setdefault('grammar_exceptions',[]).append({'construction':construction,'field_paths':fields,'status':'requires_review','reason':'Observed in independent review; canonical grammar binding or explicit instruction required before use.'})
 if a['id']=='a-000004-speaking-001':a['payload']['opening']['zh']='故事里现在是晚上，我们想明天去看朋友。要怎么安排？'
 if a['id']=='a-000004-speaking-002':a['payload']['opportunities'][0]['zh']='说说明天你什么时候有时间。'
 if a['id']=='a-000003-speaking-005':
  a['payload']['opportunities'][2]={'en':'Compared with when the shop first opened, what do you value most now, and why?','zh':'和刚开店的时候相比，现在你最重视什么？为什么？'}
  a['payload']['acceptable_patterns']=['五年前……，今天……']
  a.setdefault('grammar_exceptions',[]).append({'construction':'和…相比 comparison','field_paths':['payload.opportunities[2].zh'],'status':'requires_review','reason':'Scaffold the comparison prompt; target remains frozen present-period contrast.'})
 if a['id']=='a-000003-speaking-006':a['payload']['acceptable_patterns']=['过去……，今天……']
 if a['id']=='a-000003-writing-006':
  a['text']='过去，这条街没有花园。今天，这里有一个小花园，大家可以在这里休息，所以我更喜欢现在的这条街。'
  a['payload']['reference_response']=a['text']
  a['payload']['reference_explanation']='The past-to-present clause contrast gives 今天 its present-period sense; the garden’s use supports the preference without adding a target attributive construction.'
  a['annotation_revalidation_required']=True
 if a['id']=='a-000003-writing-001':
  a['payload']['task']={'en':'Imagine that it is raining today. Use 今天 to choose an activity for this day and explain your choice.','zh':'想象一下，今天下雨。请用“今天”选这一天要做的事，并说明原因。'}
  a['instructions']=copy.deepcopy(a['payload']['task'])
  a.setdefault('declared_support_glosses',[]).append({'surface':'想象','en':'imagine','reason':'Scaffold fictional setup instruction if unfamiliar'})

 if a['id'] in families:a['content_family_id']=families[a['id']]
 if a['id']=='a-000004-writing-002':
  a['payload']['common_failures']=[('A new time with no required reason receives content 0 under this rubric; a stated but thin or unclear reason may receive content 1.' if 'without a reason' in t else t) for t in a['payload']['common_failures']]
 if a!=before:
  if a['revision']!=1:raise ValueError('Repair requires changed records at revision 1')
  a['revision']=2;a['lineage']['supersedes']=a['id']+'@1';a['lineage']['prompt_version']='PROD-0001-independent-review-repair'
  a['status'].update(mechanical='pending',model_review='pending',human_review='pending',publication='draft');changed.append(a['id'])
p.write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in assets))
(root/'repair-v2.json').write_text(json.dumps({'changed_ids':changed,'changed_count':len(changed),'review_reference':'reports/productive-review.json','revision':2,'model_recheck':'pending','human_review':'pending','preserved_annotations':True,'text_changed_ids':['a-000003-writing-006'],'open_findings':['PR-001 coordinator segmentation','PR-002 coordinator payload annotation','PR-005 canonical grammar binding still pending','PR-009 contextual annotation review']},indent=2)+'\n')
print('Changed',len(changed),'productive records')
