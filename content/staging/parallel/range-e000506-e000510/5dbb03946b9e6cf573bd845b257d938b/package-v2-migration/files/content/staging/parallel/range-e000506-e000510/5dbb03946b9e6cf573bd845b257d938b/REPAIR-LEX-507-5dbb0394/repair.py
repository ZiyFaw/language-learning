import copy
import hashlib
import json
from pathlib import Path

JOB=Path(__file__).resolve().parent
ROOT=JOB.parents[4]
A=json.loads((JOB/'assignment.json').read_text())
I=json.loads((JOB/'inputs.json').read_text())
OLD=ROOT/I['predecessor_directory']
sha=lambda b:hashlib.sha256(b).hexdigest()
for rel,h in A['input_hashes'].items():
    assert sha((ROOT/rel).read_bytes())==h,rel
review=json.loads((ROOT/I['review']).read_text())
assert [x['id'] for x in review['findings']]==['REVIEW-LEX-507-I%02d'%n for n in range(1,7)]
old_lines=(OLD/'patterns.jsonl').read_text().splitlines()
patterns=[json.loads(x) for x in old_lines]
old_by_id={x['id']:(x,line) for x,line in zip(patterns,old_lines)}
protected={n:sha((OLD/n).read_bytes()) for n in ['lexicon.jsonl','senses.jsonl','pronunciations.jsonl']}
envelope={k:A[k] for k in ['job_id','batch_id','role','worker_identity','dataset_version','source_manifest_version','schema_version','prompt_version','validator_version']}
envelope.update(configured_model=A['model'],configured_reasoning_effort=A['reasoning_effort'],actual_model=None,actual_model_status='Exact actual runtime model is not exposed. Assignment configuration gpt-6.1-sol/high is not independent runtime verification.',role_boundary='Original lexical author repairing own work only; independent acceptance, grammar approval, freeze and lesson authoring are not claimed.')

def binding(name,record=None,line=None):
    b=dict(path=str((OLD/name).relative_to(ROOT)),sha256=sha((OLD/name).read_bytes()))
    if record is not None:b.update(record_id=record['id'],revision=record['revision'],record_sha256_utf8_without_newline=sha(line.encode()))
    return b

def example(key,zh,en,context,segments,grammar):
    # Every non-target segment, including grammatical words, gets contextual English support.
    assert ''.join(x[0] for x in segments)==zh
    support=[]
    pos=0
    for text,gloss in segments:
        end=pos+len(text)
        if text=='根本': kind='target'
        elif text in '。，；！':kind='punctuation'
        else:kind='contextual_gloss_exception'
        support.append(dict(text=text,start_codepoint=pos,end_codepoint=end,role=kind,contextual_gloss_en=gloss,mastery_presumed=False))
        pos=end
    return dict(local_example_key=key,zh=zh,en=en,context_en=context,claim_type='original_editorial_example',retrieved_attestation=False,non_target_support=support,grammar_support_en=grammar,assessment_status='lexical_scaffold_example_only_not_a_learning_asset')

data={
'p000801':dict(
 construction='根本问题 in the taught compact modifier phrase; 根本的 + noun phrase; 最根本的 + noun phrase',
 grammar=[
  'A property modifier comes before the noun it describes. In the taught compact phrase 根本问题, 根本 directly modifies 问题: a fundamental issue. This established editorial collocation does not create a rule allowing deletion of 的 from every 根本的 + noun phrase.',
  'In 根本的改变, 根本的 comes before the noun 改变, meaning a fundamental change. 的 links the adjective to the noun. Retain 的 in this taught example; learners are not asked to freely interchange bare and 的 forms with arbitrary nouns.',
  '最 means most in this extension. Put 最 immediately before 根本 and retain 的 before the noun: 最 + 根本 + 的 + 问题, the most fundamental issue. The comparison is between issues in the stated context. This does not license arbitrary degree modifiers or an unrestricted 很根本 pattern.',
  'In 这是… , 这 identifies the matter being discussed and 是 links it to a noun phrase. In 我们需要… , 我们 is the subject, 需要 means need, and its following noun phrase is what is needed.'
 ],
 constraints=[
  'Teach the compact 根本问题 phrase, the explicit 的 modifier form illustrated by 根本的改变, and the 最根本的 extension separately. No general rule of free 的 deletion is proposed.',
  '最根本的 is a scoped most-fundamental extension. This pattern does not teach arbitrary degree modification, and does not impose an absolute prohibition on predicative uses outside its scope.'
 ],
 examples=[
  example('compact-modifier','这是根本问题。','This is a fundamental issue.','A discussion has turned from minor details to the central issue.',[('这','this matter'),('是','is; identifies this matter as the following noun phrase'),('根本','target: fundamental'),('问题','issue; problem'),('。','sentence end')],['根本 directly modifies 问题 in the retained compact phrase. 这是 introduces the noun phrase 根本问题.']),
  example('de-modifier','我们需要根本的改变。','We need fundamental change.','Small adjustments have failed; the group needs a change at the underlying level.',[('我们','we; the speaker and others'),('需要','need'),('根本','target: fundamental'),('的','links this adjective modifier to the following noun'),('改变','change; a noun here'),('。','sentence end')],['需要 takes the noun phrase 根本的改变 as its object. Keep 的 between 根本 and 改变 in this example.']),
  example('most-fundamental','这是最根本的问题。','This is the most fundamental issue.','Several issues have been compared, and the speaker singles out the one underlying the others.',[('这','this matter'),('是','is; introduces the identifying noun phrase'),('最','most; marks the highest degree in the contextual comparison'),('根本','target: fundamental'),('的','links 最根本 to 问题'),('问题','issue; problem'),('。','sentence end')],['最 precedes 根本, 的 follows 最根本, and the whole modifier precedes 问题.'])
 ]),
'p000802':dict(
 construction='noun phrase + 的 + 根本 as a noun; subject noun phrase + 是 + 根本 as the basis-identifying predicate noun',
 grammar=[
  'In 问题的根本, the noun 问题 comes before 的, and the head noun 根本 comes after 的. The phrase means the root or basis of the problem; 根本 is the thing being identified, not an adjective modifying 问题.',
  'In 问题的根本是缺水, the full noun phrase 问题的根本 is the subject. 是 links this basis to its identification 缺水, a lack of water. Here 缺水 names the underlying condition.',
  'In 信任是根本, 信任 is the subject and 根本 is a predicate noun: trust is the foundation. The English context supplies what this is the foundation of. 是 identifies a basis in this taught schema; this is not a general rule for putting 是 before an ordinary adjective or verb.',
  'The source lists CL:個|个[ge4] as classifier metadata. Neither example counts instances of 根本. No numeral–classifier construction or contextual classifier pronunciation is taught or inferred.'
 ],
 constraints=[
  'Use the abstract root/basis noun with a clear context identifying what has this basis. Do not transfer the English physical or botanical root meaning.',
  'Retain exact classifier metadata separately. No productive counting syntax, 一个根本 example, or unrestricted applicability of 个 is part of this pattern.'
 ],
 examples=[
  example('root-of-problem','问题的根本是缺水。','The root of the problem is a lack of water.','A village has repeatedly lost crops; the discussion identifies the underlying shortage.',[('问题','the problem being discussed'),('的','links the preceding specifying noun to the following head noun'),('根本','target: root; basis'),('是','is; links the root to its identification'),('缺水','lack of water; the underlying condition named here'),('。','sentence end')],['问题的根本 is the subject noun phrase; 缺水 identifies that root after 是.']),
  example('trust-as-foundation','信任是根本。','Trust is the foundation.','When asked what successful cooperation rests on, the speaker identifies trust.',[('信任','trust; the noun subject here'),('是','is; identifies the following basis'),('根本','target: foundation; underlying basis'),('。','sentence end')],['信任 is the subject. 是 links it to the predicate noun 根本; the English context supplies cooperation as the relevant activity.'])
 ]),
'p000803':dict(
 construction='subject + 根本 + 不知道; subject + 根本 + 没(有)去; location/possessor + 根本 + 没有 + noun phrase',
 grammar=[
  'Put 根本 after the subject or location expression and immediately before the negative predicate in these taught cases. It emphasizes the whole negative claim. The following 不 or 没(有), rather than 根本, supplies negation.',
  '不知道 means do not know. 不 negates the knowledge predicate 知道 in the supported example 我根本不知道: I have absolutely no idea. Its reading is a categorical lack of knowledge in context, not a claim that 不 is a general nonpast marker.',
  '没去 and 没有去 deny that the going event occurred in the relevant situation. In this event-negating use, 有 may follow 没 before 去; the two taught sentences have the same nonoccurrence interpretation. This is not a universal past rule: time comes from context, and learners must not substitute 不 freely for 没 when they mean nonoccurrence.',
  '这里没有水 denies existence: there is no water here. 我没有钱 denies possession: I have no money. These two examples retain 有 in 没有 before the noun 水 or 钱. This scoped choice does not assert that shorter 没水 or 没钱 forms are ungrammatical; those alternatives are outside this taught frame. No uncompleted 没有 fragment is used as a standalone example.',
  'The supported range is deliberately limited to knowledge denial with 不知道, event nonoccurrence with 没(有)去, and existence/possession with 没有 + noun. Other predicates need their own instruction; negators are not interchangeable by this schema.'
 ],
 constraints=[
  '根本 intensifies the denial and does not itself negate. Keep it before the taught negative predicate.',
  'Choose the negative structure by meaning and predicate in the supported examples, not a blanket past/nonpast distinction. Do not infer unrestricted substitution between 不 and 没(有).'
 ],
 examples=[
  example('not-know','我根本不知道。','I have absolutely no idea.','Someone asks the speaker what caused an unexplained change; the speaker denies having any knowledge.',[('我','I; the speaker'),('根本','target: categorical emphasis on the denial'),('不','negates 知道 in this knowledge statement'),('知道','know; know the answer or fact in context'),('。','sentence end')],['我 is the subject; 根本 comes before 不知道. The understood thing known is supplied by the question in context.']),
  example('event-mei','我根本没去。','I did not go at all.','The speaker is accused of attending a particular meeting and denies ever attending that event.',[('我','I; the speaker'),('根本','target: categorical emphasis on the denial'),('没','negates occurrence of the following going event'),('去','go; attend the event mentioned in context'),('。','sentence end')],['没 + 去 denies occurrence of going. 根本 precedes 没去. The event and its time are contextual.']),
  example('event-meiyou','我根本没有去。','I did not go at all.','The speaker denies attending the same previously mentioned meeting; this is the variant retaining 有.',[('我','I; the speaker'),('根本','target: categorical emphasis on the denial'),('没有','negates occurrence before the verb 去; 有 is retained in this variant'),('去','go; attend the event mentioned in context'),('。','sentence end')],['没有 + 去 has the taught nonoccurrence reading. Here 没有 precedes a verb; it is not the possessive construction.']),
  example('existence','这里根本没有水。','There is no water here at all.','A visitor looks for water at a dry campsite, and the speaker denies that any is available there.',[('这里','here; the location under discussion'),('根本','target: categorical emphasis on the denial'),('没有','there is no; denies existence of the following noun here'),('水','water'),('。','sentence end')],['The location 这里 comes first. 没有 + 水 denies existence of water there.']),
  example('possession','我根本没有钱。','I have no money at all.','Asked to pay for something, the speaker denies having any money.',[('我','I; the possessor'),('根本','target: categorical emphasis on the denial'),('没有','have no; denies possession of the following noun'),('钱','money'),('。','sentence end')],['The possessor 我 comes first. 没有 + 钱 denies possession; the example retains 有. Shorter alternatives are outside this taught frame.'])
 ]),
'p000804':dict(
 construction='subject + 根本 + 就 + 是 + noun phrase',
 grammar=[
  'This taught affirmative frame identifies the subject with a noun phrase after 是. In 他根本就是骗子, 他 is the subject and 骗子 is the noun identifying him as a fraud. An ordinary adjective or verb is not an allowed direct complement in this scoped pattern.',
  '根本 emphasizes categorical insistence on the identification; 就 reinforces that identification here. Place 根本 before 就 and 就 immediately before 是. The sentence is affirmative: neither 根本 nor 就 supplies a negative.',
  '就 is retained as part of this taught frame. This does not assert that every affirmative use of 根本 must contain 就, and does not teach other meanings or placements of 就.',
  'The example uses the bare role noun 骗子 as the identifying noun phrase, with no numeral or classifier. No classifier rule for 根本 applies to that following noun.'
 ],
 constraints=[
  'Restrict the current complement to an identifying noun phrase. Do not put an ordinary adjective or verb directly after 是 under a broad characterizing-predicate label.',
  'Use a context where the speaker insists on an identification. This is categorical emphasis, not easily, roughly, or a simple manner of acting.',
  '就 belongs to this taught frame without being declared universally obligatory in all affirmative 根本 uses.'
 ],
 examples=[
  example('affirmative-identification','他根本就是骗子。','He is simply a fraud.','After another person calls the man an honest adviser, the speaker insists that he is a fraud.',[('他','he; the man under discussion'),('根本','target: categorical insistence on the identification'),('就','reinforces the identification in this taught frame'),('是','is; identifies the subject with the following noun phrase'),('骗子','a fraud; a person who deceives others'),('。','sentence end')],['他 is the subject; 骗子 is the noun phrase after 是. 根本 + 就 + 是 emphasizes the asserted identification.'])
 ]),
'p000805':dict(
 construction='subject + 要 + 从根本上 + 解决问题 / 改变制度',
 grammar=[
  'Learn 从根本上 as the retained frame meaning at the underlying basis or at its root. It presents an action as addressing that basis. 从 introduces this perspective and 上 completes this particular abstract frame; do not translate 上 here as a literal upward movement.',
  'Place the whole frame before the verb phrase: 从根本上 + 解决问题, or 从根本上 + 改变制度. In the examples the subject 我们 comes first, 要 follows as a statement of what is needed, then the entire frame precedes the verb and its object.',
  '解决问题 has verb 解决 followed by object 问题; 改变制度 has verb 改变 followed by object 制度. Here 改变 is a verb, unlike its nominal use in the p000801 example.',
  'The scoped frame describes the level at which the action operates. 根本不 emphasizes a negative claim, and 根本就是 emphasizes an identification. Those two adverb frames do not carry the same underlying-basis structure as 从根本上.',
  'This pattern teaches only 从根本上 with the two illustrated actions. It does not license substituting arbitrary nouns into a productive 从…上 template.'
 ],
 constraints=[
  'Keep 从根本上 together as the scoped basis frame before the verb phrase. No arbitrary noun substitution in 从…上 is taught.',
  'Use an underlying-basis interpretation, distinct from the emphatic negative and affirmative frames. No new lexical sense or reading is created.',
  '要 is used here for what is needed or intended, not as instruction on all modal senses of 要.'
 ],
 examples=[
  example('solve-at-root','我们要从根本上解决问题。','We need to solve the problem at its root.','Temporary fixes have failed, so the group intends to address the underlying problem.',[('我们','we; the speaker and others'),('要','need to; expresses what the group intends or needs to do here'),('从','begins the taught underlying-basis frame'),('根本','target: underlying root; basis'),('上','completes the taught abstract frame, without literal upward motion'),('解决','solve; address successfully'),('问题','the problem under discussion'),('。','sentence end')],['我们 + 要 precedes the whole 从根本上 frame. 解决 is the verb and 问题 its object.']),
  example('change-at-basis','我们要从根本上改变制度。','We need to change the system fundamentally.','The existing arrangement repeatedly causes the same failures; the group proposes changing its underlying structure.',[('我们','we; the speaker and others'),('要','need to; expresses the proposed necessary action here'),('从','begins the taught underlying-basis frame'),('根本','target: underlying basis'),('上','completes the taught abstract frame'),('改变','change; a verb here'),('制度','the system or institutional arrangement under discussion'),('。','sentence end')],['从根本上 precedes 改变制度; 改变 is the verb and 制度 its object.'])
 ])
}

for p in patterns:
    pid=p['id'];old,line=old_by_id[pid];d=data[pid]
    p.update(revision=2,predecessor=binding('patterns.jsonl',old,line),repair_job_id=A['job_id'],repair_round=1,construction=d['construction'],constraints=d['constraints'],grammar_prerequisites=[],unresolved_grammar=[],grammar_support=dict(status='author_supplied_pending_independent_recheck',claim_type='editorial_instruction_not_retrieved_source',scope='Only the constructions and examples explicitly retained in this revision.',explanation_en=d['grammar'],mastery_presumed=False),examples=d['examples'],repair_finding_ids=['REVIEW-LEX-507-I%02d'%(int(pid[-1:]))],editorial_status='editorial_requires_review')
    p['scaffold_rules']=dict(mastery_presumed=False,support_policy='Every Chinese segment in each complete example is mapped to the target, punctuation, or an explicit contextual gloss exception. No entry mastery or foundation mastery is inferred.',grammar_policy='Teach the supplied scoped English explanation together with the example-specific support before practice. This author repair requires fresh independent review before any readiness determination.',additional_context_policy='New sentences or vocabulary require their own contextual support; these examples do not create an unrestricted authoring license.')
    p['evidence_scope']='Exact pinned dictionary glosses and citation reading remain the only retrieved semantic evidence. All English grammar, example sentences, contexts, translations and contextual glosses in this revision are original editorial material, not source quotations or corpus attestations.'
    if pid=='p000804':assert p['construction']=='subject + 根本 + 就 + 是 + noun phrase'
    if pid=='p000805':p['collocations']=['从根本上解决','从根本上改变']

def writejson(name,obj):(JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
(JOB/'patterns.jsonl').write_text(''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in patterns))
next_action='The original lexical author has supplied scoped grammar explanations, completed examples, translations and word support in revision-2 patterns. An independent reviewer must now recheck these exact hash-bound outputs. If defects remain, return precise findings to the original author for repair; the reviewer must not author the missing scaffolds. Do not author lessons while the inherited delivery identity blocker remains.'
for name in ['evidence.json','freeze-proposal.json']:
    doc=json.loads((OLD/name).read_text())
    doc.update(envelope)
    doc.update(revision=2,revision_note='The predecessor document had no explicit revision field; it is the initial author delivery. This is delivery revision 2.',predecessor=binding(name),repair_round=1,repair_finding_ids=['REVIEW-LEX-507-I06'],next_action=next_action)
    for issue in doc['unresolved_issues']:
        assert issue['id']=='LEX-507-I01'
        issue['next_action']=next_action
        issue['repair_status']='author_repair_submitted_pending_independent_recheck'
        issue['repair_evidence']='Repair patterns.jsonl revision 2 supplies scoped English grammar and fully supported original examples for p000801–p000805; source facts and sense decisions are unchanged.'
    doc['repair_summary']=dict(semantic_source_claims_added=False,source_facts_preserved=True,sense_decisions_preserved=True,review_findings_addressed=['REVIEW-LEX-507-I%02d'%n for n in range(1,7)],independent_acceptance=False,lesson_authoring_allowed=False)
    writejson(name,doc)

checks=dict(all_input_hashes_match=True,revision_2_for_all_five_patterns=True,predecessor_bindings_match=True,source_evidence_unchanged=True,protected_predecessor_files_unchanged=True,source_facts_and_sense_decisions_unchanged=True,all_example_segments_contextually_supported=True,all_output_json_parses=True,new_ids_allocated=False,no_external_sources_used=True,no_assets_authored=True)
for p in patterns:
    old,_=old_by_id[p['id']]
    assert p['revision']==2 and p['source_evidence']==old['source_evidence'] and p['sense_id']==old['sense_id']
    assert p['id'] in A['pattern_ids']
    for e in p['examples']:
        assert ''.join(s['text'] for s in e['non_target_support'])==e['zh']
        assert all(s['contextual_gloss_en'] and s['mastery_presumed'] is False for s in e['non_target_support'])
for name,h in protected.items():assert sha((OLD/name).read_bytes())==h
new_e=json.loads((JOB/'evidence.json').read_text());old_e=json.loads((OLD/'evidence.json').read_text())
assert new_e['retrieved']==old_e['retrieved'] and new_e['editorial']==old_e['editorial'] and new_e['gloss_dispositions']==old_e['gloss_dispositions']
new_f=json.loads((JOB/'freeze-proposal.json').read_text());old_f=json.loads((OLD/'freeze-proposal.json').read_text())
for field in ['entry_decisions','gloss_dispositions','pronunciation_policy']:assert new_f[field]==old_f[field]
unresolved=[
 dict(id='REPAIR-LEX-507-U01',severity='major',affected_ids=A['pattern_ids'],evidence='patterns.jsonl revision 2; six author repair responses in repair-report.json. These are author submissions, not independent acceptance.',next_action='Fresh independent reviewer rechecks the exact repaired records and documents under their output hashes, then determines whether the six findings are resolved.'),
 dict(id='REPAIR-LEX-507-U02',severity='blocking',affected_ids=['e000507'],evidence='Parent repair task explicitly states: The delivery identity blocker still prevents lesson authoring. This gate is inherited; its resolution is outside this lexical repair scope.',next_action='Integration owner resolves and records the inherited delivery identity blocker before permitting lesson authoring. Do not treat this lexical repair as resolving it.')
]
changed=[]
for name in ['patterns.jsonl','evidence.json','freeze-proposal.json']:
    changed.append(dict(path=str((JOB/name).relative_to(ROOT)),revision=2,predecessor=binding(name),current_sha256=sha((JOB/name).read_bytes()),prior_explicit_revision=1 if name=='patterns.jsonl' else None,prior_delivery_revision=1))
responses=[]
for n,p in enumerate(patterns,1):
    old,line=old_by_id[p['id']]
    serialized=json.dumps(p,ensure_ascii=False)
    responses.append(dict(finding_id='REVIEW-LEX-507-I%02d'%n,status='author_repair_submitted_pending_independent_recheck',affected_ids=[p['id']],changed_fields=['construction','constraints','scaffold_rules','unresolved_grammar','grammar_support','examples','revision','predecessor'],response_en='Supplied scoped English instruction and %d complete original example(s), each translated, contextualized and segmented with support for every non-target word. %s'%(len(p['examples']),'Restricted the complement to a noun phrase.' if p['id']=='p000804' else 'Retained the original semantic analysis without new source claims.'),prior_revision=1,current_revision=2,prior_record_sha256_utf8_without_newline=sha(line.encode()),current_record_sha256_utf8_without_newline=sha(serialized.encode())))
responses.append(dict(finding_id='REVIEW-LEX-507-I06',status='author_repair_submitted_pending_independent_recheck',affected_ids=A['pattern_ids'],changed_paths=['evidence.json','freeze-proposal.json'],response_en='Revised author-side next_action to document author-supplied scaffolds followed by fresh independent hash-bound recheck; any further missing scaffolds return to the author. Reviewer is not assigned authoring work.'))
writejson('repair-report.json',dict(**envelope,repair_round=1,status='repair_submitted_pending_independent_recheck',input_hashes=A['input_hashes'],assignment_sha256=sha((JOB/'assignment.json').read_bytes()),review_path=I['review'],review_sha256=sha((ROOT/I['review']).read_bytes()),changed_paths=changed,created_administrative_paths=[str((JOB/n).relative_to(ROOT)) for n in ['repair-report.json','handoff.json','repair.py']],edited_predecessor_paths=[],record_repairs=responses,protected_files=[dict(path=str((OLD/n).relative_to(ROOT)),sha256=h,unchanged=True,copied_or_edited=False) for n,h in protected.items()],verification=checks,unresolved_issues=unresolved,wider_repair_required=False,scope_contradictions=[],additional_ids_required=[],self_approval=False,frozen=False,lesson_authoring_allowed=False,next_action=next_action))
outputs={name:dict(sha256=sha((JOB/name).read_bytes()),bytes=(JOB/name).stat().st_size) for name in ['patterns.jsonl','evidence.json','freeze-proposal.json','repair-report.json','repair.py']}
writejson('handoff.json',dict(**envelope,repair_round=1,status='repair_submitted_pending_independent_recheck',assignment_sha256=sha((JOB/'assignment.json').read_bytes()),input_hashes=A['input_hashes'],outputs=outputs,entry_ids=A['entry_ids'],sense_ids=A['sense_ids'],pattern_ids=A['pattern_ids'],pronunciation_ids=A['pronunciation_ids'],changed_paths=changed,protected_files_unchanged=protected,verification=checks,unresolved_issues=unresolved,ready_for_independent_recheck=True,ready_for_freeze=False,lesson_authoring_allowed=False,self_review_or_freeze_claimed=False,audio_produced=False,next_action=next_action))
for name in ['evidence.json','freeze-proposal.json','repair-report.json','handoff.json']:json.loads((JOB/name).read_text())
assert len([json.loads(s) for s in (JOB/'patterns.jsonl').read_text().splitlines()])==5
print(json.dumps(dict(record_count=5,example_count=sum(len(p['examples']) for p in patterns),checks=checks,handoff_sha256=sha((JOB/'handoff.json').read_bytes())),indent=2))
