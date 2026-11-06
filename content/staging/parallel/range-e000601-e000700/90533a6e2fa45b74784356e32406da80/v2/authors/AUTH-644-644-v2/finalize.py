"""Select fresh final author bytes, preserving the first preflight unchanged."""
import copy
import datetime
import json
import build

s = build.starter
OWN = build.OWN
BASE = build.BASE
ROOT = build.ROOT

def main():
    semantic = s.read(OWN / 'e000644-semantic.json')
    # Context-specific descriptive predicate, not a possessive use of de5.
    build.lex['蓝色的'] = {'surface': '蓝色的', 'pinyin': 'lan2se4 de5', 'gloss': 'blue (descriptive predicate)', 'entry_id': None}
    for kind in ('listening', 'reading'):
        semantic[kind]['payload']['questions'][0]['explanation']['zh'] = '这里的派表示小林安排小周去检查自行车。'
        semantic[kind]['payload']['exposure_control']['pre_submission_support'] = 'Only non-answer-revealing contextual support may be available. Target glosses in canonical tokens and every field annotation are withheld until submission. Listening transcript and pinyin are also withheld until submission; reading text remains visible. Any earlier reveal is assisted.'
    semantic['writing']['payload']['reference_translation_visibility'] = 'post_submission_only'
    for item in semantic.values():
        item['segments'] = build.segments(item['text'])
        item['field_segments'] = [{'path': path, 'segments': build.segments(value)} for path, value in build.field_coverage.discover_fields(item)]
    packet_path = BASE / 'packets/AUTH-644-644-v2.json'
    packet = s.read(packet_path)
    obj_path = ROOT / packet['items'][0]['objective_path']
    objective = s.read(obj_path)
    job = packet['items'][0]['job']
    semantic_path = OWN / 'e000644-semantic-final.json'
    s.save(semantic_path, semantic)
    bundle = s.assemble(objective, job, s.read(semantic_path))
    bundle_path = OWN / 'e000644-preflight-002.json'
    s.save(bundle_path, bundle)
    saved_bundle = s.read(bundle_path)
    errors = s.validate_bundle(saved_bundle)
    assert not errors, errors
    listening, reading = bundle['assets'][:2]
    assert listening['text'] == '\n'.join(t['text'] for t in listening['payload']['turns'])
    assert listening['payload']['questions'] == reading['payload']['questions']
    # This is an author self-check, not a blind solve or independent audit.
    masked = listening['text'].replace('派', '□')
    check = {
        'kind': 'author_self_check_only',
        'masked_passage': masked,
        'semantic_distinction': 'Xiao Lin assigns Xiao Zhou to go inspect the bicycle tomorrow, versus Xiao Lin only permitting Xiao Zhou’s proposal, versus Xiao Zhou deciding independently without an assignment from Xiao Lin.',
        'same_option_facts': ['Xiao Lin', 'Xiao Zhou', 'tomorrow', 'going to inspect the bicycle'],
        'mask_assessment': 'With pai4 masked, no role title, roster, prior decision, paraphrasing clause, color, logbook or date identifies the arrangement source. All three arrangement statuses remain compatible. The neutral subject is explicit in the masked clause, but permission and assignment can both take that subject; self-initiation with permission is likewise not excluded by the support. No option-only person, location, task or chronology decides the answer.',
        'target_contribution': 'Only pai4 in the explicit affirmative A pai4 B qu4 + inspect-bicycle frame establishes A’s assigning relation. The question asks arrangement source, not who goes or whether work is complete.',
        'definition_check': 'The introduction, two receptive explanations, all target annotation glosses, speaking construction support and writing construction support retain person-dispatch to go undertake a task. No resource dispatch or general allocation is defined as taught.',
        'writing_causal_check': 'Chinese task, English task, bilingual expectations, hidden reference and translation all treat the document’s two different dates as reason for the school’s verification arrangement. No field asks why the dates arose. The separate labeled reason is scoped to the immediately preceding arrangement.',
        'rubric_check': 'A missing reason sets content 0 and a thin reason may set content 1; usage 2 remains possible for a correct target construction without a reason. Content and usage remain independent.',
        'annotations': 'Every discovered Chinese field and canonical text has exact authored segmentation. Blue descriptive predicate uses a contextual chunk; conjunction 和 and progressive 正在 have context-specific support. No dictionary-selected fallback or extra entry mapping.',
        'exposure_check': 'Written metadata withholds passage translation, target gloss, answers, evidence and explanations until submission; listening transcript and pinyin are withheld too. Speaking model/correction and writing reference/translation/feedback are post-submission. Renderer enforcement has not been inspected.',
        'uncertainties': [],
        'independent_review': 'pending',
    }
    check_path = OWN / 'author-self-check-002.json'
    s.save(check_path, check)
    validation = {
        'recorded_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'packet_sha256': s.file_hash(packet_path),
        'objective_file_sha256': s.file_hash(obj_path),
        'objective_sha256': s.objective_hash(objective),
        'job_sha256': s.digest(job),
        'semantic_path': str(semantic_path.relative_to(ROOT)),
        'semantic_sha256': s.file_hash(semantic_path),
        'preflight_path': str(bundle_path.relative_to(ROOT)),
        'preflight_sha256': s.file_hash(bundle_path),
        'self_check_path': str(check_path.relative_to(ROOT)),
        'self_check_sha256': s.file_hash(check_path),
        'validation_errors': errors,
        'han_characters': listening['difficulty']['han_characters'],
        'asset_bindings': [{'asset_id': a['id'], 'revision': a['revision'], 'content_sha256': s.common.content_hash(a), 'asset_sha256': s.digest(a), 'family_id': a['content_family_id']} for a in bundle['assets']],
        'flags': bundle['flags'],
        'independent_review': 'pending; author preflight only',
    }
    s.save(OWN / 'validation-002.json', validation)
    print(json.dumps(validation, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
