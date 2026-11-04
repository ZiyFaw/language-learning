from itertools import combinations
import pytest
from pydantic import ValidationError
from packages.contracts import Cycle, Preferences, PreferencesUpdate, SKILLS


def test_all_scopes():
    assert Preferences().enabled_modules == list(SKILLS)
    for n in range(1, 5):
        for scope in combinations(SKILLS, n):
            c = Cycle(id="c", sense_id="s", required_modules=scope, preference_revision=0)
            assert c.required_modules == scope
            with pytest.raises(ValidationError):
                c.required_modules = ()
    with pytest.raises(ValidationError):
        Cycle(id="c", sense_id="s", required_modules=(), preference_revision=0)
    assert Preferences(enabled_modules=[]).enabled_modules == []


def test_omission_and_empty_distinct():
    assert "enabled_modules" not in PreferencesUpdate(expected_revision=0).model_fields_set
    assert PreferencesUpdate(expected_revision=0, enabled_modules=[]).enabled_modules == []


def test_wire_rejects_ambiguous_updates_and_unusable_keys():
    from packages.contracts import Question, Span, SyncOperation
    from datetime import datetime

    with pytest.raises(ValidationError):
        Preferences(timezone="invented")
    with pytest.raises(ValidationError):
        PreferencesUpdate(expected_revision=0, enabled_modules=None)
    with pytest.raises(ValidationError):
        PreferencesUpdate(expected_revision=0, enabled_modules=["reading", "reading"])
    with pytest.raises(ValidationError):
        Question(id="q", prompt="?", options=["a", "b"], answer=2, evidence=Span(start=0, end=1, text="a"))
    with pytest.raises(ValidationError):
        SyncOperation(id="x", device_id="d", kind="x", payload={}, client_time=datetime(2026, 1, 1))


def test_assessment_provenance_additions_preserve_legacy_decoding():
    from packages.contracts import SpeakingEvidence, WritingEvidence

    legacy = SpeakingEvidence.model_validate({"opportunity_id": "o", "sense_id": "s", "outcome": "correct"})
    assert legacy.prompt_version is None and legacy.pipeline_version is None
    current = legacy.model_copy(
        update={"prompt_version": "historical-prompt", "pipeline_version": "historical-pipeline"}
    )
    assert SpeakingEvidence.model_validate_json(current.model_dump_json()) == current
    writing = WritingEvidence(
        submission_id="w", content_score=2, usage_score=2, feedback="", model_version="old"
    )
    assert writing.prompt_version == "assessment-v1" and writing.pipeline_version is None
