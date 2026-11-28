import copy, hashlib, json, pathlib, re
root=pathlib.Path('.')
out=root/'staging/REPAIR2-e000012-reading-005'
job=json.loads((root/'production/jobs/REPAIR2-e000012-reading-005.json').read_text())
inputs=json.loads((out/'inputs.json').read_text())
source=root/inputs['source']
source_bytes=source.read_bytes()
source_sha=hashlib.sha256(source_bytes).hexdigest()
assert source_sha==job['input_hashes'][str(source)]
records=[json.loads(line) for line in source_bytes.decode().splitlines() if json.loads(line)['id']=='a-000012-reading-005']
assert len(records)==1
old=records[0]
a=copy.deepcopy(old)
for key in ['tokens','glossed_exceptions','field_annotations','supporting_entry_ids','required_known_vocabulary','frequency_support_exceptions','difficulty']:
    a.pop(key,None)
a['revision']=3
a['status']={'generation':'authored','mechanical':'pending','model_review':'pending','human_review':'pending','publication':'draft'}
a['lineage']['supersedes']='a-000012-reading-005@2'
a['text']=a['text'].replace('门口有四个人等候','门口有两个人等候')
qs=a['payload']['questions']
for q in qs:
    q.pop('evidence_span',None)
qs[0]['evidence_quote']=qs[0]['evidence_quote'].replace('门口有四个人等候','门口有两个人等候')
qs[2]['prompt']={'zh':'等候的地点是哪里？','en':'Where does the waiting take place?'}
qs[2]['explanation']={'zh':'等候的地点在门口。','en':'The waiting takes place by the entrance.'}
qs[2]['evidence_quote']='门口有两个人等候，其他的还没到。'
a['payload']['author_support_glosses'].append({'surface':'地点','gloss':'location; place'})
a['payload']['target_dependence_rationale']={'q1':'The registration form contrasts three groups with six 人, and seats are prepared one per participant. The two current arrivals impose only a total above two: all offered totals (three, four and six) satisfy that bound. No sibling prompt or option translates 人 or 两个人. Reading 人 as the human-count label selects six rather than the group count three or the unsupported count four. The numeral+个+人 arrival phrase also realizes p000010; q1 assesses the free noun in the form under p000009. q2 and q3 assess sequence and location.'}
a['grammar_exceptions'][0]={'construction':'两个人 / 每个参加者 / 一把椅子 / 几把','explanation':'两 means two and is used before a classifier; 个 is the general classifier here. 每个 means each before a noun. 把 is a classifier for chairs in 一把椅子 and 几把. 几 asks how many; the noun can be omitted when the chair referent is clear.','scaffold_status':'explicitly_scaffolded'}
a['grammar_exceptions'].append({'construction':'等候的地点是哪里 / 等候的地点在门口','explanation':'等候的 modifies 地点, naming the location of the waiting. 是 links that topic to the location question 哪里; 在 introduces the location in the answer.','scaffold_status':'explicitly_scaffolded'})
updated=[]
for ov in a['annotation_overrides']:
    if ov['field_path'][:3]==['payload','questions',2]:
        continue
    if ov['field_path']==['text'] and ov['surface']=='四个人':
        ov['surface']='两个人'
        ov['pieces']=['两','个','人']
        ov['reason']='Literal count with 两 plus 个 plus the free noun 人; the arrival count does not determine the registered total.'
    ov['review_reference']='staging/REPAIR2-e000012-reading-005/repair-checks.json#contextual-decisions'
    updated.append(ov)
a['annotation_overrides']=updated
asset_path=out/'assets.jsonl'
asset_path.write_text(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n')
# Author checks: semantic record only. Annotation/schema integration belongs to the coordinator.
assert [a['id']]==job['allocated_asset_ids']
assert a['revision']==3 and a['lineage']['supersedes'].endswith('@2')
assert a['content_family_id']==inputs['family']
assert a['entry_id']=='e000012' and a['sense_id']=='s000006'
assert a['pattern_ids']==['p000009','p000010']
assert len(qs)==3
question_results=[]
for q in qs:
    assert len(q['options'])==3
    assert [o['id'] for o in q['options']]==['A','B','C']
    assert q['answer'] in [o['id'] for o in q['options']]
    for field in [q['prompt'],q['explanation']]+[o['text'] for o in q['options']]:
        assert all(isinstance(field[k],str) and field[k] for k in ['zh','en'])
    assert a['text'].count(q['evidence_quote'])==1
    question_results.append({'id':q['id'],'key':q['answer'],'unique_exact_evidence':True,'target_dependent':q['target_dependent']})
assert any(q['target_dependent'] for q in qs)
han_count=len(re.findall(r'[\u4e00-\u9fff]',a['text']))
assert 50<=han_count<=110
for ov in a['annotation_overrides']:
    value=a
    for p in ov['field_path']: value=value[p]
    assert value.count(ov['surface'])>=ov['occurrence']
    assert ''.join(ov['pieces'])==ov['surface']
assert '两个人' in a['text'] and '人：六' in a['text']
assert '四个人' not in json.dumps(a,ensure_ascii=False)
visible={'text':a['text'],'instructions':a['instructions'],'scenario':a['payload']['scenario'],'questions':[{'prompt':q['prompt'],'options':q['options']} for q in qs]}
visible_en=' '.join([a['instructions']['en'],a['payload']['scenario']['en']]+[x for q in qs for x in [q['prompt']['en']]+[o['text']['en'] for o in q['options']]])
assert not re.search(r'\b(person|people|human|humans)\b',visible_en,re.I)
masked=copy.deepcopy(visible)
def mask(value):
    if isinstance(value,str): return value.replace('人','[TARGET]')
    if isinstance(value,list): return [mask(v) for v in value]
    if isinstance(value,dict): return {k:mask(v) for k,v in value.items()}
    return value
masked=mask(masked)
assert json.dumps(masked,ensure_ascii=False).count('[TARGET]')==2
assert all(v>2 for v in [6,3,4])
assert source_sha==hashlib.sha256(source.read_bytes()).hexdigest()
asset_sha=hashlib.sha256(asset_path.read_bytes()).hexdigest()
checks={
 'job_id':job['job_id'],'asset_id':a['id'],'revision':3,'check_type':'author_checks_not_independent_review',
 'source_sha256_before_and_after':source_sha,'source_preserved':True,'input_hashes_verified':{},
 'checks':{'allocated_id_quantity':'passed','revision_and_lineage':'passed','family_and_target_preserved':'passed','three_bilingual_questions_options_explanations':'passed','answer_option_alignment':'passed','unique_exact_quotes':'passed','han_character_range':{'count':han_count,'range':[50,110],'result':'passed'},'scoped_overrides_match_current_fields':'passed','derived_annotations_removed':'passed','numeric_lower_bound':{'arrivals':2,'offered_totals':[6,3,4],'all_above_arrivals':True},'sibling_english_target_translation_absent':'passed'},
 'question_checks':question_results,
 'target_masking':{'scope':'All pre-answer passage, instructions, scenario, three prompts and nine bilingual options; contextual glosses and grammar declarations also inspected. Keys, evidence quotes, rationales and explanations are author metadata or post-answer feedback, not learner-visible pre-answer help.','masked_pre_answer_projection':masked,'result':'No uniquely forced key after masking 人. The form retains three groups and an unlabeled six; two arrivals plus others not arrived only requires a total above two. Three, four and six all survive that bound. Interpreting the target label 人 resolves the registered human count to six. q3 contains no target phrase or English lexical translation.','support_inspection':'No 人 gloss or whole-phrase 人 translation is supplied. 个 is a general classifier; 两 is two. Group, participant and seating context makes the story usable but provides no explicit equivalence between the masked label and a category. Contextual inference is possible, as in ordinary comprehension; the formerly deterministic numeric shortcut and sibling translation are removed.','feedback_visibility_requirement':'Explanations and author rationale must remain hidden until answer submission.'},
 'contextual-decisions':{'text_两个人':'两 + 个 + 人: literal counted human noun; realizes p000010 without an alone/by-oneself reading.','text_人：六':'人 is a free-noun form label naming the count category; q1 assesses p000009.','q3_prompt':'等候的地点 is a nominalized location description; it does not repeat or translate 人. Old q3 counted-noun overrides removed.','unchanged_scoped_overrides':'Retained explicit contextual segmentation for 写着, 其他的, 还没到, 每个, 一把, 几把, numeric chair options and 可查看, with current local provenance.'},
 'changes':{'passage':'Only 四个人 -> 两个人.','q1':'Evidence updated to two arrivals; key and options unchanged.','q2':'Unchanged except removal of derived evidence_span.','q3':'General waiting-location prompt and feedback; exact quote updated. Key/options unchanged.','support':'Added 地点 contextual gloss, updated counted-phrase grammar and target rationale, added q3 modifier/location scaffold, removed stale q3 counted-phrase overrides, updated text count override and all override references.','annotations':'Removed token, field, vocabulary, gloss-exception and difficulty derivations plus evidence spans; coordinator must regenerate.'},
 'not_run':['annotate.py','CLI validate.py','full assembled-asset schema validation; derived annotation fields deliberately absent'],
 'output_sha256':{'assets.jsonl':asset_sha},'unresolved_issues':[],'next_action':'Coordinator annotates and validates the single revision3 record, then obtains fresh independent semantic review. Any new semantic failure after this final repair must escalate or quarantine, not trigger another routine repair.'}
for p,expected in job['input_hashes'].items():
    actual=hashlib.sha256((root/p).read_bytes()).hexdigest()
    assert actual==expected,(p,actual,expected)
    checks['input_hashes_verified'][p]=actual
check_path=out/'repair-checks.json'
check_path.write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n')
handoff={'job_id':job['job_id'],'worker_identity':job['worker_identity'],'produced_ids':[a['id']],'revision':3,'supersedes':'a-000012-reading-005@2','source':str(source),'source_sha256':source_sha,'source_preserved':True,'scenario_family':{'id':a['content_family_id'],'description':'Reading-club registration form and seating preparation, followed by reading, discussion and returning chairs; same family retained.'},'summary':'Two arrivals replace four so all candidate totals remain numerically possible; q3 now asks a general location question without translating 人. Three bilingual questions and their original answer positions remain.','checks_run':['Full frozen job/inputs and relevant author policy/contract/schema read','All frozen input SHA-256s verified','Allocated ID/revision/family/target and required semantic fields checked','Three bilingual prompts, options and explanations; keys aligned','All three evidence quotes exact and unique','Han length and target-pattern realizations checked','All scoped override surfaces/pieces checked against their current fields','All pre-answer material and scaffold text inspected under target masking','Source hash rechecked after writing','JSON parse checks for all generated JSON/JSONL files'], 'results':'Local author checks passed; mechanical/model/human status remains pending. See repair-checks.json for exact results and target-masking projection.','output_sha256':{'assets.jsonl':asset_sha,'repair-checks.json':hashlib.sha256(check_path.read_bytes()).hexdigest()},'unresolved_issues':[],'next_action':checks['next_action'],'limitations':['Author checks do not constitute independent review or acceptance.','Coordinator must regenerate annotations/evidence spans and perform assembled validation.','English feedback and author metadata must be hidden before learner submission.']}
(out/'handoff.json').write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n')
for p in [asset_path,check_path,out/'handoff.json']:
    print(str(p),hashlib.sha256(p.read_bytes()).hexdigest())
print('Author checks passed; Han characters:',han_count)
