#!/usr/bin/env python3
"""Package inspected source facts and explicit editorial interpretations; no exercise generation."""
import argparse,gzip,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
VERSION='zh-Hans-en-3000-0.1.0'
SRC='cedict-20261103'
expected='2ec9a065cee371c2ee6a75adda056deef979ee336a7ae45b3d25f2ef2e6d427f'
parser=argparse.ArgumentParser()
parser.add_argument('--source',default=str(ROOT.parents[1]/'research/lexical/snapshots/cedict-20261103.txt.gz'),help='Pinned CC-CEDICT gzip snapshot; see source-rows.json and handoff.md')
args=parser.parse_args()
raw=Path(args.source).read_bytes()
assert hashlib.sha256(raw).hexdigest()==expected
lines=gzip.decompress(raw).decode('utf-8').splitlines()
forms=['我','你','今天','明天']
source={}
for w in forms:
 matches=[(i,l) for i,l in enumerate(lines,1) if l.startswith(w+' '+w+' ')]
 assert len(matches)==1
 i,l=matches[0]
 source[w]={'source_id':SRC,'artifact_sha256':expected,'line_number_1_based':i,'line_text':l,'line_sha256_utf8_without_newline':hashlib.sha256(l.encode()).hexdigest()}

def dump(name,rows):
 (ROOT/name).write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in rows),encoding='utf-8')
def claim(value,kind,field,w,notes=None):
 d={'value':value,'claim_type':kind,'evidence':{'source_id':SRC,'line_number_1_based':source[w]['line_number_1_based'],'field':field},'editorial_status':'source_supported' if kind in ('retrieved_fact','normalized_derived') else 'editorial_requires_review'}
 if notes:d['notes']=notes
 return d

sense_defs=[
 ('s000001','e000001','我','The speaker: I or me; possessive reference to the speaker in appropriate constructions.','说话的人自己。','pronoun','I; me; my',['p000001','p000002','p000003']),
 ('s000002','e000002','你','The person being addressed: informal singular you.','正在和你说话的人所称的对方。','pronoun','you (informal, as opposed to courteous 您[nin2])',['p000004','p000005']),
 ('s000003','e000003','今天','Today: the calendar day containing the current speech or reference time.','说话时所在的这一天。','temporal_noun','today',['p000006']),
 ('s000004','e000003','今天','The present time or current period, rather than necessarily one calendar day.','现在的时期，不一定只指一天。','temporal_noun','the present time; now',['p000007']),
 ('s000005','e000004','明天','Tomorrow: the calendar day after today, relative to the speech or reference time.','今天以后的下一天。','temporal_noun','tomorrow',['p000008']),
]
senses=[]
for sid,eid,w,en,zh,pos,gloss,pids in sense_defs:
 senses.append({'id':sid,'entry_id':eid,'dataset_version':VERSION,'revision':1,'definition_en':en,'learner_explanation_en':en,'meaning_zh':zh,'part_of_speech':pos,'curriculum_status':'taught_draft','source_refs':[SRC],'source_evidence':[source[w]],'explicit_source_gloss':gloss,'claims':[claim(gloss,'retrieved_fact','gloss',w),claim(en,'editorial_interpretation','gloss',w,'Expanded explanation is curriculum wording, not a quotation from the dictionary.'),claim(pos,'editorial_interpretation','gloss',w,'CC-CEDICT row does not explicitly tag this part of speech.')],'pattern_ids':pids,'editorial_confidence':{'label':'provisional','calibrated_probability':None,'reason':'Core gloss supported; construction and sense-boundary judgments require language-editor review.'},'status':'draft','human_review':'pending','unresolved_claims':['Part-of-speech classification and expanded definition require qualified editorial confirmation.']})
patterns_data=[
 ('p000001','s000001','我 as subject','我 + predicate','Use 我 for the current speaker, including when another speaker quotes their own words.','g-svo','Subject position is an editorial construction analysis; I gloss supports intended reference.'),
 ('p000002','s000001','我 as object','verb / preposition + 我','Reference remains the current speaker; English case changes do not create a separate Mandarin form.','g-svo','Object analysis is editorial; me gloss is explicit.'),
 ('p000003','s000001','Possessive speaker reference','我 + 的 + noun','我的 is a productive construction, not a new sense or a mandatory fused word. Some close-relationship expressions allow omitted 的; this batch does not teach blanket omission.','g-possessive-de','my gloss supports possession; presence/omission of 的 requires grammar evidence or editorial review.'),
 ('p000004','s000002','Direct addressee','你 + predicate / verb + 你','Use for the person addressed. Do not replace courteous 您 mechanically in contexts needing respectful address.','g-svo','Dictionary explicitly contrasts informal 你 and courteous 您; syntax and contextual register choice are editorial.'),
 ('p000005','s000002','Possessive addressee reference','你 + 的 + noun','你的 is a productive construction. Do not assume every occurrence of 你 inside a longer expression assesses this sense.','g-possessive-de','Possessive construction is editorial and not explicit in the 你 row.'),
 ('p000006','s000003','Calendar-day temporal frame','今天 + clause / subject + 今天 + predicate','Anchor today to the utterance/reference context. A fictional dialogue need not state the real world date.','g-time-before-verb','Time-adverbial word order is editorial; today gloss is explicit.'),
 ('p000007','s000004','Present-period contrast','今天 + clause, contrasting a past period','Context must make a broad present period clear. Do not label an ordinary same-day use as this sense merely because now is an English gloss.','g-time-before-verb','Broad-period distinction follows second source gloss; exact discourse construction is editorial.'),
 ('p000008','s000005','Next-day temporal frame','明天 + clause / subject + 明天 + predicate','Anchor tomorrow to the speaker/reference day; midnight changes and reported speech need an explicit context.','g-time-before-verb','Time-adverbial position and reference-time constraint are editorial; tomorrow gloss is explicit.')
]
patterns=[]
for pid,sid,label,construction,constraint,grammar,note in patterns_data:
 s=next(x for x in senses if x['id']==sid);w=next(w for ss,e,w,*_ in sense_defs if ss==sid)
 patterns.append({'id':pid,'sense_id':sid,'entry_id':s['entry_id'],'dataset_version':VERSION,'revision':1,'label_en':label,'construction':construction,'constraints':[constraint],'grammar_prerequisites':[grammar],'source_refs':[SRC],'source_evidence':[source[w]],'claim_type':'editorial_interpretation','evidence_scope':note,'editorial_status':'editorial_requires_review','collocations':[],'regional_notes':[],'status':'draft','human_review':'pending'})
lex=[];pron=[]
for i,w in enumerate(forms,1):
 eid=f'e{i:06d}';pinyin=re.search(r'\[(.*?)\]',source[w]['line_text'])[1];marked=['wǒ','nǐ','jīntiān','míngtiān'][i-1]
 ids=[s['id'] for s in senses if s['entry_id']==eid]
 lex.append({'id':eid,'dataset_version':VERSION,'revision':1,'language':'cmn','canonical_form':w,'script':'Hans','alternate_forms':[{'form':w,'script':'Hant','relation':'identical_written_form','source_refs':[SRC]}],'part_of_speech':'pronoun' if i<3 else 'temporal_noun','pronunciation_ids':[f'pr{i:06d}'],'sense_ids':ids,'source_refs':[SRC],'source_evidence':[source[w]],'frequency':None,'teaching_order_rank':None,'frequency_status':'coordinator_pending_pinned_ranking','hsk_mappings':[{'framework':'HSK','edition':'2010-six-level-syllabus','status':'unresolved','level':None,'source_refs':[],'reason':'No inspected official mapping yet; never derived from frequency.'},{'framework':'Chinese Proficiency Grading Standards for International Chinese Language Education','edition':'GF0025-2021','status':'unresolved','level':None,'source_refs':[],'reason':'Standard is not automatically an HSK exam syllabus; no mapping asserted.'}],'claims':[claim(w,'retrieved_fact','simplified_headword',w),claim(pinyin,'retrieved_fact','pinyin',w),claim('pronoun' if i<3 else 'temporal_noun','editorial_interpretation','gloss',w)],'deferred_senses':[{'status':'not_exhaustively_researched','reason':'This batch retains every listed common gloss as taught core or pattern; unlisted literary, generic, quoted and discourse extensions need separate evidence before adding senses. No claim that these are the only possible uses.'}],'segmentation_notes':['Written form identity does not imply character-level vocabulary; preserve lexical ID.','Productive pronoun + 的 and longer phrases need alternative segmentation candidates rather than forced merging.'] if i<3 else ['Two-character lexical item; do not count each character as separate target.','Keep calendar and broad-period 今天 senses distinct.'] if i==3 else ['Two-character lexical item; do not count each character as separate target.'],'register_notes':[{'value':'informal compared with courteous 您','claim_type':'retrieved_fact','source_refs':[SRC]}] if i==2 else [],'editorial_confidence':'provisional_source_backed_core','status':'draft','human_review':'pending','sense_inventory_status':'common_source_glosses_allocated_pending_editorial_review'})
 pron.append({'id':f'pr{i:06d}','entry_id':eid,'dataset_version':VERSION,'revision':1,'locale':'cmn-CN','system':'pinyin','citation_form_numbered':pinyin,'citation_form_diacritic':marked,'source_refs':[SRC],'source_evidence':[source[w]],'claims':[claim(pinyin,'retrieved_fact','pinyin',w),claim(marked,'normalized_derived','pinyin',w,'Tone-number to diacritic conversion; syllable spacing editorial display convention.')],'contextual_pronunciation':{'status':'editorial_requires_review','notes':['Citation third tone may differ in connected speech; do not instruct synthesis to realize full dipping third tone everywhere. Exact sandhi depends on following syllable and prosodic grouping.'] if i<3 else ['Citation tones provided. Connected-speech timing and prosodic phrasing require later audio review.'],'source_support':'The inspected row supplies citation pinyin only, not contextual phonetic realizations.'},'audio_status':'not_produced','human_review':'pending'})
for name,rows in [('lexicon.jsonl',lex),('senses.jsonl',senses),('patterns.jsonl',patterns),('pronunciations.jsonl',pron)]:dump(name,rows)
(ROOT/'source-rows.json').write_text(json.dumps(list(source.values()),ensure_ascii=False,indent=2)+'\n')
(ROOT/'freeze.json').write_text(json.dumps({'batch_id':'LEX-0001','dataset_version':VERSION,'source_id':SRC,'source_sha256':expected,'entry_ids':[x['id'] for x in lex],'sense_ids':[x['id'] for x in senses],'pattern_ids':[x['id'] for x in patterns],'status':'source_backed_draft_ready_for_authoring','publication':'blocked_pending_editorial_review','common_senses':5,'evidence_policy':'Only exact dictionary facts asserted as retrieved. Construction/expanded explanations are editorial and explicitly pending review.'},indent=2)+'\n')
