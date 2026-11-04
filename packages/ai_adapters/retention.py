"""Expire conversation text without rewriting immutable learning evidence."""

from copy import deepcopy
from datetime import datetime

from .conversation import _elapsed, _sync_aliases, utterance_fingerprint


def redact_conversation(state: dict, cutoff: datetime) -> dict:
    """Raw-text retention follows each turn, including a resumed old conversation.

    Fingerprints are derived learner data, not anonymized data; account deletion still erases
    them. Their sole purpose is preventing copied/repeated utterances from regaining credit.
    """
    result = deepcopy(state)
    expired_ids = set()
    for turn in result.get("turns", []):
        when = datetime.fromisoformat(turn.get("at", result["started_at"]))
        if when >= cutoff:
            continue
        expired_ids.add(turn["opportunity_id"])
        evidence = turn.get("evidence")
        turn["utterance_fingerprint"] = turn.get("utterance_fingerprint") or utterance_fingerprint(
            turn.get("text", "")
        )
        turn["correction_fingerprint"] = turn.get("correction_fingerprint") or utterance_fingerprint(
            (evidence or {}).get("suggested_correction") or ""
        )
        turn["text"] = ""
        turn["text_retention_expired"] = True
        if evidence:
            turn["evidence"] = {
                key: value
                for key, value in evidence.items()
                if key
                in {
                    "opportunity_id",
                    "sense_id",
                    "outcome",
                    "rubric_version",
                    "model_version",
                    "prompt_version",
                    "pipeline_version",
                }
            } | {"evidence": [], "feedback": "", "suggested_correction": None, "uncertainty_reason": None}
        feedback = turn.pop("free_feedback", None)
        if feedback:
            turn["retained_sense_ids"] = [item["sense_id"] for item in feedback.get("practiced_senses", [])]
        if turn.get("feedback_pending"):
            turn["feedback_pending"] = False
            turn["feedback_retention_expired"] = True
    # Static catalog/learning context is required for safe resumed tutoring and contains no
    # transcript. Drop arbitrary context additions and user-entered interests from old sessions.
    if datetime.fromisoformat(result["started_at"]) < cutoff:
        result["context"] = {
            key: value
            for key, value in result.get("context", {}).items()
            if key
            in {
                "mode",
                "sense_id",
                "sense_description",
                "sense_catalog",
                "allowed_vocabulary",
                "recent_senses",
                "recent_sense_ids",
                "weak_skills",
                "neglected_senses",
                "correction_intensity",
                "scaffolded",
                "support_terms_are_unassessed",
            }
        }
    tutor_at = datetime.fromisoformat(result.get("last_tutor_at", result["started_at"]))
    if tutor_at < cutoff:
        result["last_tutor_turn"] = {}
        result["prompt"] = ""
        if result["state"] == "active":
            fallback = (result.get("turns") or [{}])[-1].get("at", result["started_at"])
            observed = datetime.fromisoformat(result.get("last_observed_at", fallback))
            result["active_elapsed_seconds"] = _elapsed(result, observed)
            result["state"] = "paused"
            result["active_since"] = None
            result["last_error"] = "conversation_text_expired"
            result["revision"] += 1
    if result.get("turns") and result["turns"][-1]["opportunity_id"] in expired_ids:
        result["feedback"] = ""
    summary = result.get("summary") or {}
    if summary and expired_ids:
        summary["feedback_pending"] = any(turn.get("feedback_pending") for turn in result.get("turns", []))
        summary["feedback_retention_expired"] = any(
            turn.get("feedback_retention_expired") for turn in result.get("turns", [])
        )
        summary["corrections"] = [
            f"{correction['explanation']} {correction['suggestion']}"
            for turn in result.get("turns", [])
            for correction in (turn.get("free_feedback") or {}).get("corrections", [])
        ]
        if result["mode"] == "guided":
            summary["corrections"] = [
                turn["evidence"]["feedback"]
                for turn in result.get("turns", [])
                if turn.get("evidence")
                and turn["evidence"].get("feedback")
                and turn["evidence"]["outcome"] in {"incorrect", "absent", "assisted"}
            ]
        summary["observations"] = [
            {key: value for key, value in observation.items() if key != "evidence"}
            | {"evidence_retention_expired": True}
            if observation.get("opportunity_id") in expired_ids
            else observation
            for observation in summary.get("observations", [])
        ]
    result["summary"] = summary
    return _sync_aliases(result)
