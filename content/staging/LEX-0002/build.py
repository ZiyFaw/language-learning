"""Rebuild owned draft lexical outputs from the immutable assignment packet."""
import copy, gzip, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'staging/LEX-0002'
job=json.loads((ROOT/'production/jobs/LEX-0002.json').read_text())
packet=json.loads((OUT/'inputs.json').read_text())
V=job['dataset_version']; SOURCE='cedict-20261103'
sha=lambda b:hashlib.sha256(b).hexdigest()
for name,expected in job['input_hashes'].items():
    assert sha((ROOT/name).read_bytes())==expected,name
manifest=json.loads((ROOT/'manifests/sources.json').read_text())
src=next(s for s in manifest['sources'] if s['source_id']==SOURCE)
raw=(ROOT/src['artifact_location']).read_bytes();assert sha(raw)==src['sha256']
unpacked=gzip.decompress(raw);assert sha(unpacked)==src['decompressed_sha256']
lines=unpacked.decode('utf-8').splitlines()
entries={e['id']:e for e in packet['entries']}
EV={}
for e in packet['entries']:
    candidates=e['lexical_candidates'];assert len(candidates)==1
    row=candidates[0];actual=lines[row['source_line']-1]
    assert actual==row['source_row'] and sha(actual.encode())==row['row_sha256']
    matches=[(i+1,l) for i,l in enumerate(lines) if not l.startswith('#') and len(l.split(' '))>2 and l.split(' ')[1]==e['canonical_form']]
    assert matches==[(row['source_line'],actual)],(e['id'],matches)
    EV[e['id']]=[{'source_id':SOURCE,'artifact_sha256':src['sha256'],'line_number_1_based':row['source_line'],'line_text':actual,'line_sha256_utf8_without_newline':row['row_sha256']}]

def claim(eid,value,typ='editorial_interpretation',field='gloss',notes=None):
    r={'value':value,'claim_type':typ,'evidence':{'source_id':SOURCE,'line_number_1_based':EV[eid][0]['line_number_1_based'],'field':field},'editorial_status':'editorial_requires_review' if typ=='editorial_interpretation' else 'source_supported'}
    if notes:r['notes']=notes
    return r

def base(eid):return {'entry_id':eid,'dataset_version':V,'revision':1,'source_refs':[SOURCE],'source_evidence':copy.deepcopy(EV[eid]),'status':'draft','human_review':'pending'}

SPECS=[
 ('s000006','e000012','A human being or human beings: person or people.','人；一个或多个人。','noun','person; people',['p000009','p000010'],[
 'Person and people are English number alternatives within one proposed Mandarin sense; the row supplies no separate sense-frequency data.',
 'The classifier field is grammatical information, not another sense. Bare 人 does not by itself specify English singular or plural.',
 'Generic-human and context-specific reference are editorial usage distinctions within this core; do not infer a separate sense solely from an English translation.'
 ]),
 ('s000007','e000015','A third-person singular personal pronoun, usually referring to a male person in modern writing: he or him; possessive reference in suitable constructions.','第三人称单数人称代词，现代书面语通常指男性。','pronoun','(third-person singular) (since the early 20th century, usu. male) he; him; his',['p000011','p000012','p000013'],[
 'He, him and his are English case or possession alternatives, not three Mandarin senses.',
 'The source explicitly says usually male and provides historical timing. Do not turn this into an absolute male-only rule or assume 他/她/它 are interchangeable in writing.',
 'A pronoun requires a clear referent in authored contexts. Bare 他 is not a universal replacement for 他的.',
 'Spoken homophony with other written pronouns, nonhuman reference and generic/indefinite uses need supplemental evidence or explicit editorial review before assessment.'
 ]),
 ('s000008','e000015','Bound 他 meaning other, another or some other, as in the source examples 他日 and 他人.','作为语素表示别的、另外的，如“他日”“他人”中的“他”。','bound_morpheme','(bound form) other; another; some other (as in 他日[ta1 ri4] and 他人[ta1 ren2])',['p000014'],[
 'This is distinct from the personal pronoun sense. The source explicitly labels it bound form.',
 'Do not present 他 as an unrestricted standalone equivalent of English other or another.',
 'Recognition in the named source examples is a narrow proposed objective. No claim that this is equally frequent, conversationally productive, or equally beginner-accessible as the personal pronoun.',
 'Do not count production or comprehension of the personal pronoun as evidence of this bound-form objective.'
 ]),
 ('s000009','e000027','The speaker together with one or more other people: we or us; the same group may be referred to as ourselves when context calls for it.','说话的人和一个或多个其他人组成的一组人。','pronoun','we; us; ourselves',['p000015','p000016','p000017'],[
 'We, us and ourselves share first-person plural group reference here; the source does not establish three independent Mandarin senses.',
 'Whether the addressee is included is contextual. The inspected row does not establish an inclusive/exclusive rule or a contrast with 咱们; this requires editorial or supplemental evidence.',
 'Ourselves is a retrieved English gloss, not proof that bare 我们 expresses every English reflexive or emphatic construction. Dedicated 我们自己/reflexive patterns are deferred.',
 'Possessive 我们的 is a proposed grammatical pattern, not a quoted dictionary gloss for this row.'
 ])
]
senses=[]
for sid,eid,definition,zh,pos,gloss,pids,notes in SPECS:
    r={'id':sid,**base(eid),'definition_en':definition,'learner_explanation_en':definition,'meaning_zh':zh,'part_of_speech':pos,'curriculum_status':'taught_draft','explicit_source_gloss':gloss,
       'claims':[claim(eid,gloss,'retrieved_fact'),claim(eid,definition,notes='Curriculum paraphrase and sense boundaries are editorial, not dictionary quotations.'),claim(eid,pos,notes='CC-CEDICT provides no exhaustive POS field; the bound-form label is explicit for s000008.')],
       'pattern_ids':pids,'editorial_confidence':{'label':'provisional','calibrated_probability':None,'reason':'Exact gloss supported; sense grouping, explanations and use constraints require language-editor review.'},
       'usage_notes':notes,'unresolved_claims':['Expanded learner wording, POS classification and proposed sense boundaries require independent editorial review.'],
       'authoring_guidance':{'status':'proposed_for_draft_authoring','required_support':'Explicitly scaffold non-target vocabulary and grammar. No implicit mastery from frequency or foundation membership.','assessment_boundary':'Assess the listed sense and intended pattern; match presence alone is insufficient.'}}
    if sid=='s000008':r['authoring_guidance']['required_support']='Restrict initial drafts to recognition of the bound meaning in the named source examples, with separately glossed compounds and characters. Free production requires later evidence and review.'
    senses.append(r)

PS=[
 ('p000009','s000006','e000012','人 as a person/people noun','人 in a noun phrase or predicate argument', ['Interpret person or people from the context; 人 has no English singular/plural inflection.','Do not assess unrelated lexicalized compounds as this free noun merely because they contain 人.'],['g-svo'],'The person/people gloss supports human reference; syntactic role and number interpretation are editorial.'),
 ('p000010','s000006','e000012','Counting people with a classifier','numeral + 个/位/名 + 人',['The source lists 个, 位 and 名 as classifiers; their register and distribution are not explained by that list.','Do not teach the listed classifiers as freely interchangeable. Default/register choices require editorial review.','Separate a literal counted-person phrase from lexicalized or contextual 一个人 meaning alone/by oneself; do not force a single segmentation.'],[],'The classifier list is explicit source evidence. Numeral syntax, choice of classifier and segmentation constraints are editorial.'),
 ('p000011','s000007','e000015','他 as subject','他 + predicate',['Make the third-person referent recoverable.','Reference shifts in quotations need explicit speaker context; do not assume a fixed referent across turns.'],['g-svo'],'The he gloss supports the referent; subject position and reference-management constraints are editorial.'),
 ('p000012','s000007','e000015','他 as object','subject + transitive verb + 他',['Use a verb that takes a person object in the intended sense.','Keep the referent clear; do not introduce English object-case inflection into 他.'],['g-svo'],'The him gloss supports object reference; verb selection and Mandarin object syntax are editorial.'),
 ('p000013','s000007','e000015','Possessive reference with 他的','他 + 的 + noun',['Use 他的 for the proposed explicit possession/modification pattern.','The his gloss does not license bare 他 before every possessed noun. Omission of 的 and noun ellipsis need separate review.'],['g-possessive-de'],'The his gloss supports possessive reference. The construction using 的 is an editorial grammar analysis, not a quoted source construction.'),
 ('p000014','s000008','e000015','Recognizing bound 他 meaning other','他 within the source examples 他日 / 他人',['Recognize the other/another meaning of the bound element within the named examples.','Do not replace standalone 别的/另一个 with bare 他. These contrast forms are explanatory exceptions, not assumed learner vocabulary.','Compound-level recognition needs explicit glossing and segmentation review; no free productivity claim is made.'],[],'Bound form and the two compounds are explicit in the exact source row; pedagogical recognition scope and analysis are editorial.'),
 ('p000015','s000009','e000027','我们 as subject','我们 + predicate',['The referent includes the speaker and at least one other person.','Make group membership clear from context; do not mechanically assume that the listener is included or excluded.'],['g-svo'],'The we gloss supports first-person plural reference; subject syntax and group-membership constraints are editorial.'),
 ('p000016','s000009','e000027','我们 as object','subject + transitive verb + 我们',['Use a verb that supports a group/person object in its intended meaning.','Do not treat the English us gloss as requiring a change to the Mandarin form.'],['g-svo'],'The us gloss supports object reference; verb selection and object syntax are editorial.'),
 ('p000017','s000009','e000027','Possessive reference with 我们的','我们 + 的 + noun',['Use explicit 的 in the initial proposed pattern.','Our is a construction-level English rendering here; it is not an exact gloss in the inspected 我们 row.','Omission of 的, possessive noun ellipsis and reflexive/emphatic 我们自己 require separate review.'],['g-possessive-de'],'Possessive reference is an editorial extension from the pronoun core combined with the declared 的 scaffold; the row does not explicitly give an our gloss.')
]
patterns=[]
for pid,sid,eid,label,construction,constraints,grammar,scope in PS:
    r={'id':pid,'sense_id':sid,**base(eid),'label_en':label,'construction':construction,'constraints':constraints,'grammar_prerequisites':grammar,'claim_type':'editorial_interpretation','evidence_scope':scope,'editorial_status':'editorial_requires_review','collocations':[],'regional_notes':[],
       'scaffold_rules':{'mastery_presumed':False,'support_policy':'Resolve each realized non-target word to an entry ID or provide a contextual gloss before practice; foundation membership is no proof of learner knowledge.','grammar_policy':'Teach or explicitly scaffold listed grammar. Additional constructions require declared unresolved grammar rather than silent allowance.'},'unresolved_grammar':[]}
    if pid=='p000010':
        r['unresolved_grammar']=[{'construction':'numeral + classifier + 人','reason':'No dedicated numeral/classifier grammar ID is present in the foundation packet.','status':'requires_coordinator_binding_or_explicit_scaffold'}]
        r['support_glosses']=[{'form':'个','pinyin_numbered':'ge4','gloss_en':'classifier for people (distribution requires review)'},{'form':'位','pinyin_numbered':'wei4','gloss_en':'classifier for people (distribution requires review)'},{'form':'名','pinyin_numbered':'ming2','gloss_en':'classifier for people (distribution requires review)'}]
        r['support_gloss_evidence']='Classifier identities and readings are explicit in the 人 row; English explanatory wording is editorial. Numerals must be resolved/glossed when realized.'
    if pid=='p000014':
        r['unresolved_grammar']=[{'construction':'bound-morpheme recognition inside 他日 and 他人','reason':'No morphology/compound-recognition grammar ID is allocated in the foundation packet.','status':'requires_coordinator_binding_or_explicit_scaffold'}]
        r['support_glosses']=[{'form':'他日','pinyin_numbered':'ta1 ri4','gloss_en':'another day (editorial interpretation of the named source example; not a separately inspected compound entry)'},{'form':'他人','pinyin_numbered':'ta1 ren2','gloss_en':'other people (editorial interpretation of the named source example; not a separately inspected compound entry)'}]
        r['support_gloss_evidence']='The examples and their pinyin are embedded in the exact 他 row; compound English glosses and pedagogical segmentation remain editorial. 日 and contrast forms require explicit glosses if presented to learners.'
    patterns.append(r)

pronunciations=[]
for pid,eid,diac,notes in [
 ('pr000005','e000012','rén',['The row supplies citation second tone; connected-speech timing and realization are unverified.']),
 ('pr000006','e000015','tā',['The same ta1 reading is supplied for both personal-pronoun and bound-form glosses; no separate pronunciation ID is created for each sense.','Spoken homophony comparisons with other written pronouns require later reviewed support.']),
 ('pr000007','e000027','wǒmen',['men5 marks neutral tone in the pinned citation transcription; no stressed men reading is supplied by this row.','wo3 is the citation third tone. Its contextual realization and neutral-tone pitch/duration depend on phrasing and require later audio/editorial review.','Do not mechanically replace citation wo3 with another tone number or prescribe a full dipping third tone in every context.'])]:
    numbered=entries[eid]['lexical_candidates'][0]['pinyin_numbered']
    r={'id':pid,**base(eid),'locale':'cmn-CN','system':'pinyin','citation_form_numbered':numbered,'citation_form_diacritic':diac,'sense_ids':[s['id'] for s in senses if s['entry_id']==eid],
       'claims':[claim(eid,numbered,'retrieved_fact','pinyin'),claim(eid,diac,'normalized_derived','pinyin','Tone numbers converted to diacritics; neutral tone has no mark. Joining syllables is an editorial display convention.')],
       'contextual_pronunciation':{'status':'editorial_requires_review','notes':notes,'source_support':'The inspected row supplies citation pinyin only, not contextual phonetic measurements or all pronunciation variants.'},'audio_status':'not_produced'}
    pronunciations.append(r)

lexicon=[]
template=json.loads((ROOT/'batches/lexical-0001/lexicon.jsonl').read_text().splitlines()[0])
for eid,e in entries.items():
    r={'id':eid,**base(eid),'language':'cmn','canonical_form':e['canonical_form'],'script':'Hans',
       'alternate_forms':[{'form':e['lexical_candidates'][0]['traditional'],'script':'Hant','relation':'identical_written_form' if e['canonical_form']==e['lexical_candidates'][0]['traditional'] else 'traditional_equivalent','source_refs':[SOURCE]}],
       'part_of_speech':'noun' if eid=='e000012' else 'pronoun',
       'part_of_speech_by_sense':{s['id']:s['part_of_speech'] for s in senses if s['entry_id']==eid},
       'pronunciation_ids':[p['id'] for p in pronunciations if p['entry_id']==eid],'sense_ids':[s['id'] for s in senses if s['entry_id']==eid],
       'frequency':copy.deepcopy(e['frequency']),'teaching_order_rank':e['frequency']['teaching_order_rank'],'frequency_status':'pinned_preserved_from_assignment','hsk_mappings':copy.deepcopy(template['hsk_mappings']),
       'lexical_candidates':copy.deepcopy(e['lexical_candidates']), 'alternate_form_candidates':copy.deepcopy(e['alternate_form_candidates']),
       'claims':[claim(eid,e['canonical_form'],'retrieved_fact','simplified_headword'),claim(eid,e['lexical_candidates'][0]['pinyin_numbered'],'retrieved_fact','pinyin'),claim(eid,'Proposed sense grouping and POS labels follow the separate sense records; not a dictionary POS annotation.')],
       'deferred_senses':[], 'segmentation_notes':['Preserve the lexical ID and exact dictionary candidate; longer strings and compounds require alternative segmentation analysis.'],
       'register_notes':[],'homograph_status':'Exact simplified-headword scan found one row in the pinned artifact; distinct source glosses preserved in the candidate. No homograph was silently discarded.',
       'editorial_confidence':'provisional_source_backed_core','sense_inventory_status':'common_source_glosses_allocated_pending_editorial_review','unresolved_claims':['HSK edition mappings remain unresolved; never infer levels from frequency.','Sense boundaries, POS and construction details require independent review.']}
    r['source_refs']=copy.deepcopy(e['source_refs'])
    if eid=='e000012':
        r['deferred_senses']=[{'status':'not_asserted_without_supplemental_evidence','scope':'Surname, specialized/literary senses, region-specific uses and independent senses inferred solely from compounds.','reason':'The exact target row supports person/people plus classifier information only.'}]
        r['segmentation_notes']+=['一个人 can be a counted noun phrase or a separate alone/by-oneself expression. Do not select its segmentation or target sense without context.']
    elif eid=='e000015':
        r['deferred_senses']=[{'status':'not_asserted_without_supplemental_evidence','scope':'Generic, indefinite, nonhuman or discourse-specific 他 and additional productive compounds.','reason':'Preserve usually-male personal pronoun and explicitly bound other as two proposed senses; no exhaustive claim beyond the inspected row.'}]
        r['register_notes']=[{'value':'Modern written personal-pronoun use is usually male; the source dates this usage to the early 20th century.','claim_type':'retrieved_fact','source_refs':[SOURCE]}]
    else:
        r['deferred_senses']=[{'status':'not_asserted_without_supplemental_evidence','scope':'Institutional/editorial/royal we, fixed inclusive/exclusive contrasts, and separate reflexive/emphatic constructions.','reason':'The row lists we/us/ourselves but does not supply these sense boundaries or syntactic rules. Ourselves remains represented in s000009, not erased.'}]
        r['segmentation_notes']+=['Treat 我们 as the target lexical item; do not count 我 and 们 as independently mastered words.','Map 我們 to the same proposed sense and citation pronunciation; script conversion is not another sense.']
    lexicon.append(r)

def write(name,obj):
    p=OUT/name
    if name.endswith('.jsonl'):p.write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in obj))
    else:p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
for name,rows in [('lexicon.jsonl',lexicon),('senses.jsonl',senses),('patterns.jsonl',patterns),('pronunciations.jsonl',pronunciations)]:write(name,rows)
freeze={'batch_id':'LEX-0002','dataset_version':V,'schema_version':job['schema_version'],'source_manifest_version':job['source_manifest_version'],'source_id':SOURCE,'source_sha256':src['sha256'],'source_decompressed_sha256':src['decompressed_sha256'],
        'entry_ids':[r['id'] for r in lexicon],'sense_ids':[r['id'] for r in senses],'pattern_ids':[r['id'] for r in patterns],'pronunciation_ids':[r['id'] for r in pronunciations],
        'unused_reserved_ids':{'sense_ids':[x for x in job['sense_ids'] if x not in {r['id'] for r in senses}],'pattern_ids':[x for x in job['pattern_ids'] if x not in {r['id'] for r in patterns}],'pronunciation_ids':[x for x in job['pronunciation_ids'] if x not in {r['id'] for r in pronunciations}]},
        'status':'proposal_source_backed_draft_ready_for_authoring','canonical_freeze_performed':False,'common_senses':len(senses),'publication':'blocked_pending_editorial_review','human_review':'pending','model_review':'pending',
        'authoring_scope':{'personal_noun_and_pronoun_core':['s000006','s000007','s000009'],'bound_form_recognition':['s000008'],'constraints':'All are proposed draft objectives. Scaffolding and explicit unresolved grammar declarations are required. Bound-form drafts initially recognize named source examples only; personal pronoun coverage cannot satisfy bound-form coverage.'},
        'editorial_assumptions':['Person/people is one proposed human-noun sense.','English case alternatives do not automatically create separate Mandarin senses.','The bound other gloss of 他 is a distinct proposed sense with limited initial recognition scope.','We/us/ourselves share a first-person plural reference core; English reflexive syntax is not licensed automatically.','Possessive patterns with 的 and grammatical use constraints are editorial interpretations.'],
        'evidence_policy':'Only exact source facts are retrieved claims. POS, expanded definitions, sense grouping, syntax, compound gloss paraphrases and contextual speech notes are editorial or unresolved. Source facts are not human approvals.',
        'source_attribution':{'credit':'CC-CEDICT contributors and MDBG; original CEDICT work by Paul Andrew Denisowski (1997, 1998).','source_url':src['url'],'license':'CC-BY-SA-4.0','license_url':src['license_url'],'modifications':'Draft curriculum sense grouping, explanations, usage patterns and diacritic display added; exact source rows retained. No source endorsement implied.'},
        'next_action':'Coordinator reviews and accepts or revises proposed IDs, boundaries and authoring constraints; bind unresolved grammar/scaffolds before authoring. Merge only after review; retain original ranking and unused reservations.'}
write('freeze-proposal.json',freeze)
print(json.dumps({'written_counts':{'lexicon':len(lexicon),'senses':len(senses),'patterns':len(patterns),'pronunciations':len(pronunciations)},'source_sha256':sha(raw),'source_decompressed_sha256':sha(unpacked)},indent=2))
