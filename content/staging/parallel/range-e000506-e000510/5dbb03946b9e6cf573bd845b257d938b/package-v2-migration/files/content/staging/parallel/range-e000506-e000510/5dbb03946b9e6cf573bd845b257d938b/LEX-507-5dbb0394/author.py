import copy
import gzip
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[4]
A = json.loads((JOB / 'assignment.json').read_text())
I = json.loads((JOB / 'inputs.json').read_text())
E = I['entries'][0]
assert ROOT.name == 'content'
sha = lambda b: hashlib.sha256(b).hexdigest()
for rel, expected in A['input_hashes'].items():
    assert sha((ROOT / rel).read_bytes()) == expected, rel
raw = gzip.decompress((ROOT / 'research/lexical/snapshots/cedict-20261103.txt.gz').read_bytes())
assert sha(raw) == '13d0d4cdf42e4a8ca840a376ede5df75bf4fdfa0e991a7d7653d45e65c2080b1'
lines = raw.decode().splitlines()
hits = [(n, x) for n, x in enumerate(lines, 1) if not x.startswith('#') and len(x.split(' ')) > 1 and x.split(' ')[1] == '根本']
row = E['lexical_candidates'][0]
assert hits == [(row['source_line'], row['source_row'])]
assert sha(hits[0][1].encode()) == row['row_sha256']
evidence = dict(source_id='cedict-20261103', artifact_sha256=A['input_hashes']['research/lexical/snapshots/cedict-20261103.txt.gz'], line_number_1_based=57583, line_text=row['source_row'], line_sha256_utf8_without_newline=row['row_sha256'])
envelope = {k: A[k] for k in ['job_id', 'batch_id', 'role', 'worker_identity', 'dataset_version', 'source_manifest_version', 'schema_version', 'prompt_version', 'validator_version']}
envelope.update(configured_model=A['model'], configured_reasoning_effort=A['reasoning_effort'], actual_model=None, actual_model_status='Exact runtime model identifier is not exposed. The assignment configures gpt-6.1-sol/high; developer describes the agent as GPT-6 based. Configuration is not runtime verification.', role_boundary='Lexical author only. No independent review, freeze, publication, or acceptance claimed.')

def base(id):
    return dict(id=id, entry_id='e000507', dataset_version=A['dataset_version'], revision=1, source_refs=['cedict-20261103'], source_evidence=[evidence], status='draft', human_review='pending')

def claim(value, kind='editorial_interpretation', field='gloss', notes=None):
    c = dict(value=value, claim_type=kind, evidence=dict(source_id='cedict-20261103', line_number_1_based=57583, field=field), editorial_status='source_supported' if kind in ['retrieved_fact','normalized_derived'] else 'editorial_requires_review')
    if notes: c['notes'] = notes
    return c

scaffold = dict(mastery_presumed=False, support_policy='Resolve every realized non-target word to an entry ID or explicit contextual gloss before practice. Foundation membership and rank do not establish mastery.', grammar_policy='Explicitly teach or scaffold construction grammar before assessment. Listed unresolved grammar is not silently approved.')
specs = [
 ('s000405','adjective','fundamental; basic', ['fundamental','basic'], 'Fundamental or basic: relating to what is most essential or underlying.', '最基本、关系到事物基础的。', ['p000801'], [
  'Fundamental and basic are grouped as English alternatives for one attributive property; the source does not give independent POS or sense boundaries.',
  'Proposed attributive uses include 根本问题 and 根本的改变. A 最根本的 phrase expresses the most fundamental; degree syntax and omission of 的 require editorial review.',
  'The property concerns an underlying basis, not every meaning of English basic such as easy or elementary. Do not make a blanket ban on predicative use from the attributive teaching focus.'
 ]),
 ('s000406','noun','root', ['root'], 'The underlying root, basis, or foundation of something.', '事物的基础或根源。', ['p000802','p000805'], [
  'Root is the retrieved gloss. Basis/foundation are editorial explanatory paraphrases, not additional quoted glosses.',
  'Proposed abstract nominal uses include 问题的根本 and 是根本; do not substitute this item for every physical or botanical English root.',
  '从根本上 presents the underlying basis as the point from which an action changes or addresses something. It is analyzed here as a construction using this nominal basis meaning, not a fourth lexical sense.',
  'The row lists CL:個|个[ge4]. Preserve this classifier metadata, but do not infer that every abstract 根本 can be counted freely with 个 or promote 一个根本 to a default teaching example.'
 ]),
 ('s000407','adverb','simply; absolutely (not); (not) at all', ['simply','absolutely (not)','(not) at all'], 'Emphasizes a categorical assertion: simply or really; with a negative predicate, absolutely not or not at all.', '强调情况完全如此；与否定词连用时强调完全不是或完全没有。', ['p000803','p000804'], [
  'Negative and affirmative emphasis share one proposed adverb sense. Polarity is supplied by the predicate; 根本 itself is not a negator.',
  'Negative 根本不 and 根本没(有) strongly reject a property, possibility, occurrence, or existence as appropriate to that predicate. Do not treat 不 and 没 as freely interchangeable.',
  'Affirmative 根本就是 emphatically insists on an identification or characterization. The affirmative construction is editorially proposed from simply, not an example quoted by the dictionary.',
  'Simply is read as categorical emphasis here, not as easily or by a simple method. 根本 is not a general equivalent of 基本上 meaning roughly or on the whole.',
  'Emphasis can sound insistent or confrontational in disagreement; discourse force and register are editorial judgments, not source labels. No measured frequency comparison between negative and affirmative use is available.'
 ])
]
senses=[]
for sid,pos,label,glosses,definition,zh,pids,notes in specs:
    s=base(sid)
    s.update(part_of_speech=pos, definition_en=definition, learner_explanation_en=definition, meaning_zh=zh, explicit_source_gloss=label, explicit_source_glosses=glosses, curriculum_status='proposed_taught_pending_review', pattern_ids=pids, usage_notes=notes, claims=[claim(g,'retrieved_fact') for g in glosses]+[claim(definition),claim(pos,notes='CC-CEDICT supplies no exhaustive POS field; POS, sense grouping, commonness, register and construction constraints are editorial.')], editorial_confidence=dict(label='provisional',calibrated_probability=None,reason='Exact glosses retrieved; three-way functional analysis and learner explanations require independent review.'), commonness=dict(status='editorial_common_use_candidate',sense_frequency=None,source_support='No sense-level frequency or corpus examples in the permitted snapshot.'), unresolved_claims=['Independent reviewer must adjudicate POS, grouping and construction scope before lexical freeze.'], authoring_guidance=dict(status='no_authoring_before_independent_lexical_review',required_support=scaffold['support_policy'],assessment_boundary='Assess intended sense and construction; the presence of 根本 alone is insufficient.'))
    senses.append(s)

pattern_specs=[
 ('p000801','s000405','Fundamental or basic property','根本 + noun phrase; 根本的 + noun phrase', [
  'The target modifies a noun denoting an issue, task, change, or other thing characterized as fundamental. The optional-looking 的 variants require context; do not teach free deletion in all phrases.',
  '最根本的 + noun phrase is a proposed superlative extension; do not assume arbitrary degree modifiers or unrestricted 很根本 from this pattern.'
 ], ['根本问题','根本的改变','最根本的问题'], ['Attributive modifier placement, context-sensitive 的, and optional superlative 最 are editorial construction grammar; assignment allocates no prerequisites.']),
 ('p000802','s000406','Underlying basis as a noun','noun phrase + 的根本; noun phrase + 是 + 根本', [
  'Refer to the basis or root of something abstract; the possessive/modifier context or predicate must make the intended basis clear.',
  'CL:個|个[ge4] is preserved as dictionary classifier metadata. It does not establish freely productive counting in all abstract nominal contexts; do not mechanically generate 一个根本.',
  'The source classifier is not a separate sense, an alternate form of 根本, or a pronunciation of 根本.'
 ], ['问题的根本'], ['Nominal modification with 的, 是 predication, and any counted-noun syntax require explicit scaffolding; assignment allocates no prerequisites.']),
 ('p000803','s000407','Categorical negative emphasis','subject + 根本 + 不 / 没(有) + predicate', [
  '根本 precedes the negative predicate and intensifies its denial. It does not supply negation itself.',
  'Select 不 versus 没(有) by the intended predicate and time/aspect meaning. Preserve distinctions between denial of a property/possibility and nonoccurrence/nonexistence.',
  'Do not translate 根本 as fundamentally in every negative sentence; choose absolutely not or not at all when the force is emphatic denial.'
 ], ['根本不知道','根本没去','根本没有'], ['Adverb scope and placement plus 不 versus 没(有) selection require instruction; assignment allocates no prerequisites.']),
 ('p000804','s000407','Categorical affirmative emphasis','subject + 根本 + 就 + 是 + noun phrase / characterizing predicate', [
  'Use a positively asserted identification or characterization that the speaker strongly insists upon; the source simply gloss motivates this editorial affirmative subuse.',
  '就 is part of this proposed high-utility construction, not part of the headword and not asserted obligatory in every affirmative use.',
  'The target does not mean merely easy, roughly, or a simple manner of acting; discourse emphasis must be recoverable from context.',
  'A noun phrase may require its own classifier or modifier; scaffold it independently. Do not infer that the classifier metadata on 根本 governs the following noun.'
 ], ['根本就是'], ['就 emphasis and its scope with 是 plus a characterizing complement require instruction; assignment allocates no prerequisites.']),
 ('p000805','s000406','Change or address the underlying basis','从根本上 + verb phrase', [
  'Present the action as operating on the underlying basis, for example fundamentally solving or changing something.',
  'Analyze this as a construction with noun 根本; its adverbial function at phrase level is not alone evidence for a new lexical sense.',
  'Do not equate 从根本上 with the categorical emphatic placement in 根本不 or 根本就是; assess which interpretation the sentence requires.'
 ], ['从根本上解决','从根本上改变'], ['从…上 framing with an abstract nominal basis and adverbial placement require instruction; assignment allocates no prerequisites.'])
]
patterns=[]
for pid,sid,label,construction,constraints,collocations,unresolved in pattern_specs:
    p=base(pid)
    p.update(sense_id=sid,label_en=label,construction=construction,constraints=constraints,grammar_prerequisites=[],claim_type='editorial_interpretation',editorial_status='editorial_requires_review',evidence_scope='The exact dictionary row supports the associated gloss and citation reading only. This construction, collocations, POS analysis, register and constraints are editorial proposals; no source example sentence or corpus attestation is claimed.',collocations=collocations,collocations_status='editorial_examples_not_retrieved_attestations',regional_notes=[],scaffold_rules=scaffold,unresolved_grammar=unresolved)
    if pid=='p000802': p['source_classifier_metadata']=dict(exact_gloss='CL:個|个[ge4]',traditional='個',simplified='个',pinyin_numbered='ge4',claim_type='retrieved_fact',applicability='Nominal use proposed; productivity and contextual classifier pronunciation not established by the row.')
    patterns.append(p)

lex=base('e000507')
lex.update(language='cmn',canonical_form='根本',script='Hans',alternate_forms=[],alternate_form_candidates=E['alternate_form_candidates'],part_of_speech='adjective; noun; adverb',part_of_speech_by_sense={s['id']:s['part_of_speech'] for s in senses},pronunciation_ids=['pr000207'],sense_ids=[s['id'] for s in senses],source_refs=E['source_refs'],frequency=E['frequency'],teaching_order_rank=506,frequency_status='pinned_preserved_from_assignment',lexical_candidates=E['lexical_candidates'],homograph_status='One exact simplified-headword row in the pinned artifact; all glosses and the one citation reading are preserved.',sense_inventory_status='three_function_inventory_proposed_pending_independent_review',editorial_confidence='provisional',claims=[claim('根本','retrieved_fact','simplified_headword'),claim('gen1 ben3','retrieved_fact','pinyin'),claim('Three POS senses: fundamental/basic adjective, root/basis noun, and categorical emphatic adverb. Negative and affirmative emphasis are one sense with separate patterns.')],deferred_senses=[],segmentation_notes=['Treat 根本 as the lexical target; do not infer mastery of its individual characters.','根本法 is a separate dictionary headword and is not imported as a fourth sense.','从根本上 is a construction proposed under the noun sense, not a second citation reading.'],register_notes=[dict(value='No formal, literary, regional or colloquial label occurs in the exact row. Emphatic insistence and the tone of a disagreement are editorial contextual judgments.',claim_type='editorial_interpretation')],unresolved_claims=['POS, sense grouping, commonness and constructions await independent editorial review.','No HSK level or sense frequency inferred.'],hsk_mappings=[dict(framework=f,edition=ed,status='unresolved',level=None,source_refs=[],reason='No official inventory inspected; no mapping inferred from rank.') for f,ed in [('HSK','2010-six-level-syllabus'),('Chinese Proficiency Grading Standards for International Chinese Language Education','GF0025-2021'),('HSK','2025-11-syllabus/2026-07-exam')]],hsk_mapping_authority='data/hsk-mappings.jsonl; all three editions unresolved')

pron=base('pr000207')
pron.update(locale='cmn-CN',system='pinyin',citation_form_numbered='gen1 ben3',citation_form_diacritic='gēnběn',sense_ids=lex['sense_ids'],claims=[claim('gen1 ben3','retrieved_fact','pinyin'),claim('gēnběn','normalized_derived','pinyin','Tone numbers converted to diacritics; joined syllables are a display convention.')],contextual_pronunciation=dict(status='unresolved',notes=['The row supplies only citation gen1 ben3. No alternate reading or neutral-tone reduction is asserted.','Contextual third-tone realization, stress, phrasing and any phrase-level sandhi require later independent phonetic/editorial review; do not derive a full dipping contour in every context.'],source_support='Citation pinyin only; no audio or contextual phonetic measurements.'),audio_status='not_produced')

dispositions=[
 dict(gloss='fundamental',disposition='proposed_taught',sense_id='s000405',rationale='Core adjective gloss; POS is editorial.'),
 dict(gloss='basic',disposition='grouped_with_same_sense',sense_id='s000405',rationale='Alternative adjective paraphrase; no independent meaning boundary established by a slash.'),
 dict(gloss='root',disposition='proposed_taught',sense_id='s000406',rationale='Nominal underlying-root interpretation; foundation/basis are explicitly editorial paraphrases.'),
 dict(gloss='simply',disposition='grouped_emphatic_adverb',sense_id='s000407',pattern_id='p000804',rationale='Categorical affirmative emphasis proposed, excluding easily/by a simple method. Affirmative syntax is editorial, not dictionary example evidence.'),
 dict(gloss='absolutely (not)',disposition='grouped_emphatic_adverb',sense_id='s000407',pattern_id='p000803',rationale='Negative emphasis with an independently negative predicate; parentheses do not make 根本 itself negative.'),
 dict(gloss='(not) at all',disposition='grouped_emphatic_adverb',sense_id='s000407',pattern_id='p000803',rationale='Alternative English rendering of emphatic denial; not a separate slash-derived sense.'),
 dict(gloss='CL:個|个[ge4]',disposition='construction_metadata',sense_id='s000406',pattern_id='p000802',rationale='Exact classifier forms and citation reading preserved; nominal applicability is editorial. Not a sense or pronunciation of 根本, and not a blanket license for free counting.')
]
for d in dispositions: d.update(entry_id='e000507',source_line=57583,source_row_sha256=row['row_sha256'])
clarification='Confirmed assignment-envelope count defect: lexicon.jsonl must be 1 for sole owned e000507. Preserve original assignment bytes and record this lead clarification in handoff; do not add any entry. All other entry scope fields correctly specify e000507 only. I will preserve a hashed clarification receipt.'
issues=[dict(id='LEX-507-I01',severity='major',affected_ids=[p['id'] for p in patterns],evidence='cedict-20261103 line 57583 contains only headword, citation pinyin, seven gloss fields and classifier metadata; there are no retrieved construction examples or POS/register labels. Assignment grammar_prerequisites is empty.',next_action='Independent lexical reviewer must adjudicate the five editorial patterns and supply explicit scaffolding for declared unresolved grammar before any learning assets are authored.')]
decision=dict(entry_id='e000507',proposed_sense_ids=lex['sense_ids'],proposed_pronunciation_ids=['pr000207'],whole_entry_status='three_function_inventory_proposed_pending_independent_review',all_source_glosses_accounted=True,common_sense_inventory_claim='All three common-function candidates requested by the task are represented. Their commonness and grouping are editorial, not a corpus frequency result or independent approval.',subuses=[dict(label='fundamental/basic',disposition='s000405_adjective',claim_type='editorial_interpretation'),dict(label='root/basis/foundation',disposition='s000406_noun',claim_type='editorial_interpretation'),dict(label='negative and affirmative categorical emphasis',disposition='s000407_shared_adverb_with_p000803_and_p000804',claim_type='editorial_interpretation'),dict(label='从根本上',disposition='p000805_construction_of_s000406',claim_type='editorial_interpretation')],word_vs_construction='Three POS senses proposed. Classifier metadata is not a sense. Negative/affirmative polarity and 从根本上 are construction distinctions, not forced new lexical meanings.',deferred_or_unresolved=[],unsupported_essential_meanings=[],additional_ids_required_now=dict(sense=0,pronunciation=0,pattern=0),inventory_limitation='The permitted source is one dictionary row, not exhaustive contemporary corpus evidence. Independent review may revise boundaries; request additional IDs before any new sense is authored.')

def writejson(name,obj): (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
for name,records in [('lexicon.jsonl',[lex]),('senses.jsonl',senses),('patterns.jsonl',patterns),('pronunciations.jsonl',[pron])]:
    (JOB/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in records))
writejson('evidence.json',dict(**envelope,input_hashes=A['input_hashes'],assignment_sha256=sha((JOB/'assignment.json').read_bytes()),retrieved=dict(exact_headword_matches=[dict(line_number_1_based=n,line_text=x,row_sha256=sha(x.encode())) for n,x in hits],source_evidence=[evidence],all_substring_matches=[dict(line_number_1_based=n,line_text=x,scope='search context only; not evidence for a new sense') for n,x in enumerate(lines,1) if '根本' in x],scan_scope='Complete decompressed pinned snapshot; exact simplified headword and whole-row substring searches.',citation_numbered='gen1 ben3'),editorial=dict(sense_decision=decision,negative_affirmative_grouping='One categorical emphasis meaning; differing polarity and affirmative 就是 cooccurrence are represented by separate patterns. The source supplies glosses, not an explicit polarity theory.',register_commonness='Editorial only. No source register labels or sense-frequency evidence. No formal/colloquial, regional, or comparative frequency claim is asserted.',noun_classifier='Preserve CL:個|个[ge4] verbatim; construction metadata does not prove productive counting in all abstract contexts.'),gloss_dispositions=dispositions,unresolved_issues=issues,no_external_sources_used=True))
writejson('freeze-proposal.json',dict(**envelope,status='proposal_only_pending_independent_review',self_approval=False,frozen=False,entry_decisions=[decision],gloss_dispositions=dispositions,pronunciation_policy='Preserve gen1 ben3 and derived gēnběn. Contextual pronunciation unresolved; no audio.',unresolved_issues=issues,next_action='Independent lexical review must accept or revise the proposed inventory and patterns before any freeze or asset authoring.'))

checks=dict(input_hashes_matched=True,source_line_hashes_matched=True,decompressed_hash_matched=True,json_parse='passed',allocated_ids_only=True,all_source_glosses_dispositioned=True,frequency_and_forms_preserved=True,record_counts={'lexicon.jsonl':1,'senses.jsonl':3,'patterns.jsonl':5,'pronunciations.jsonl':1},review_scope='Author mechanical verification only; no independent language review.')
for name,count in checks['record_counts'].items():
    records=[json.loads(x) for x in (JOB/name).read_text().splitlines()]
    assert len(records)==count
    allocated=A['entry_ids'] if name=='lexicon.jsonl' else A[{'senses.jsonl':'sense_ids','patterns.jsonl':'pattern_ids','pronunciations.jsonl':'pronunciation_ids'}[name]]
    assert all(x['id'] in allocated and x['entry_id']=='e000507' for x in records)
assert [d['gloss'] for d in dispositions]==row['glosses']
assert lex['frequency']==E['frequency'] and lex['lexical_candidates']==E['lexical_candidates']
writejson('verification.json',dict(**envelope,**checks))
outputs={name:dict(sha256=sha((JOB/name).read_bytes()),bytes=(JOB/name).stat().st_size) for name in ['lexicon.jsonl','senses.jsonl','patterns.jsonl','pronunciations.jsonl','evidence.json','freeze-proposal.json','verification.json','author.py']}
writejson('handoff.json',dict(**envelope,status='authored_proposal_pending_independent_review',entry_ids=['e000507'],input_hashes=A['input_hashes'],assignment_sha256=sha((JOB/'assignment.json').read_bytes()),outputs=outputs,used_ids=dict(entry_ids=['e000507'],sense_ids=lex['sense_ids'],pattern_ids=[p['id'] for p in patterns],pronunciation_ids=['pr000207']),unused_allocated_ids=dict(entry_ids=[],sense_ids=[],pattern_ids=[],pronunciation_ids=[]),verification=checks,entry_decisions=[decision],unresolved_issues=issues,blockers=[],ready_for_independent_review=True,ready_for_freeze=False,additional_id_needs=dict(sense=0,pronunciation=0,pattern=0),lead_clarifications=[dict(source='Parent /root collaboration message to this worker',issue='assignment.required_outputs.lexicon.jsonl erroneously says 2 despite sole owned entry e000507',exact_message=clarification,message_sha256_utf8=sha(clarification.encode()),resolution='Write exactly one lexical entry e000507; leave assignment.json and inputs.json unchanged.')],lead_actions=['Obtain independent lexical review of the three senses, especially shared negative/affirmative emphasis and noun-based 从根本上.','Adjudicate the declared construction grammar and scaffold all non-target vocabulary before authoring.'],no_external_sources_used=True,audio_produced=False,self_review_or_freeze_claimed=False))
print(json.dumps(checks,ensure_ascii=False,indent=2))
