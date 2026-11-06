"""Second owned entry; imports helpers without rebuilding sealed e000619."""
from build import *
vocab('''
现在|xian4 zai4|now
之前|zhi1 qian2|before
某个|mou3 ge4|some unspecified
时间|shi2 jian1|time; period
游泳|you2 yong3|swim
叫|jiao4|be called
林安|Lin2 An1|Lin An (person's name)
社区|she4 qu1|community
志愿者|zhi4 yuan4 zhe3|volunteer
给|gei3|to; for the recipient
老人|lao3 ren2|older adults
送饭|song4 fan4|deliver meals
每份饭|mei3 fen4 fan4|each serving of food
米饭|mi3 fan4|cooked rice
青菜|qing1 cai4|green vegetables
也|ye3|also
水果|shui3 guo3|fruit
服务|fu2 wu4|service
细心|xi4 xin1|care; attentiveness
饭盒|fan4 he2|meal container
很|hen3|very
重要|zhong4 yao4|important
志愿者介绍|zhi4 yuan4 zhe3 jie4 shao4|a volunteer's introduction
什么时候|shen2 me5 shi2 hou5|when
过去|guo4 qu4|the past; an earlier period
此刻|ci3 ke4|this moment
将来|jiang1 lai2|the future
不说明|bu4 shuo1 ming2|does not state
是否|shi4 fou3|whether
继续|ji4 xu4|continue
这项活动|zhe4 xiang4 huo2 dong4|this activity
新同事|xin1 tong2 shi4|new colleague
团队|tuan2 dui4|team
讨论|tao3 lun4|discuss
接待|jie1 dai4|serve; receive (customers)
顾客|gu4 ke4|customers
任务|ren4 wu4|assignment
你有|ni3 you3|you have
咖啡店|ka1 fei1 dian4|café
工作|gong1 zuo4|work
经历|jing1 li4|experience
介绍|jie4 shao4|introduce
这段|zhe4 duan4|this period of
帮助|bang1 zhu4|help
了解|liao3 jie3|understand; learn about
背景|bei4 jing3|background
地点|di4 dian3|place; location
了|le5|misplaced aspect particle (error example)
骑车|qi2 che1|ride a bicycle
上学|shang4 xue2|go to school
增加|zeng1 jia1|add; increase
路灯|lu4 deng1|streetlights
这条路|zhe4 tiao2 lu4|this road
晚上|wan3 shang5|at night
暗|an4|dark
道路安全|dao4 lu4 an1 quan2|road safety
居民|ju1 min2|resident
主语|zhu3 yu3|subject of a sentence
之后|zhi1 hou4|after
动词|dong4 ci2|verb
提出|ti2 chu1|put forward
改善|gai3 shan4|improve; improvement
安全|an1 quan2|safety
的建议|de5 jian4 yi4|a proposal (modifier link plus noun)
明确|ming2 que4|clear; explicit
''')
def make620():
    ex=example('我/以前/游泳/。','I swam at an earlier time.','wo3 yi3 qian2 you2 yong3.')
    intro=item(ex['zh'],INTRO,dict(explanation_en='Formerly: at an unspecified time or period before now. Put the target after the subject and before its predicate. The word alone does not tell us whether the activity continues now.',meaning_zh=z('现在/之前/的/某个/时间/。'),example=ex,usage_notes=['The example supplies background about an earlier swimming hobby. It does not claim the hobby has stopped.','This lesson uses subject + target + predicate. It does not teach duration + target, before an event, or target + de + noun.','Do not add an aspect particle automatically just because the time is earlier.'],pronunciation_notes='yi3 qian2: third tone then second tone.'),['g-time-before-verb','g-svo'])
    text=z('我/叫/林安/，/是/社区/志愿者/。/我/以前/给/老人/送饭/。/每份饭/有/米饭/和/青菜/，/也/有/一个/水果/。/送饭/服务/需要/细心/，/饭盒/上/的/名字/很/重要/。')
    question=q(bi('林安/什么时候/给/老人/送饭/？','When does Lin An place his meal delivery to older adults?'),[bi('此刻/。','At this moment.'),bi('将来/。','In the future.'),bi('过去/。','At an earlier time.')],'C',bi('以前/表示/现在/之前/的/时间/，/不说明/现在/是否/继续/这项活动/。','The target places this activity before now. It does not state whether the activity continues now.'),'我以前给老人送饭')
    listen,read=receptive(text,bi('志愿者介绍/。','A volunteer introduces himself.'),question,'wo3 jiao4 Lin2 An1, shi4 she4 qu1 zhi4 yuan4 zhe3. wo3 yi3 qian2 gei3 lao3 ren2 song4 fan4. mei3 fen4 fan4 you3 mi3 fan4 he2 qing1 cai4, ye3 you3 yi1 ge4 shui3 guo3. song4 fan4 fu2 wu4 xu1 yao4 xi4 xin1, fan4 he2 shang4 de5 ming2 zi5 hen3 zhong4 yao4.','My name is Lin An, and I am a community volunteer. At an earlier time, I delivered meals to older adults. Each meal has rice and green vegetables, and also a piece of fruit. Meal delivery requires care, and the names on the meal containers are important.','Community volunteer',['g-time-before-verb','g-svo','g-shi','g-you','g-possessive-de'])
    sex=example('我/以前/在/咖啡店/工作/。','I worked at a café at an earlier time.','wo3 yi3 qian2 zai4 ka1 fei1 dian4 gong1 zuo4.')
    speaking=item(sex['zh'],SPEAK,dict(scenario=bi('你是/新同事/，/团队/讨论/接待/顾客/的/任务/。/你有/咖啡店/工作/经历/。','You are a new colleague. The team is discussing a customer-facing assignment, and you have earlier café work experience.'),goal=bi('用/以前/介绍/这段/工作/经历/，/帮助/团队/了解/你/的/背景/。','Use the target after the subject and before the predicate to introduce your earlier café work, helping the team understand your background. This is background for the assignment discussion, not proof of competence.'),opening=bi('请/介绍/你/的/工作/经历/。/你/以前/在/哪里/工作/？','Please introduce your work experience. Where did you work at an earlier time?'),example_response=sex,reference_visibility='post_submission_only',completion_protocol='rehearsal_only',common_mistakes=[{'mistake':z('我/以前/了/在/咖啡店/工作/。'),'correction':sex['zh'],'explanation_en':'An aspect particle cannot be inserted here immediately after the time expression and before the location phrase. The temporal word alone places the work before now; this selected sentence needs no aspect particle.'}]),['g-time-before-verb','g-svo','g-location-zai','g-possessive-de','g-question-word','g-aspect-le'])
    w=z('我/以前/骑车/上学/。/我/建议/增加/路灯/，/因为/这条路/晚上/很/暗/。')
    task=bi('道路安全/建议/：/你是/居民/。/用/以前/说明/你/骑车/上学/的/经历/，/提出/一个/改善/安全/的建议/，/并/给出/一个/明确/的/理由/。','Road-safety suggestion: you are a resident. Use the target to state your earlier experience of cycling to school, propose one safety improvement, and give one explicit reason supporting that improvement.')
    expect=bi('以前/在/主语/之后/、/动词/之前/。/写/骑车/上学/的/经历/、/安全/建议/和/理由/。/可用/词语/：/增加/路灯/，/晚上/很/暗/，/因为/。','Place the target after the subject and before the predicate. Include the earlier cycling-to-school experience, a safety suggestion, and a reason. Support: add streetlights; very dark at night; because.')
    wi=writing(w,task,expect,'subject + target + predicate (standalone earlier-period expression)','The earlier cycling-to-school experience grounds the resident’s suggestion. Adding streetlights is supported by the explicit reason that the road is very dark at night. Nothing says the resident has stopped cycling.',['Other concrete safety improvements and relevant explicit reasons are acceptable.','The earlier activity may still continue; do not require a statement that it stopped.'],['Missing reason: content 0.','A bare “because it is good” is a thin reason: content at most 1.','A duration or event phrase before the target falls outside this selected construction.'])
    wi['grammar_prerequisites']=['g-time-before-verb','g-svo','g-reason-yinwei']
    wi['payload']['content_guidance']={'0':'No explicit reason, or no relevant road-safety response. Missing reason always scores 0.','1':'A relevant response with a stated but thin reason, or with an omitted earlier cycling experience or improvement proposal.','2':'States the earlier cycling-to-school experience, proposes a safety improvement, and supplies an explicit concrete reason supporting it.'}
    return dict(introduction=intro,listening=listen,reading=read,speaking=speaking,writing=wi)
if __name__=='__main__':
    finish('e000620',make620())
