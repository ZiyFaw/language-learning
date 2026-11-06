import json,sys,copy
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter as s
sys.path.insert(0,str(ROOT/'content/tools'));import field_coverage
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
OWN=BASE/'authors/AUTH-634-634-v2'
# Author-selected chunks, readings and contextual meanings; no dictionary lookup.
TABLE={}
def add(surface,py,gl): TABLE[surface]=(py,gl)
DATA='''学习|xue2 xi2|study
词义|ci2 yi4|word meaning
和|he2|and
例句|li4 ju4|example sentence
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
这个问题|zhe4 ge4 wen4 ti2|this question
读|du2|read
短文|duan3 wen2|short passage
根据|gen1 ju4|according to
情境|qing2 jing4|situation
用|yong4|use
目标词|mu4 biao1 ci2|target word
的|de5|modifier or possessive marker
意思|yi4 si5|meaning
作答|zuo4 da2|respond
写出|xie3 chu1|write down
你的回答|ni3 de5 hui2 da2|your response
并|bing4|and
说明|shuo1 ming2|explain
理由|li3 you2|reason
这个结果|zhe4 ge4 jie2 guo3|this result
证明|zheng4 ming2|establishes the truth of the following claim
这杯水|zhe4 bei1 shui3|this glass of water
有盐|you3 yan2|contains salt
以|yi3|by means of
事实|shi4 shi2|facts
或|huo4|or
证据|zheng4 ju4|evidence
一个说法|yi2 ge4 shuo1 fa3|a claim
是真的|shi4 zhen1 de5|is true
今天|jin1 tian1|today
仓库|cang1 ku4|warehouse
小林|xiao3 lin2|Xiaolin (staff member)
一份|yi2 fen4|one (record)
盘点记录|pan2 dian3 ji4 lu4|stocktaking record
记录|ji4 lu4|record
有|you3|has
日期|ri4 qi1|date
箱号|xiang1 hao4|crate number
签名|qian1 ming2|signature
说|shuo1|says
这份记录|zhe4 fen4 ji4 lu4|this record
这个箱子|zhe4 ge4 xiang1 zi5|this crate
有六本书|you3 liu4 ben3 shu1|contains six books
同事|tong2 shi4|colleague
把记录|ba3 ji4 lu4|the record (object before handling verb)
放在|fang4 zai4|places on
桌上|zhuo1 shang4|the table
盘点便条|pan2 dian3 bian4 tiao2|stocktaking note
这句话|zhe4 ju4 hua4|this statement
是什么关系|shi4 shen2 me5 guan1 xi4|what relation holds
该说法|gai1 shuo1 fa3|that claim
只是|zhi3 shi4|merely
重复|chong2 fu4|repeats
对|dui4|toward (introducing what is questioned)
提出疑问|ti2 chu1 yi2 wen4|raises doubts
这本书|zhe4 ben3 shu1|this book
是你的|shi4 ni3 de5|belongs to you
购买记录|gou4 mai3 ji4 lu4|purchase record
你的名字|ni3 de5 ming2 zi5|your name
编号|bian1 hao4|identification number
朋友|peng2 you3|friend
问|wen4|asks
是谁的|shi4 shei2 de5|whose is it
以购买记录|yi3 gou4 mai3 ji4 lu4|with the purchase record
作主语|zuo4 zhu3 yu3|as the subject
是我的|shi4 wo3 de5|belongs to me
先说|xian1 shuo1|first say
购买记录证明|gou4 mai3 ji4 lu4 zheng4 ming2|the purchase record establishes (practice cue)
再说|zai4 shuo1|then say
书|shu1|book
归谁|gui1 shei2|belongs to whom
这份购买记录|zhe4 fen4 gou4 mai3 ji4 lu4|this purchase record
是|shi4|is (erroneously inserted here)
为|wei4|for
地方历史网页|di4 fang1 li4 shi3 wang3 ye4|local history web page
写|xie3|write
两句话|liang3 ju4 hua4|two sentences
照片|zhao4 pian4|photograph
是一九八〇年|shi4 yi1 jiu3 ba1 ling2 nian2|is the year 1980
照片中|zhao4 pian4 zhong1|in the photograph
河口|he2 kou3|river mouth
是这里|shi4 zhe4 li3|is this location
以前|yi3 qian2|in the past
这里|zhe4 li3|here
有一座桥|you3 yi2 zuo4 qiao2|there is a bridge
过去|guo4 qu4|the past
情况|qing2 kuang4|situation
再|zai4|then
因为|yin1 wei4|because
这张照片|zhe4 zhang1 zhao4 pian4|this photograph
为什么|wei4 shen2 me5|why
支持|zhi1 chi2|supports
这个说法|zhe4 ge4 shuo1 fa3|this claim
使用|shi3 yong4|use
先|xian1|first
提出|ti2 chu1|put forward
历史说法|li4 shi3 shuo1 fa3|historical claim
解释|jie3 shi4|explain
照片的日期|zhao4 pian4 de5 ri4 qi1|the photograph's date
地点|di4 dian3|location
如何|ru2 he2|how
''' 
for line in DATA.strip().splitlines():add(*line.split('|'))
def seg(marked):
 out=[]
 for x in marked.split('|'):
  if not x:continue
  if x in TABLE:
   py,gl=TABLE[x];out.append(dict(surface=x,pinyin=py,gloss=gl,entry_id='e000634' if x=='证明' else None))
  elif all(not c.isalnum() for c in x):out.append(dict(surface=x,pinyin=None,gloss=None,entry_id=None))
  else:raise ValueError('Unreviewed chunk '+repr(x))
 return out
M={}
def zh(marked):
 raw=marked.replace('|','');M[raw]=marked;return raw
def bi(marked,en):return {'zh':zh(marked),'en':en}
def item(text,ins,payload,grammar):return dict(text=text,instructions=ins,payload=payload,grammar_prerequisites=grammar)
intro=zh('这个结果|证明|这杯水|有盐|。')
I=item(intro,bi('学习|词义|和|例句|。','Study the meaning and example.'),dict(explanation_en='Here the verb means that evidence establishes a factual claim as true. In a controlled classroom test, a salt-specific test on a water sample gives a positive result; the teacher links that result to the presence of salt.',meaning_zh=zh('以|事实|或|证据|说明|一个说法|是真的|。'),example={'zh':intro,'en':'This result proves that this glass of water contains salt.','pinyin':'zhe4 ge4 jie2 guo3 zheng4 ming2 zhe4 bei1 shui3 you3 yan2.'},usage_notes=['Frame: evidence subject + target verb + complete short claim. The result is the evidence; this glass of water contains salt is the claim. Here 有 means contains. The verb presents a claim as established, rather than merely repeating it. This is a verb, not a certificate noun.','The demonstration is explanatory context only. A positive result from the specified salt-specific test warrants the salt claim.'],pronunciation_notes=['Use the intact word zheng4 ming2.']),['g-svo','g-you'])
p=zh('今天|，|仓库|的|小林|读|一份|盘点记录|。|记录|有|日期|、|箱号|和|签名|。|小林|说|：|“|这份记录|证明|这个箱子|有六本书|。|”|同事|把记录|放在|桌上|。')
q={'id':'q-e000634-1','prompt':bi('这份记录|和|“|这个箱子|有六本书|”|这句话|是什么关系|？','What relation does this record have to the statement “this crate contains six books”?'),'options':[{'id':'A','text':bi('记录|说明|该说法|是真的|。','The record establishes that the claim is true.')},{'id':'B','text':bi('记录|只是|重复|该说法|。','The record merely repeats the claim.')},{'id':'C','text':bi('记录|对|该说法|提出疑问|。','The record calls the claim into doubt.')}],'answer':'A','explanation':bi('证明|说明|该说法|是真的|。','The target verb presents the same crate-content claim as established by the record; it does not merely repeat or question it.'),'evidence_quote':'这份记录证明这个箱子有六本书。','target_dependent':True}
recept=dict(scenario=bi('盘点便条|。','A stocktaking note read aloud by a narrator.'),questions=[q],pinyin='jin1 tian1, cang1 ku4 de5 xiao3 lin2 du2 yi2 fen4 pan2 dian3 ji4 lu4. ji4 lu4 you3 ri4 qi1, xiang1 hao4 he2 qian1 ming2. xiao3 lin2 shuo1: zhe4 fen4 ji4 lu4 zheng4 ming2 zhe4 ge4 xiang1 zi5 you3 liu4 ben3 shu1. tong2 shi4 ba3 ji4 lu4 fang4 zai4 zhuo1 shang4.',translation_en='Today, Xiaolin at the warehouse reads a stocktaking record. The record has a date, crate number and signature. Xiaolin says: “This record proves that this crate contains six books.” A colleague places the record on the table.',translation_visibility='post_submission_only',explanation_visibility='post_submission_only',target_gloss_visibility='post_submission_only',support_notes=['Scaffold: 这个箱子有六本书 is the complete claim, “this crate contains six books”; six is not separately verified anywhere. Evidence subject + target verb + complete claim is the practiced construction.','The final handling clause is explicitly scaffolded as “A colleague places the record on the table”; it gives no inventory outcome. All non-target chunks have explicit contextual annotations.','Display ordinary contextual support during an attempt, but withhold target gloss, full passage translation and explanation until submission. If shown, the exercise is assisted meaning practice.'])
L=item(p,bi('听|录音|，|回答|这个问题|。','Listen to the recording and answer the question.'),dict(**copy.deepcopy(recept),speakers=[{'id':'narrator','role':'Narrator reading the note, including Xiaolin’s quoted statement'}],delivery_notes=['One narrator; clear neutral pace. Pause between sentences and briefly before the quoted claim. Do not add speaker labels to canonical text.'],turns=[{'speaker':'narrator','text':p}],pronunciation_notes=['Target citation reading: zheng4 ming2.']),['g-svo','g-you','g-possessive-de','g-time-before-verb'])
R=item(p,bi('读|短文|，|回答|这个问题|。','Read the passage and answer the question.'),copy.deepcopy(recept),L['grammar_prerequisites'])
sp=zh('这份购买记录|证明|这本书|是我的|。')
S=item(sp,bi('根据|情境|，|用|目标词|的|意思|作答|。','Respond to the situation using the target meaning.'),dict(scenario=bi('这本书|是你的|。|购买记录|有|你的名字|和|这本书|的|编号|。|朋友|问|：|“|这本书|是谁的|？|”','This book belongs to you. Its purchase record identifies you as buyer and identifies this exact book by number; the scenario stipulates that you still own it. Your friend asks whose book it is.'),goal=bi('以购买记录|作主语|，|用|“|证明|”|说明|“|这本书|是我的|”|。','Use the purchase record as subject and the target verb to establish the complete claim “this book belongs to me.”'),opening=bi('先说|购买记录|，|再说|证明|，|再说|书|归谁|。','Begin with the purchase record, then the target verb, then say who owns the book.'),example_response={'zh':sp,'en':'This purchase record proves that this book belongs to me.','pinyin':'zhe4 fen4 gou4 mai3 ji4 lu4 zheng4 ming2 zhe4 ben3 shu1 shi4 wo3 de5.'},reference_visibility='post_submission_only',common_mistakes=[{'mistake':zh('这份购买记录|是|证明|这本书|是我的|。'),'correction':sp,'explanation_en':'Remove the inserted copula between the evidence subject and the target predicate. The final 是 remains inside the ownership claim. This addresses the selected affirmative declarative frame, not every possible discourse use of 是.'}],completion_protocol='rehearsal_only',support_notes=['The entire claim 这本书是我的 means “this book belongs to me.” 我的 stands for my book/one belonging to me. The purchase record is stipulated to identify the buyer and book and current ownership is supplied; the verb does not create that evidence link.']),['g-svo','g-shi','g-you','g-possessive-de'])
w=zh('这张照片|证明|以前|这里|有一座桥|，|因为|照片|的|日期|是一九八〇年|，|照片中|的|河口|是这里|。')
W=item(w,bi('写出|你的回答|，|并|说明|理由|。','Write a response and give a reason.'),dict(task=bi('为|地方历史网页|写|两句话|。|照片|的|日期|是一九八〇年|，|照片中|的|河口|是这里|。|用|照片|、|证明|和|“|以前|这里|有一座桥|”|说明|过去|的|情况|，|再|用|因为|说明|这张照片|为什么|支持|这个说法|。','Write two short sentences for a local-history web page. A photograph shows a bridge; its date is 1980 and the river mouth visible in it identifies this site. Use the photograph as evidence subject + 证明 + the complete claim 以前这里有一座桥 (“there was a bridge here in the past”). Then use 因为 (“because”) to explain why this photograph supports that historical claim, using its date and identifiable site.'),target_construction='photograph as evidence subject + 证明 + complete scaffolded 有 claim; a separate 因为 reason justifies that evidential claim',expectations=bi('使用|证明|，|先|提出|历史说法|，|再|用|因为|解释|照片|的|日期|和|地点|如何|支持|这个说法|。','Use the target verb for the historical claim and explain with because how both the date and identifiable site make the photograph evidence for that claim. Two short clauses or sentences are acceptable.'),content_guidance={'0':'Missing the required reason, off task, or no historical bridge claim. A claim without any reason scores 0.','1':'Historical claim with a stated but thin reason, such as date alone or site alone, without connecting both time and place.','2':'Historical bridge-existence claim and a clear reason connecting the dated photograph to both the past period and the identified site.'},usage_guidance={'0':'Target absent or used as a certificate noun, or evidence/claim roles cannot be understood.','1':'Evidence + target verb + claim is recognizable but has a repairable word-order or claim-form error.','2':'Natural evidence subject + target verb + the supplied affirmative 有 clause; reason placement is clear.'},reference_response=w,reference_translation_en='This photograph proves that there was a bridge here in the past, because the photograph is dated 1980 and the river mouth in the photograph is this site.',reference_explanation='The photograph visibly shows a bridge (supplied in the scenario). The because clause justifies using this particular photograph to establish the historical claim: its date supplies past time and the recognizable river mouth supplies this location. It does not explain why the bridge was built. The opening historical clause and the two-part reason may be separated into two sentences.',acceptable_variation=['Two sentences, with the second beginning 因为, are acceptable; reversing the order of the date and site grounds is acceptable.','Keep the evidence-subject target frame and the supplied short affirmative existence claim.'],common_failures=['Omitting the reason gives content 0.','Date alone or site alone is a thin reason: content at most 1.','A reason about why bridges are useful does not connect this photograph to the historical claim.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only',support_notes=['The complete supplied claim 以前这里有一座桥 means “there was a bridge here in the past.” 以前 gives past time; no aspect marker is required. 一座 is the classifier phrase for one bridge.','因为 introduces the reason for treating the photograph as evidence for the claim. The photograph shows a bridge, bears a 1980 date, and depicts the recognizable river mouth at this site.']),['g-svo','g-you','g-shi','g-possessive-de','g-time-before-verb','g-reason-yinwei'])
# Add the bridge visibly shown to Chinese task, retaining parallel requirements.
W['payload']['task']['zh']=zh('为|地方历史网页|写|两句话|。|照片|有一座桥|。|照片|的|日期|是一九八〇年|，|照片中|的|河口|是这里|。|用|照片|、|证明|和|“|以前|这里|有一座桥|”|说明|过去|的|情况|，|再|用|因为|说明|这张照片|为什么|支持|这个说法|。')
semantic={'introduction':I,'listening':L,'reading':R,'speaking':S,'writing':W}
for kind,it in semantic.items():
 it['segments']=seg(M[it['text']]);it['field_segments']=[]
 for path,value in field_coverage.discover_fields(it):
  if value not in M:raise ValueError((kind,path,value))
  it['field_segments'].append({'path':path,'segments':seg(M[value])})
# Do not overwrite any previous source attempt.
s.save(OWN/'e000634-semantic.json',semantic)
print('Saved source; Han:',sum('\u3400'<=c<='\u9fff' for c in p))
