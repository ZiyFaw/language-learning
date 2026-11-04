"""Apply independent model review corrections; preserve v1 and never assert approval."""
from pathlib import Path
import json,copy
root=Path(__file__).parent;p=root/'reusable.json'
raw=p.read_bytes();d=json.loads(raw)
archive=root/'revisions'/'reusable-v1.json';archive.parent.mkdir(exist_ok=True)
if not archive.exists():archive.write_bytes(raw)
changed=[]
def revise(item,fn):
 before=copy.deepcopy(item);fn(item)
 if item!=before:
  if item['revision']!=1:raise ValueError('Run repair only against revision 1 for changed item')
  item['revision']=2;item['lineage']={'supersedes':item['id']+'@1','generator':'ChatGPT','prompt_version':'REVIEW-REUSE-001-repair'}
  item['status'].update(mechanical='pending',model_review='pending',human_review='pending',publication='draft');changed.append(item['id'])
extra={1:['如果 conditional'],2:['如果 conditional'],3:['如果 conditional','把 disposal construction'],4:['如果 conditional','着 continuing state'],5:['如果 conditional'],6:['如果 conditional'],7:['result complement 到'],8:['如果 conditional','把 disposal construction'],9:['如果 conditional'],10:['如果 conditional','让 causative'],11:['着 continuing state'],12:['如果 conditional']}
for n,item in enumerate(d['free_conversation_topics'],1):
 def fix(t,n=n):
  t['instructions']={'en':'You can imagine a situation. Say as much or as little as you like, and change the topic whenever you want.','zh':'你可以想象一个情境。想说多少就说多少，也可以随时换话题。'}
  t['support_review']['potential_glosses']+=['想象','情境']
  t['support_review']['grammar_exceptions']=[{'construction':g,'status':'unresolved_canonical_binding','scaffold_rule':'Teach or gloss before use; do not assume beginner familiarity.'} for g in extra[n]]
  t['serving_status']='blocked_until_rendered_turn_vocabulary_and_grammar_checks_pass'
  if n==1:t['followups'][2]['zh']='谁可以和你一起做这件事？他们可能喜欢什么？'
  if n==2:
   t['opening']={'en':'Let’s plan a meal for two fictional friends. What could they eat?','zh':'我们给两个朋友安排一顿饭。他们可以吃什么？'}
   t['support_review']['potential_glosses'].append('安排')
  if n==3:
   t['followups'][2]={'en':'Would you want a large table or more room to move around?','zh':'你想要大桌子，还是更多活动空间？'}
   t['support_review']['potential_glosses']+=['活动空间']
  if n==6:t['followups'][0]={'en':'What other time would you like to change it to?','zh':'你想换到什么时间？'}
  if n==8:
   t['opening']={'en':'Imagine someone who wants to practise Chinese but has only ten minutes. What could they do?','zh':'想象一下，有个人要练习中文，但只有十分钟。他可以做什么？'}
   t['support_review']['potential_glosses']+=['但','中文']
 revise(item,fix)
for item in d['feedback_templates']:
 if item['id']=='feedback-004':
  revise(item,lambda t:t.update(template={'en':'For this guided task, try using “{target}” to express {meaning} in a new example.','zh':'这次引导练习中，请在一个新的例子里用“{target}”表达{meaning}。'}))
 if item['id']=='feedback-007':
  revise(item,lambda t:t.update(rendering_rule='Writing feedback only after submission. Require attributable evidence of a clear task-relevant choice and verify that the task requires a reason. If the choice is absent or unclear, use a neutral clarification request instead. Preserve the first score.'))
for item in d['correction_guides']:
 if item['id']=='correction-guide-003':
  def fix(t):
   t['learner_message']={'en':'I am not sure what you mean yet. Could you clarify your idea?','zh':'我还不太确定你的意思。可以再说明一下你的想法吗？'}
   t['learner_messages_by_mode']={'speech':{'en':'I am not sure I caught your words. Could you say that once more?','zh':'我不确定刚才听清楚了。可以再说一遍吗？'},'writing':{'en':'I am not sure what this part means. Could you explain your idea in another way?','zh':'我不太确定这一部分的意思。可以换一种说法说明你的想法吗？'}}
   t['message_selection_rule']='Use the speech message only for uncertain audio/transcription. Use the writing message for unclear written meaning; never invent an audio problem. The generic message is modality-neutral.'
  revise(item,fix)
d['revision_notes']={'review_reference':'reports/reusable-review.json','repaired_findings':['RR-002','RR-003','RR-004','RR-005','RR-006','RR-007','RR-008'],'mitigated_but_open':['RR-001','RR-012'],'open_findings':['RR-009','RR-010','RR-011'],'status':'author_repairs_pending_independent_recheck','grammar_note':'Explicit per-topic unbound grammar exceptions and serving blocks added. This is not an exhaustive grammar/lexical annotation or canonical approval.','rubric_note':'Scores remain proposed development labels. Lexical binding, target-construction boundary and thin-reason boundary require research and human adjudication.'}
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
(root/'repair-v2.json').write_text(json.dumps({'changed_ids':changed,'changed_count':len(changed),'revision':2,'reviewed_by_author_only':True,'model_recheck':'pending','human_review':'pending'},indent=2)+'\n')
print('Changed',len(changed),'reusable records')
