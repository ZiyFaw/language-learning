import copy, json, sys
from pathlib import Path

ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41')
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter
HERE=Path(__file__).parent
PACKET=HERE.parent.parent/'packets/AUTH-639-639-v2.json'
packet=starter.read(PACKET)
item=packet['items'][0]
obj=starter.read(ROOT/item['objective_path'])
job=item['job']
def bi(zh,en): return {'zh':zh,'en':en}

# Each phrase below is deliberately authored for its use in these fields.
# Deterministic expansion only reuses these reviewed contextual choices.
rows='''
公开|gong1 kai1|make information available to the general public
水务中心|shui3 wu4 zhong1 xin1|municipal water service
检测报告|jian3 ce4 bao4 gao4|test reports
水质|shui3 zhi4|water quality
居民|ju1 min2|residents
担心|dan1 xin1|are concerned about
信息|xin4 xi1|information
公众|gong1 zhong4|the general public
查阅|cha2 yue4|consult; read for information
使|shi3|make; cause
可以|ke3 yi3|can
学习|xue2 xi2|study
词义|ci2 yi4|word meaning
和|he2|and
例句|li4 ju4|example sentence
档案员|dang4 an4 yuan2|archivist
读|du2|reads; read
中心|zhong1 xin1|the research center
的|de5|modifier marker
工作记录|gong1 zuo4 ji4 lu4|workflow note
记录|ji4 lu4|the note; record
先|xian1|first
说明|shuo1 ming2|states; explain
调查|diao4 cha2|survey
日期|ri4 qi1|date
再|zai4|then
材料|cai2 liao4|materials
编号|bian1 hao4|identification numbers
调查结果|diao4 cha2 jie2 guo3|survey findings
最后|zui4 hou4|finally
列出|lie4 chu1|lists
整理|zheng3 li3|organize
工作人员|gong1 zuo4 ren2 yuan2|staff members
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
这个|zhe4 ge5|this
问题|wen4 ti2|question
短文|duan3 wen2|passage
按|an4|according to
平时|ping2 shi2|as a regular practice
怎样|zen3 yang4|in what way
处理|chu3 li3|handles
供|gong1|for the use of
固定|gu4 ding4|fixed; predetermined
外部|wai4 bu4|external
伙伴|huo3 ban4|partners
内部|nei4 bu4|internal; within the organization
人员|ren2 yuan2|personnel
只|zhi3|only
这里|zhe4 li3|here
表示|biao3 shi4|means
让|rang4|let; make it possible for
指|zhi3|refers to
不是|bu2 shi4|is not
仅|jin3|only
你|ni3|you
是|shi4|are; is
餐厅|can1 ting1|restaurant
代表|dai4 biao3|representative
食材来源信息|shi2 cai2 lai2 yuan2 xin4 xi1|information about ingredient sources
顾客|gu4 ke4|diner; customer
用|yong4|use
向|xiang4|to; toward
介绍|jie4 shao4|describe; introduce
做法|zuo4 fa3|practice
说|shuo1|say
一句|yi2 ju4|one sentence
请|qing3|please
开始|kai1 shi3|begin
我们|wo3 men5|our; we
写|xie3|write
出|chu1|out (result of writing)
并|bing4|and
理由|li3 you2|reason
社区|she4 qu1|community
慈善小组|ci2 shan4 xiao3 zu3|charity group
组织者|zu3 zhi1 zhe3|organizer
小组|xiao3 zu3|the group
捐款支出记录|juan1 kuan3 zhi1 chu1 ji4 lu4|records of donation expenditure
捐款人|juan1 kuan3 ren2|donors
了解|liao3 jie3|understand
捐款用途|juan1 kuan3 yong4 tu2|how contributions are used
给|gei3|to; for
消息|xiao1 xi5|message
再写|zai4 xie3|then write
因为|yin1 wei4|because
这|zhe4|this
帮助|bang1 zhu4|helps
解释|jie3 shi4|explain
原因|yuan2 yin1|reason; cause
一个|yi2 ge4|one
主语|zhu3 yu3|subject
加|jia1|plus
宾语|bin1 yu3|object
一般|yi4 ban1|general; ordinary
组织|zu3 zhi1|organization
报告|bao4 gao4|report
等|deng3|and similar
成为|cheng2 wei2|become
可|ke3|can; available to
'''
lex={}
for row in rows.splitlines():
    if not row.strip(): continue
    surface,pinyin,gloss=row.split('|')
    lex[surface]=(pinyin,gloss)
def seg(text):
    result=[]; at=0
    keys=sorted(lex,key=len,reverse=True)
    while at<len(text):
        if text[at].isspace(): at+=1; continue
        if not text[at].isalnum():
            result.append({'surface':text[at],'entry_id':None,'pinyin':None,'gloss':None}); at+=1; continue
        match=next((w for w in keys if text.startswith(w,at)),None)
        if match is None: raise ValueError('Needs manual contextual annotation: '+text[at:])
        py,gl=lex[match]
        result.append({'surface':match,'entry_id':'e000639' if match=='公开' else None,'pinyin':py,'gloss':gl})
        at+=len(match)
    return result
def pronunciation(text):
    return ' '.join(s['pinyin'] or s['surface'] for s in seg(text))

passage='档案员读中心的工作记录。记录先说明调查的日期，再说明材料的编号。中心平时公开调查结果。最后，记录列出整理材料的工作人员。'
assert 50<=sum('\u3400'<=c<='\u9fff' for c in passage)<=70
q={'id':'q-639-1','prompt':bi('按记录，中心平时怎样处理调查结果？','According to the note, how does the center regularly handle the survey findings?'),
   'options':[
       {'id':'A','text':bi('中心平时供公众查阅调查结果。','The center regularly makes the findings available to the general public.')},
       {'id':'B','text':bi('中心平时只供固定外部伙伴查阅调查结果。','The center regularly makes the findings available only to fixed external partners.')},
       {'id':'C','text':bi('中心平时只供内部人员查阅调查结果。','The center regularly makes the findings available only to internal personnel.')}],
   'answer':'A','explanation':bi('这里，公开表示使调查结果成为公众可查阅的信息。','Here, 公开 means making the survey findings information that the general public can access.'),
   'evidence_quote':'中心平时公开调查结果。','target_dependent':True}
translation='An archivist reads the center’s workflow note. The note first states the survey date, then the identification numbers of the materials. The center regularly makes the survey findings available to the general public. Finally, the note lists the staff who organize the materials.'
exposure={
 'required_attempt':{'passage_translation_en':'post_submission_only','target_gloss':'post_submission_only','answer':'post_submission_only','explanation':'post_submission_only','evidence_quote':'post_submission_only','pinyin':'post_submission_only','target_bearing_annotations':'post_submission_only'},
 'support_policy':'Non-target contextual scaffolds may be shown; target glosses and target-bearing full-sentence glosses must be withheld until submission. The workflow note being readable supplies no evidence about access to the findings.',
 'optional_assisted_view':'Any early translation, target gloss or explanation is an explicitly assisted view and cannot count as the required attempt.',
 'implementation_status':'Written exposure metadata only; no renderer enforcement has been inspected.'}
shared={'scenario':bi('档案员读中心的工作记录。','An archivist reads an internal workflow note at a research center. The note describes regular handling practices.'),'questions':[q], 'pinyin':pronunciation(passage),'translation_en':translation,'exposure_metadata':exposure}
semantic={}
for kind in ['listening','reading']:
    payload=copy.deepcopy(shared)
    if kind=='listening':
        payload.update(speakers=[{'id':'archivist','role':'Archivist reading an internal workflow note aloud'}],turns=[{'speaker':'archivist','text':passage}],delivery_notes='One archivist reads the internal note in a neutral voice; brief pauses at sentence boundaries. The note, not the survey findings, is being read.',pronunciation_notes='Use standard citation gong1 kai1 for 公开; do not emphasize the answer clause.')
    semantic[kind]={'text':passage,'instructions':packet['receptive_directions'][kind],'payload':payload,'grammar_prerequisites':['g-svo','g-possessive-de']}
intro='水务中心平时公开水质检测报告。'
semantic['introduction']={'text':intro,'instructions':bi('学习词义和例句。','Study the meaning and example.'),'grammar_prerequisites':['g-svo'],'payload':{
 'explanation_en':'In this selected use, 公开 is the main verb: an explicit person or organization makes an information report available to the general public. The information follows the verb as its direct object. This is a regular practice, not a claim that everyone actually reads the report.',
 'meaning_zh':'组织公开报告等信息，使公众可以查阅。',
 'example':{'zh':intro,'pinyin':pronunciation(intro),'en':'As a regular practice, the municipal water service makes water-quality test reports available to the general public.'},
 'usage_notes':['The service is the subject and the water-quality test reports are the information object. This municipal example responds to residents’ concerns about water quality. It illustrates a regular practice.','Use explicit subject + 公开 + information object. This lesson does not teach adjectival public/open or public action before another verb.'],
 'pronunciation_notes':'公开: gong1 kai1. Both syllables have first tone; the frozen citation reading is used.'}}
spoken='我们餐厅平时公开食材来源信息。'
semantic['speaking']={'text':spoken,'instructions':bi('用公开介绍餐厅的做法。','Use 公开 to describe the restaurant’s practice.'),'grammar_prerequisites':['g-svo','g-possessive-de'],'payload':{
 'scenario':bi('你是餐厅代表。餐厅平时公开食材来源信息。','You represent a restaurant. As a regular practice, it makes ingredient-source information available to the general public. 食材来源信息 means information about ingredient sources.'),
 'goal':bi('用公开向顾客介绍餐厅的做法。','Use 公开 as the main verb to explain this regular practice to a diner, naming the restaurant as subject and ingredient-source information as object.'),
 'opening':bi('请开始：向顾客说一句餐厅平时怎样处理食材来源信息。','Begin by telling the diner in one sentence how the restaurant regularly handles ingredient-source information.'),
 'example_response':{'zh':spoken,'en':'As a regular practice, our restaurant makes ingredient-source information available to the general public.','pinyin':pronunciation(spoken)},
 'reference_visibility':'post_submission_only','completion_protocol':'rehearsal_only',
 'common_mistakes':[{'mistake':'我们公开餐厅食材来源信息。','correction':'我们餐厅平时公开食材来源信息。'}],
 'correction_explanation_en':'The first sentence can be grammatical with “we” as subject; for this task, practice the specified restaurant-subject frame by placing 我们餐厅 before 公开. This is task-form practice, not a universal grammatical prohibition.',
 'scaffold_en':'我们餐厅 = our restaurant; 平时 = as a regular practice; 食材来源信息 = information about ingredient sources. Follow subject + 公开 + information object. The example and correction are hidden until submission.',
 'correction_visibility':'post_submission_only'}}
written='我们小组平时公开捐款支出记录。因为这帮助捐款人了解捐款用途。'
semantic['writing']={'text':written,'instructions':bi('写出你的回答，并说明理由。','Write a response and give a reason.'),'grammar_prerequisites':['g-svo','g-reason-yinwei','g-possessive-de'],'payload':{
 'task':bi('你是社区慈善小组的组织者。小组平时公开捐款支出记录。给捐款人写消息：用“小组＋公开＋捐款支出记录”说明做法，再写一个理由，解释这怎样帮助捐款人了解捐款用途。','You organize a community charity group. The group regularly makes donation-expenditure records available to the general public. Write a message to donors: use the group + 公开 + expenditure-records frame to state the practice, then give a reason explaining how this helps donors understand how contributions are used.'),
 'target_construction':'Explicit group subject + 公开 + donation-expenditure records, as a regular affirmative information-disclosure practice.',
 'expectations':bi('用公开说明小组的做法，并说明理由：这帮助捐款人了解捐款用途。','State the group’s practice with 公开 and give a reason: access to the records helps donors understand how contributions are used.'),
 'content_guidance':{'0':'Missing the required reason, off task, or no meaningful account of the group’s practice. A missing reason is content 0 even if target usage is correct.','1':'The relevant practice is stated, but the reason is thin or vague (for example, merely “because it helps”).','2':'States the group’s public disclosure of donation-expenditure records and explains that access helps donors understand how contributions are used.'},
 'usage_guidance':{'0':'No recognizable use of the selected target construction, or target used with a different meaning.','1':'Recognizable attempted group + 公开 + information-object construction, with a target-related word-order or object problem.','2':'Correct selected affirmative group + 公开 + information-object construction meaning public availability. Score independently of reason presence, reason quality, reason placement and unrelated because-clause errors; a missing reason can still earn usage 2.'},
 'reference_response':written,
 'reference_translation_en':'As a regular practice, our group makes donation-expenditure records available to the general public. Because this helps donors understand how contributions are used.',
 'reference_pinyin':pronunciation(written),
 'reference_explanation':'The first sentence states a regular disclosure practice with the group as subject and expenditure records as object. The separate because-sentence gives the reason for that practice: it helps donors understand fund use. It does not justify a different recommendation or assert a universal duty to disclose.',
 'acceptable_variation':['The group name may replace “our group”; a separate clear reason about donors following fund use is acceptable. The target construction must retain the public-access meaning.'],
 'common_failures':['Only stating the practice without a reason: content 0; correct target usage can still score 2.','Giving a vague reason: content 1; score target usage independently.','Using 公开 for a physical opening or as an adjective does not demonstrate this selected main-verb pattern.'],
 'reference_visibility':'post_submission_only','feedback_visibility':'post_submission_only','reason_required':True,'missing_reason_content_score':0,'thin_reason_content_score':1,
 'scaffold_en':'社区慈善小组 = community charity group; 组织者 = organizer; 捐款支出记录 = records of donation expenditure; 捐款人 = donors; 捐款用途 = how contributions are used; 因为 = because; 这帮助 = this helps; 了解 = understand. Reason frame: 因为 + reason. A separate because-sentence is permitted here. References, their translations and pinyin, rubrics and feedback are post-submission only.',
 'reference_metadata_visibility':'post_submission_only'}}
for value in semantic.values():
    value['segments']=seg(value['text'])
    value['field_segments']=[{'path':path,'segments':seg(text)} for path,text in starter.field_coverage.discover_fields(value)]
starter.save(HERE/'e000639-semantic-r2.json',semantic)
# Validate the saved source bytes, rather than the in-memory builder objects.
saved=starter.read(HERE/'e000639-semantic-r2.json')
bundle=starter.assemble(obj,job,saved)
starter.save(HERE/'e000639-dry-assembly-r2.json',bundle)
starter.save(HERE/'validation-r2.json',{'semantic_path':str((HERE/'e000639-semantic-r2.json').relative_to(ROOT)),'semantic_sha256':starter.file_hash(HERE/'e000639-semantic-r2.json'),'errors':starter.validate_bundle(starter.read(HERE/'e000639-dry-assembly-r2.json')),'receptive_han_count':sum('\u3400'<=c<='\u9fff' for c in passage),'field_counts':{kind:len(v['field_segments']) for kind,v in saved.items()}})
print('Saved source and dry assembly validated.')
