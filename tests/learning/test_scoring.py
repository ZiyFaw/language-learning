from fractions import Fraction
from itertools import combinations
import pytest
from hypothesis import given, strategies as st
from packages.contracts import ModuleResult, Outcome, Preferences, Score, SKILLS, Skill, Validity
from packages.learning import (
    Classification,
    ComprehensionItem,
    DomainError,
    classify,
    finalize_cycle,
    new_cycle,
    rating_name,
    score_receptive,
    score_speaking,
    score_writing,
)


def result(skill, numerator=1, denominator=1, **kwargs):
    return ModuleResult(
        skill=skill, score=Score(numerator=numerator, denominator=denominator), terminal=True, **kwargs
    )


@pytest.mark.parametrize(
    "n,d,expected",
    [
        (49, 100, "short"),
        (1, 2, "medium"),
        (7, 10, "medium"),
        (71, 100, "long"),
        (996, 1000, "long"),
        (1, 1, "mastered"),
    ],
)
def test_exact_thresholds(n, d, expected):
    assert classify(Fraction(n, d)) == expected


@given(st.integers(1, 10000), st.integers(0, 10000))
def test_bounded_fraction_and_no_rounded_mastery(denominator, numerator):
    numerator = min(numerator, denominator)
    r = finalize_cycle([Skill.listening], {Skill.listening: result(Skill.listening, numerator, denominator)})
    assert 0 <= r.fraction <= 1
    assert bool(r.mastered_skills) == (numerator == denominator)


def test_all_sixteen_module_selections():
    for size in range(5):
        for scope in combinations(SKILLS, size):
            preferences = Preferences(enabled_modules=list(scope))
            cycle = new_cycle("c", "sense", preferences)
            scores = {s: result(s, i + 1, 5) for i, s in enumerate(SKILLS)}
            final = finalize_cycle(scope, scores)
            if not scope:
                assert cycle is None and final is None
                continue
            assert cycle.required_modules == scope
            assert final.score_scope == scope
            assert final.fraction == sum((Fraction(SKILLS.index(s) + 1, 5) for s in scope), Fraction()) / size
            assert all(s in scope for s in final.weak_skills)


def test_spec_vectors_and_selected_average():
    final = finalize_cycle(
        SKILLS,
        {
            Skill.listening: result(Skill.listening, 8, 9),
            Skill.reading: result(Skill.reading, 7, 9),
            Skill.speaking: result(Skill.speaking, 3, 5),
            Skill.writing: result(Skill.writing, 3, 4, writing_usage=1),
        },
    )
    assert final.fraction == Fraction(181, 240)
    assert round(final.percentage, 2) == 75.42
    selected = finalize_cycle(
        [Skill.listening, Skill.reading],
        {Skill.listening: result(Skill.listening), Skill.reading: result(Skill.reading, 4, 5)},
    )
    assert selected.percentage == 90


def test_required_pending_but_disabled_ignored():
    listening = result(Skill.listening)
    assert finalize_cycle(SKILLS, {Skill.listening: listening}) is None
    assert finalize_cycle([Skill.listening], {Skill.listening: listening}).mastered_skills == (
        Skill.listening,
    )
    uncertain = result(Skill.listening, validity=Validity.uncertain)
    assert finalize_cycle([Skill.listening], {Skill.listening: uncertain}) is None


def test_assisted_and_untested_perfect_cannot_master():
    for options in ({"validity": Validity.assisted}, {"target_tested": False}):
        final = finalize_cycle([Skill.writing], {Skill.writing: result(Skill.writing, **options)})
        assert final.percentage == 100 and not final.mastered_skills
        assert final.classification == Classification.long


def test_weak_writing_safeguard_does_not_change_aggregate():
    results = {s: result(s) for s in SKILLS}
    results[Skill.writing] = score_writing(2, 0)
    final = finalize_cycle(SKILLS, results)
    assert final.percentage == 87.5
    assert final.weak_skills == (Skill.writing,)
    assert rating_name(results[Skill.writing]) == "Again"


@pytest.mark.parametrize(
    "values,n,d",
    [
        ([Outcome.correct] * 3, 3, 3),
        ([Outcome.incorrect, Outcome.correct, Outcome.assisted, Outcome.correct, Outcome.correct], 3, 5),
        ([Outcome.correct] * 2, 2, 3),
        ([], 0, 3),
        ([Outcome.uncertain, Outcome.correct], 1, 3),
    ],
)
def test_speaking_vectors(values, n, d):
    score = score_speaking(values, terminal=True).score
    assert (score.numerator, score.denominator) == (n, d)
    assert score_speaking(values, terminal=False).score is None


def test_writing_levels_and_uncertainty():
    for content in range(3):
        for usage in range(3):
            assert score_writing(content, usage).score.numerator == content + usage
    for bad in (-1, 3, 1.2, True):
        with pytest.raises(DomainError):
            score_writing(bad, 1)
    assert score_writing(2, 2, Validity.uncertain).score is None


def test_receptive_three_items_nine_answers():
    items = [
        ComprehensionItem(id=str(i), slot=i, family_id=str(i), submitted=True, answers=(True, True, i != 2))
        for i in range(3)
    ]
    result = score_receptive(Skill.listening, items)
    assert result.score.numerator == 8 and result.score.denominator == 9
    assert not score_receptive(Skill.reading, items[:2]).terminal
    assert score_receptive(Skill.reading, items + [items[0]]) == result.model_copy(
        update={"skill": Skill.reading}
    )
    assisted = items[2].model_copy(update={"validity": Validity.assisted})
    assert not score_receptive(Skill.listening, items[:2] + [assisted]).terminal
    duplicate_family = items[2].model_copy(update={"family_id": "0"})
    with pytest.raises(DomainError):
        score_receptive(Skill.listening, items[:2] + [duplicate_family])
