"""Validate quoted UTF-16 evidence and tutor vocabulary before accepting provider output."""

import re
from collections.abc import Iterable
from packages.contracts import Span, SpeakingEvidence, WritingEvidence, Outcome, Validity
from .types import InvalidEvidence, FreeFeedback


def utf16_length(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


def evidence_span(text: str) -> Span:
    return Span(start=0, end=utf16_length(text), text=text)


def validate_spans(text: str, spans: Iterable[Span]) -> None:
    encoded = text.encode("utf-16-le")
    for span in spans:
        if span.end * 2 > len(encoded) or span.start >= span.end:
            raise InvalidEvidence("Evidence is outside submitted text")
        try:
            actual = encoded[span.start * 2 : span.end * 2].decode("utf-16-le")
        except UnicodeDecodeError as exc:
            raise InvalidEvidence("Evidence splits a Unicode surrogate") from exc
        if actual != span.text:
            raise InvalidEvidence("Evidence does not match submitted text")


def validate_writing(text: str, evidence: WritingEvidence, submission_id: str) -> WritingEvidence:
    if evidence.submission_id != submission_id:
        raise InvalidEvidence("Wrong submission reference")
    validate_spans(text, evidence.evidence)
    if (
        evidence.validity == Validity.unassisted
        and (evidence.content_score or evidence.usage_score)
        and not evidence.evidence
    ):
        raise InvalidEvidence("Positive writing evidence requires attributable spans")
    return evidence


def validate_speaking(
    text: str, evidence: SpeakingEvidence, opportunity_id: str, sense_id: str
) -> SpeakingEvidence:
    if evidence.opportunity_id != opportunity_id or evidence.sense_id != sense_id:
        raise InvalidEvidence("Wrong opportunity or sense reference")
    validate_spans(text, evidence.evidence)
    if evidence.outcome == Outcome.correct and not evidence.evidence:
        raise InvalidEvidence("Correct speaking requires attributable spans")
    return evidence


def validate_free_feedback(text: str, feedback: FreeFeedback, context: dict) -> FreeFeedback:
    """Ground informal observations in exact utterance spans and the provided catalog."""
    catalog = context.get("sense_catalog", {})
    seen = set()
    for observation in feedback.practiced_senses:
        sense = catalog.get(observation.sense_id)
        if not sense or observation.sense_id in seen:
            raise InvalidEvidence("Unrecognized or duplicate practiced sense")
        validate_spans(text, [observation.evidence])
        if not any(form and form in observation.evidence.text for form in sense.get("forms", [])):
            raise InvalidEvidence("Practiced sense is not present in its quoted evidence")
        seen.add(observation.sense_id)
    for correction in feedback.corrections:
        validate_spans(text, [correction.evidence])
    intensity = context.get("correction_intensity", "normal")
    if intensity not in {"none", "low", "normal", "high"}:
        raise InvalidEvidence("Unknown correction intensity")
    if intensity == "none":
        feedback.corrections = []
    elif intensity == "low":
        feedback.corrections = [c for c in feedback.corrections if c.severity == "meaning"][:1]
    elif intensity == "normal":
        feedback.corrections = feedback.corrections[:2]
    return feedback


def unfamiliar_terms(text: str, allowed: Iterable[str]) -> list[str]:
    """Longest-match lexical check; Chinese is not split by whitespace.

    All Han runs must be covered by approved terms. Latin words are checked whole.
    This is a conservative generation gate, not a new language analyzer or grader.
    """
    permitted = set(allowed)
    terms = sorted((w for w in permitted if w), key=len, reverse=True)
    unknown: list[str] = []
    for run in re.findall(r"[\u3400-\u9fff]+|[A-Za-z]+", text):
        if run.isascii():
            if run.lower() not in {x.lower() for x in terms}:
                unknown.append(run)
            continue
        position = 0
        while position < len(run):
            found = next((word for word in terms if run.startswith(word, position)), None)
            if found:
                position += len(found)
            else:
                unknown.append(run[position])
                position += 1
    return list(dict.fromkeys(unknown))
