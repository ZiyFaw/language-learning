import pytest
from packages.contracts import Outcome, SpeakingEvidence, WritingEvidence
from packages.learning.diagnostic import DiagnosticContext, estimate_starting_knowledge


def context(**kwargs):
    return DiagnosticContext(sense_id="observed-sense", family_id="observed-family", **kwargs)


def test_diagnostic_uses_observed_target_and_enabled_scope_only():
    result = estimate_starting_knowledge(
        {"reading": {"correct": 3, "total": 3}, "listening": {"correct": 3, "total": 3}},
        ["reading"],
        "returning",
        contexts={"reading": context()},
    )
    assert result.tentative_known_objectives == ("observed-sense:reading",)
    assert result.starting_difficulty == "standard_foundation"
    assert len(result.skill_estimates) == 1 and result.skill_estimates[0].confidence == "tentative"
    assert "reading:single_context_sample" in result.uncertainty
    assert not result.mastery_granted and not result.allows_frequency_skip


def test_returning_self_report_is_weak_prior_without_credit():
    result = estimate_starting_knowledge({}, ["reading"], "returning")
    assert result.recommendation == "confirm_returning_knowledge"
    assert result.starting_difficulty == "scaffolded_foundation" and not result.tentative_known_objectives
    assert result.skill_estimates[0].state == "unassessed"


def test_failure_suggests_prerequisite_review_not_mastery():
    result = estimate_starting_knowledge(
        {"reading": {"correct": 1, "total": 3}},
        ["reading"],
        contexts={"reading": context(prerequisite_ids=("reason-clause",))},
    )
    assert result.recommendation == "begin_with_targeted_foundation"
    assert result.prerequisite_recommendations == ("reason-clause",)
    assert not result.tentative_known_prerequisites


def test_incidental_prerequisites_are_not_declared_known():
    result = estimate_starting_knowledge(
        {"reading": {"correct": 3, "total": 3}},
        ["reading"],
        contexts={
            "reading": context(prerequisite_ids=("incidental",), tested_prerequisite_ids=("explicit",))
        },
    )
    assert result.tentative_known_prerequisites == ("explicit",)


def test_unattributed_assisted_and_uncertain_responses_have_no_credit():
    for response, contexts in [
        ({"correct": 3, "total": 3}, {}),
        ({"correct": 3, "total": 3, "assisted": True}, {"reading": context()}),
    ]:
        result = estimate_starting_knowledge({"reading": response}, ["reading"], contexts=contexts)
        assert not result.tentative_known_objectives and result.skill_estimates[0].score is None
    speaking = SpeakingEvidence(opportunity_id="o", sense_id="observed-sense", outcome=Outcome.uncertain)
    result = estimate_starting_knowledge(
        {"speaking": speaking.model_dump(mode="json")}, ["speaking"], contexts={"speaking": context()}
    )
    assert result.skill_estimates[0].state == "uncertain"


def test_productive_dimensions_and_one_speaking_opportunity_remain_tentative():
    writing = WritingEvidence(
        submission_id="w", content_score=2, usage_score=0, feedback="structural", model_version="mock"
    )
    speaking = SpeakingEvidence(opportunity_id="o", sense_id="observed-sense", outcome=Outcome.correct)
    result = estimate_starting_knowledge(
        {"writing": writing.model_dump(mode="json"), "speaking": speaking.model_dump(mode="json")},
        ["speaking", "writing"],
        contexts={"speaking": context(), "writing": context(prerequisite_ids=("target-construction",))},
    )
    assert result.starting_difficulty == "scaffolded_foundation"
    assert result.tentative_known_objectives == ("observed-sense:speaking",)
    assert result.prerequisite_recommendations == ("target-construction",)
    assert not result.mastery_granted


def test_start_from_zero_and_empty_selection_do_not_reuse_observations():
    for scope, zero in [([], False), (["reading"], True)]:
        result = estimate_starting_knowledge(
            {"reading": {"correct": 3, "total": 3}},
            scope,
            contexts={"reading": context()},
            start_from_zero=zero,
        )
        assert not result.tentative_known_objectives
        assert result.starting_difficulty == "scaffolded_foundation"


def test_bad_components_fail_closed_and_result_serializes():
    for score in ({"correct": 4, "total": 3}, {"correct": True, "total": 3}, {"correct": 0, "total": 0}):
        with pytest.raises(ValueError):
            estimate_starting_knowledge({"reading": score}, ["reading"], contexts={"reading": context()})
    result = estimate_starting_knowledge({}, ["reading"])
    assert type(result).model_validate_json(result.model_dump_json()) == result
