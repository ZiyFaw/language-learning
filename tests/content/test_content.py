from dataclasses import replace
import pytest
from packages.contracts import Skill, Span, Lexeme, Sense, Token
from packages.language_packs.text import utf16_span, slice_utf16, MandarinPack, StructuralRTLReader
from content.demo import load_demo
from content.catalog import Catalog, resolve_span, queue_key
from content.selection import eligible, select_assets, replacement
from content.validation import validate_asset, asset_checksum
from content.workflow import ReviewRecord, transition, release_manifest
from content.generation import GenerationBrief, generate_candidate


def test_demo_separation_and_inventory():
    lexemes, assets = load_demo()
    assert not eligible(assets, "demo-like-sense", list(Skill))
    assert eligible(assets, "demo-like-sense", list(Skill), allow_demo=True)
    assert not eligible(assets, "demo-like-sense", [], allow_demo=True)
    assert all(validate_asset(a, lexemes, require_audio=False) == [] for a in assets)
    assert validate_asset(assets[0], lexemes) == ["audio_missing"]
    with pytest.raises(ValueError):
        release_manifest(assets, release_id="production")
    assert release_manifest(assets, release_id="demo", allow_demo=True)["demo"]


def test_replacements_exclude_every_seen_family_and_stop_at_limit():
    _, assets = load_demo()
    initial = select_assets(assets, "demo-like-sense", Skill.reading, allow_demo=True)
    seen = {a.family_id for a in initial}
    first = replacement(assets, "demo-like-sense", Skill.reading, seen, 0, allow_demo=True)
    assert first and first.family_id not in seen
    seen.add(first.family_id)
    second = replacement(assets, "demo-like-sense", Skill.reading, seen, 1, allow_demo=True)
    assert second and second.family_id not in seen
    assert replacement(assets, "demo-like-sense", Skill.reading, seen, 2, allow_demo=True) is None
    changed = [a.model_copy(update={"status": "withdrawn"}) for a in assets]
    assert not select_assets(changed, "demo-like-sense", Skill.reading, allow_demo=True)


def test_required_module_eligibility_does_not_require_disabled_modules():
    _, assets = load_demo()
    only_reading = [a for a in assets if a.skill == Skill.reading]
    assert eligible(only_reading, "demo-like-sense", [Skill.reading], allow_demo=True)
    assert not eligible(only_reading, "demo-like-sense", [Skill.reading, Skill.listening], allow_demo=True)


def test_unicode_candidates_and_unresolved_span_preserved():
    lexemes, assets = load_demo()
    text = "🙂我喜歡茶e\u0301"
    span = utf16_span(text, 2, 4)
    assert span.start == 3 and span.text == "喜歡"
    assert slice_utf16(text, span.start, span.end) == span.text
    with pytest.raises(ValueError):
        slice_utf16(text, 0, 1)
    found = MandarinPack().candidates(text, lexemes)
    assert any(c.lexeme_id == "demo-like" and c.span.text == "喜歡" for c in found)
    asset = assets[0]
    pos = asset.text.index("喜欢")
    selected = utf16_span(asset.text, pos, pos + 2)
    assert resolve_span(asset, selected, lexemes)[0]["sense_id"] == "demo-like-sense"
    unresolved = utf16_span(asset.text, 0, 2)
    assert resolve_span(asset, unresolved, lexemes) == []
    assert queue_key("demo-like", "demo-like-sense", asset_id="a", span=selected) == queue_key(
        "demo-like", "demo-like-sense", asset_id="b", span=selected
    )
    assert queue_key(None, None, asset_id="a", span=unresolved) != queue_key(
        None, None, asset_id="b", span=unresolved
    )


def test_catalog_rank_and_script_changes_preserve_identity_and_hsk_edition():
    entries, _ = load_demo()
    catalog = Catalog(entries)
    old = entries[0]
    updated = old.model_copy(deep=True)
    updated.frequency[0].rank = 100
    updated.form = "喜歡"
    catalog.import_lexemes([updated])
    assert catalog.lexemes[old.id].senses[0].id == old.senses[0].id
    assert catalog.search("xihuan")[0].id == old.id
    assert catalog.search(hsk_edition="unmapped-demo")[0].classifications[0].level is None
    assert catalog.search(hsk_edition="invented") == []
    assert catalog.search(dataset="demo-order", max_rank=20) == []


def test_catalog_semantic_updates_cannot_redefine_historical_sense_identity():
    entries, _ = load_demo()
    catalog = Catalog(entries)
    original = entries[0]
    for update in (
        {"meaning": "a different meaning"},
        {"common": not original.senses[0].common},
        {"usage_patterns": ["changed-construction"]},
    ):
        changed = original.model_copy(deep=True)
        changed.senses[0] = changed.senses[0].model_copy(update=update)
        with pytest.raises(ValueError, match="historical sense semantics"):
            catalog.import_lexemes([changed])
        assert catalog.lexemes[original.id] == original
    with pytest.raises(ValueError, match="historical sense semantics"):
        catalog.import_lexemes([original.model_copy(update={"senses": []})])
    expanded = original.model_copy(deep=True)
    expanded.senses.append(
        Sense(id="new-distinct-sense", meaning="additional meaning", usage_patterns=["new-construction"])
    )
    catalog.import_lexemes([expanded])
    assert catalog.lexemes[original.id].senses[0] == original.senses[0]


def test_structure_errors_and_tampered_checksum():
    entries, assets = load_demo()
    asset = assets[5].model_copy(deep=True)
    asset.questions[0].answer = 999
    asset.questions[0].evidence = Span(start=0, end=2, text="wrong")
    asset.usage_pattern_id = "wrong"
    asset.sense_id = "missing"
    issues = validate_asset(asset, entries)
    assert {
        "answer_out_of_range",
        "invalid_question_evidence",
        "checksum_mismatch",
        "missing_target_sense",
    } <= set(issues)
    asset = assets[5].model_copy(deep=True)
    asset.tokens[0].sense_ids = ["missing"]
    assert "unknown_token_reference" in validate_asset(asset, entries)


def approved_review(asset):
    return ReviewRecord(
        "review-1",
        asset.id,
        asset.version,
        asset.checksum,
        "human-1",
        "qualified_human",
        "approve",
        True,
        True,
        True,
        True,
        True,
        "Reviewed by a qualified human in a test fixture only.",
    )


def test_publication_role_and_qualified_human_gate():
    entries, assets = load_demo()
    asset = assets[5].model_copy(update={"status": "draft", "demo": False}, deep=True)
    asset.tokens.append(Token(id="all-text-annotation", span=utf16_span(asset.text, 0, len(asset.text))))
    asset.checksum = asset_checksum(asset)
    with pytest.raises(PermissionError):
        transition(asset, "validate", "intruder", set(), validation_errors=[])
    with pytest.raises(ValueError):
        transition(asset, "validate", "editor", {"editor"})
    asset, audit = transition(
        asset, "validate", "editor", {"editor"}, validation_errors=validate_asset(asset, entries)
    )
    assert audit["before"] == "draft" and asset.status == "validated"
    human = approved_review(asset)
    automated = replace(human, reviewer_kind="automated")
    with pytest.raises(ValueError):
        transition(asset, "review", "human-1", {"reviewer"}, review=automated)
    with pytest.raises(PermissionError):
        transition(asset, "review", "human-1", {"reviewer"}, review=human)
    reviewed, _ = transition(asset, "review", "human-1", {"reviewer", "mandarin_reviewer"}, review=human)
    published, _ = transition(
        reviewed, "publish", "publisher", {"publisher"}, review=human, validation_errors=[]
    )
    assert published.status == "published" and asset.status == "validated"
    stale = replace(human, version=human.version + 1)
    with pytest.raises(ValueError):
        transition(reviewed, "publish", "publisher", {"publisher"}, review=stale, validation_errors=[])
    with pytest.raises(ValueError):
        transition(published, "validate", "editor", {"editor"}, validation_errors=[])
    withdrawn, audit = transition(
        published, "quarantine", "support", {"support"}, reason="Defective answer key"
    )
    assert withdrawn.status == "withdrawn" and published.status == "published"
    assert audit["reason"] == "Defective answer key"


def test_demo_cannot_be_published_by_production_pipeline():
    _, assets = load_demo()
    asset = assets[5].model_copy(update={"status": "reviewed"})
    with pytest.raises(ValueError):
        transition(
            asset, "publish", "publisher", {"publisher"}, review=approved_review(asset), validation_errors=[]
        )


def test_generation_requires_approved_job_and_cannot_publish():
    entries, assets = load_demo()
    asset = assets[5].model_copy(update={"status": "draft"})
    brief = GenerationBrief(
        id="brief",
        version=1,
        sense_id=asset.sense_id,
        usage_pattern_id=asset.usage_pattern_id,
        skill=asset.skill,
        scenario="original",
        allowed_lexeme_ids=["demo-like"],
        prerequisite_ids=[],
        max_characters=100,
        approved_job_id="job",
        source_license="project-development-only",
    )

    class Generator:
        def generate(self, brief):
            return asset.model_dump(mode="json")

    with pytest.raises(PermissionError):
        generate_candidate(brief, Generator(), entries, approved_jobs=set())
    candidate, issues = generate_candidate(brief, Generator(), entries, approved_jobs={"job"})
    assert candidate.status == "draft" and issues == []
    asset.status = "published"
    with pytest.raises(ValueError):
        generate_candidate(brief, Generator(), entries, approved_jobs={"job"})


def test_second_language_adapter_no_hsk_or_whitespace_assumption():
    entry = Lexeme(
        id="rtl",
        language="x-rtl-fixture",
        form="אב",
        alternate_forms=["אבג"],
        senses=[Sense(id="sense", meaning="structural", usage_patterns=[])],
        provenance={"source": "fixture", "license": "test"},
    )
    pack = StructuralRTLReader()
    assert pack.direction == "rtl" and len(pack.candidates("אבג", [entry])) == 2
    assert not entry.classifications and not entry.pronunciations


def test_review_rejects_truthy_strings_and_unknown_enums():
    _, assets = load_demo()
    review = approved_review(assets[5])
    with pytest.raises(ValueError):
        replace(review, naturalness="false")
    with pytest.raises(ValueError):
        replace(review, decision="anything")
    with pytest.raises(ValueError):
        replace(review, reviewer_kind="subagent")
    with pytest.raises(ValueError):
        replace(review, version=True)


def test_source_metadata_requires_specific_edition_and_reviewed_rights():
    from content.sources import CurriculumImport, FrequencyDataset, ProficiencyFramework

    entries, _ = load_demo()
    frequency = FrequencyDataset(
        id="demo-order",
        version="1",
        source_url="urn:fixture",
        license_id="project-development-only",
        license_url="urn:license",
        attribution="test fixture",
        redistribution_permitted=False,
        corpus_domain="synthetic",
        observation_period="none",
        normalization="identity",
        tokenizer_version="structural-v1",
        measure="ordinal",
        blend_method="none",
    )
    framework = ProficiencyFramework(
        id="hsk-demo",
        version="1",
        source_url="urn:fixture",
        license_id="project-development-only",
        license_url="urn:license",
        attribution="test fixture",
        redistribution_permitted=False,
        framework="HSK",
        edition="unmapped-demo",
        levels=[],
        source_kind="unmapped",
    )
    assert CurriculumImport(entries=entries, frequency_datasets=[frequency], frameworks=[framework])
    with pytest.raises(ValueError):
        CurriculumImport(entries=entries)
    with pytest.raises(ValueError):
        CurriculumImport(
            entries=entries, frequency_datasets=[frequency], frameworks=[framework], production=True
        )


def test_unannotated_words_cannot_inflate_familiarity():
    from content.validation import familiar_token_ratio

    entries, assets = load_demo()
    asset = assets[5].model_copy(update={"demo": False}, deep=True)
    asset.checksum = asset_checksum(asset)
    assert "incomplete_token_annotations" in validate_asset(asset, entries)
    assert familiar_token_ratio(asset, {"demo-like-sense"}) == (0.0, {"[unannotated text]"})


def test_localized_demo_questions_preserve_answer_positions_and_versioning():
    entries, assets = load_demo()
    receptive = [asset for asset in assets if asset.questions]
    assert len(receptive) == 10
    for asset in receptive:
        assert asset.version == 2 and asset.id.endswith("-v2")
        for question in asset.questions:
            assert question.base_language == "en" and "zh" in question.localized_versions
            assert len(question.localized_versions["zh"].options) == len(question.options)
            assert question.answer == 0
    candidate = receptive[0].model_copy(update={"demo": False}, deep=True)
    candidate.questions[0].localized_versions = {}
    assert "missing_required_question_localization" in validate_asset(candidate, entries, require_audio=False)
    old_checksum = candidate.checksum
    candidate.questions[1].localized_versions["zh"].prompt += "test-change"
    assert asset_checksum(candidate) != old_checksum


def test_source_manifests_reject_blank_rights_and_duplicate_versions():
    from content.sources import SourceRecord, CurriculumImport, FrequencyDataset

    with pytest.raises(ValueError):
        SourceRecord(
            id="source",
            version="1",
            source_url="urn:test",
            license_id=" ",
            license_url="urn:license",
            attribution="test",
            redistribution_permitted=True,
        )
    with pytest.raises(ValueError):
        SourceRecord(
            id="source",
            version="1",
            source_url="urn:test",
            license_id="test",
            license_url="urn:license",
            attribution="test",
            redistribution_permitted="yes",
        )
    entries, _ = load_demo()
    entry = entries[0].model_copy(update={"classifications": []})
    source = FrequencyDataset(
        id="demo-order",
        version="1",
        source_url="urn:test",
        license_id="project-development-only",
        license_url="urn:license",
        attribution="test",
        redistribution_permitted=False,
        corpus_domain="synthetic",
        observation_period="none",
        normalization="none",
        tokenizer_version="1",
        measure="ordinal",
        blend_method="none",
    )
    with pytest.raises(ValueError):
        CurriculumImport(entries=[entry], frequency_datasets=[source, source])
    source.license_id = "different-license"
    with pytest.raises(ValueError):
        CurriculumImport(entries=[entry], frequency_datasets=[source])


def test_editorial_asset_cannot_republish_private_learner_audio():
    entries, assets = load_demo()
    asset = assets[0].model_copy(
        update={"audio_key": "learners/another-account/private-recording"}, deep=True
    )
    asset.checksum = asset_checksum(asset)
    issues = validate_asset(asset, entries, available_audio_keys=[asset.audio_key])
    assert "audio_missing" not in issues
    assert "invalid_audio_namespace" in issues
    asset.audio_key = "content/reviewed/clip.mp3"
    asset.checksum = asset_checksum(asset)
    assert "invalid_audio_namespace" not in validate_asset(
        asset, entries, available_audio_keys=[asset.audio_key]
    )
