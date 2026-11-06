"""Owned deterministic builder. Every annotation below is manually authored."""
import json, sys, hashlib
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41')
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter, field_coverage
HERE=Path(__file__).resolve().parent
PACKET=json.loads((HERE.parents[1]/'packets/AUTH-619-620-v2.json').read_text())
LEX={}
def vocab(s):
    for line in s.strip().splitlines():
        a,b,c=line.split('|'); LEX[a]=(b,c)
vocab('''
中央|zhong1 yang1|center; central area
以前|yi3 qian2|formerly; at an earlier time
池塘|chi2 tang2|pond
在|zai4|be located in or at
院子|yuan4 zi5|courtyard
一个地方|yi1 ge4 di4 fang5|a place
里面|li3 mian4|inside
的|de5|modifier linking particle
中部|zhong1 bu4|middle area
学习|xue2 xi2|study
词义|ci2 yi4|word meaning
和|he2|and
例句|li4 ju4|example sentence
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
这个|zhe4 ge5|this
问题|wen4 ti2|question
读|du2|read
短文|duan3 wen2|short passage
根据|gen1 ju4|based on
情境|qing2 jing4|situation
用|yong4|use
目标词|mu4 biao1 ci2|target word
意思|yi4 si5|meaning
作答|zuo4 da2|respond
写出|xie3 chu1|write down
你|ni3|you
并|bing4|and also
说明|shuo1 ming2|explain
理由|li3 you2|reason
您好|nin2 hao3|hello (polite)
这里|zhe4 li3|here
是|shi4|be; identify as
失物处|shi1 wu4 chu4|lost-property office
您|nin2|you (polite)
雨伞|yu3 san3|umbrella
大厅|da4 ting1|lobby
伞柄|san3 bing3|umbrella handle
上|shang4|on
有|you3|have; there is
名字|ming2 zi5|name
我们|wo3 men5|we
可以|ke3 yi3|can; may
核对|he2 dui4|check against a record
来|lai2|come
取伞|qu3 san3|collect the umbrella
时|shi2|when
请|qing3|please
告诉|gao4 su5|tell
工作人员|gong1 zuo4 ren2 yuan2|staff member
失物咨询|shi1 wu4 zi1 xun2|lost-property inquiry
哪里|na3 li3|where
靠近|kao4 jin4|be close to
墙边|qiang2 bian1|edge by the wall
门口|men2 kou3|entrance
中间区域|zhong1 jian1 qu1 yu4|middle area
表示|biao3 shi4|indicate
位置|wei4 zhi5|location
舞台|wu3 tai2|stage
拍照|pai1 zhao4|take a photograph
你是|ni3 shi4|you are
协调员|xie2 tiao2 yuan2|coordinator
小周|Xiao3 Zhou1|Xiao Zhou (person's name)
站|zhan4|stand
中部区域|zhong1 bu4 qu1 yu4|central area
摄影师|she4 ying3 shi1|photographer
需要|xu1 yao4|need
知道|zhi1 dao4|know
他|ta1|he; him
取景|qu3 jing3|compose a photographic frame
报告|bao4 gao4|report
为|wei4|for the purpose of
做准备|zuo4 zhun3 bei4|prepare
我|wo3|I; me
准备|zhun3 bei4|prepare; be about to
他的位置|ta1 de5 wei4 zhi5|his location
展览|zhan3 lan3|exhibition
服务台|fu2 wu4 tai2|information desk
方案|fang1 an4|proposal
你负责|ni3 fu4 ze2|you are responsible for
展厅|zhan3 ting1|exhibition hall
安排|an1 pai2|arrangement
建议|jian4 yi4|propose; recommend
写|xie3|write
一句|yi1 ju4|one sentence
再|zai4|then; in addition
给出|gei3 chu1|provide
一个|yi1 ge4|one
支持|zhi1 chi2|support
因为|yin1 wei4|because
观众|guan1 zhong4|visitors; audience
从|cong2|from
四周|si4 zhou1|all sides
都|dou1|all; in each case
容易|rong2 yi4|easily; easy to
找到|zhao3 dao4|find
它|ta1|it
可用|ke3 yong4|available to use
词语|ci2 yu3|words; expressions
表示理由|biao3 shi4 li3 you2|express a reason
不用|bu4 yong4|do not need to
移动|yi2 dong4|move
物品|wu4 pin3|object
''')
REG={}
def z(marked):
    chunks=marked.split('/')
    text=''.join(chunks)
    seg=[]
    for a in chunks:
        if a in '。，：；？！、': b=c=None
        else: b,c=LEX[a]
        seg.append(dict(surface=a,entry_id=None,gloss=c,pinyin=b))
    if text in REG: assert REG[text]==seg
    REG[text]=seg
    return text
def bi(marked,en): return {'zh':z(marked),'en':en}
def example(marked,en,pinyin): return {**bi(marked,en),'pinyin':pinyin}
def item(text,instructions,payload,grammar):
    return dict(text=text,instructions=instructions,payload=payload,grammar_prerequisites=grammar)
INTRO=bi('学习/词义/和/例句/。','Study the meaning and example.')
SPEAK=bi('根据/情境/，/用/目标词/的/意思/作答/。','Respond to the situation using the target meaning.')
WRITE=bi('写出/你/的/回答/，/并/说明/理由/。','Write a response and give a reason.')
def receptive(text,scenario,q,pinyin,en,role,grammar):
    base=dict(scenario=scenario,questions=[q],pinyin=pinyin,translation_en=en)
    read=item(text,bi('读/短文/，/回答/这个/问题/。','Read the passage and answer the question.'),dict(base),grammar)
    listen=item(text,bi('听/录音/，/回答/这个/问题/。','Listen to the recording and answer the question.'),dict(base,speakers=[{'id':'s1','role':role}],delivery_notes='One speaker; calm, clear delivery. Do not emphasize the answer.',turns=[{'speaker':'s1','text':text}],pronunciation_notes='Standard Mandarin; target reading follows the frozen objective.'),grammar)
    return listen,read
def q(prompt,options,key,explanation,evidence):
    return dict(id='q1',prompt=prompt,options=[{'id':k,'text':v} for k,v in zip('ABC',options)],answer=key,explanation=explanation,evidence_quote=evidence,target_dependent=True)
def writing(text,task,expect,construction,reference_en,variation,failures):
    return item(text,WRITE,dict(task=task,target_construction=construction,expectations=expect,
      content_guidance={'0':'No relevant proposal or no explicit reason. Missing reason always scores 0.','1':'A relevant proposal with a stated but thin or unclear reason.','2':'A relevant proposal and an explicit, concrete reason supporting it.'},
      usage_guidance={'0':'Target is absent, has the wrong meaning, or is in an unusable construction.','1':'Intended target meaning is recoverable, but the selected construction has a repairable error.','2':'Target meaning and selected construction are accurate and natural.'},
      reference_response=text,reference_explanation=reference_en,acceptable_variation=variation,common_failures=failures,reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'),['g-location-zai','g-svo','g-reason-yinwei'])
def make619():
    ex=example('池塘/在/院子/中央/。','The pond is in the center of the courtyard.','chi2 tang2 zai4 yuan4 zi5 zhong1 yang1.')
    intro=item(ex['zh'],INTRO,dict(explanation_en='The physical center or middle area inside a bounded place. Pattern: entity + zai (be located) + place + target. This describes location, not movement.',meaning_zh=z('一个地方/里面/的/中部/。'),example=ex,usage_notes=['Use an explicit containing place directly before the target, without adding de in this practice form. A central area need not be an exact mathematical point. This lesson does not teach institutional or political meanings.'],pronunciation_notes='zhong1 yang1: both syllables have first tone.'),['g-location-zai'])
    text=z('您好/，/这里/是/失物处/。/您/的/雨伞/在/大厅/中央/，/伞柄/上/有/名字/，/我们/可以/核对/。/来/取伞/时/，/请/告诉/工作人员/您/的/名字/，/工作人员/可以/和/您/核对/。')
    # In this phrase 和 means with; override this contextual occurrence below.
    seg=REG[text]
    for t in seg:
        if t['surface']=='和': t['gloss']='with'
    question=q(bi('雨伞/在/大厅/哪里/？','Where in the lobby is the umbrella?'),[
        bi('雨伞/在/大厅/门口/。','The umbrella is at the lobby entrance.'),
        bi('雨伞/在/大厅/中间区域/。','The umbrella is in the lobby’s middle area.'),
        bi('雨伞/靠近/大厅/墙边/。','The umbrella is near the lobby wall.')], 'B',bi('中央/表示/一个地方/里面/的/中部/。','The target identifies the central interior area, rather than the entrance or the edge by a wall.'),'您的雨伞在大厅中央')
    listen,read=receptive(text,bi('失物咨询/。','A lost-property inquiry.'),question,'nin2 hao3, zhe4 li3 shi4 shi1 wu4 chu4. nin2 de5 yu3 san3 zai4 da4 ting1 zhong1 yang1, san3 bing3 shang4 you3 ming2 zi5, wo3 men5 ke3 yi3 he2 dui4. lai2 qu3 san3 shi2, qing3 gao4 su5 gong1 zuo4 ren2 yuan2 nin2 de5 ming2 zi5, gong1 zuo4 ren2 yuan2 ke3 yi3 he2 nin2 he2 dui4.','Hello, this is the lost-property office. Your umbrella is in the center of the lobby. There is a name on the handle, which we can check. When you come to collect it, please tell the staff your name; the staff can check it with you.','Lost-property attendant',['g-location-zai','g-shi','g-you','g-possessive-de','g-svo'])
    sex=example('小周/在/舞台/中央/。','Xiao Zhou is in the center of the stage.','Xiao3 Zhou1 zai4 wu3 tai2 zhong1 yang1.')
    speaking=item(sex['zh'],SPEAK,dict(scenario=bi('舞台/拍照/：/你是/协调员/，/小周/站/在/舞台/中部区域/。/摄影师/需要/知道/他/的/位置/。','Stage photograph: you are the coordinator. Xiao Zhou stands in the stage’s central area. The photographer needs his location.'),goal=bi('用/中央/报告/小周/的/位置/，/为/摄影师/取景/做准备/。','Use the target in the selected locative pattern to report Xiao Zhou’s position so the photographer can compose the shot.'),opening=bi('我/准备/拍照/。/请/告诉/我/小周/在/哪里/。','I am preparing to take the photograph. Please tell me where Xiao Zhou is.'),example_response=sex,reference_visibility='post_submission_only',completion_protocol='rehearsal_only',common_mistakes=[{'mistake':z('小周/是/舞台/中央/。'),'correction':sex['zh'],'explanation_en':'Using shi identifies Xiao Zhou as the stage’s central area. Use zai to state his location.'}]),['g-location-zai','g-svo','g-shi','g-possessive-de','g-question-word'])
    w=z('我/建议/服务台/在/展厅/中央/，/因为/观众/从/四周/都/容易/找到/它/。')
    writing_item=writing(w,bi('展览/服务台/方案/：/你负责/展厅/安排/。/用/中央/写/一句/建议/，/说明/服务台/的/位置/，/再/给出/一个/支持/这个/安排/的/理由/。','Exhibition information-desk proposal: you are responsible for the hall layout. Use the target in a sentence proposing the desk’s location, then give one reason supporting this arrangement.'),bi('用/服务台/在/展厅/中央/说明/位置/，/用/因为/说明/理由/。/可用/词语/：/观众/，/从/四周/，/容易/找到/。','Use “the information desk + zai + exhibition hall + target” for the location and yinwei (because) for the reason. Support: visitors; from all sides; easy to find.'),'entity + zai + bounded place + target','The proposal locates the desk in the hall’s central area and gives a concrete access reason: visitors can find it easily from all sides. The location is proposed, not a claim about an existing lost item.',['Other concrete reasons supporting the proposed central desk are acceptable.','A short lead-in expressing a proposal is acceptable; preserve the selected locative construction.'],['No reason: content 0.','A bare “because it is good” is a thin reason: content at most 1.','Describing an entrance or wall position does not satisfy the requested central placement.'])
    return dict(introduction=intro,listening=listen,reading=read,speaking=speaking,writing=writing_item)
def finish(entry,sem):
    for k,it in sem.items():
        def segments(text):
            result=[dict(t) for t in REG[text]]
            target='中央' if entry=='e000619' else '以前'
            for t in result:
                if t['surface']==target: t['entry_id']=entry
            return result
        it['segments']=segments(it['text'])
        it['field_segments']=[{'path':p,'segments':segments(s)} for p,s in field_coverage.discover_fields(it)]
    source=HERE/f'{entry}-semantic.json'
    starter.save(source,sem)
    frozen=json.loads(source.read_bytes())
    record=next(i for i in PACKET['items'] if i['entry_id']==entry)
    bundle=starter.assemble(record['objective'],record['job'],frozen)
    errors=starter.validate_bundle(bundle)
    assert not errors,errors
    check={'entry_id':entry,'semantic_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'assembly_from_exact_saved_bytes':True,'validate_bundle_errors':errors,'asset_count':len(bundle['assets']),'han_count':next(a['difficulty']['han_characters'] for a in bundle['assets'] if a['type']=='listening'),'field_counts':{a['type']:len(a['field_annotations']) for a in bundle['assets']},'bundle_digest':starter.digest(bundle),'support_dictionary_autopicks':False}
    starter.save(HERE/f'{entry}-mechanical-check.json',check)
    source.chmod(0o444)
    print(json.dumps(check))
if __name__=='__main__':
    finish('e000619',make619())
