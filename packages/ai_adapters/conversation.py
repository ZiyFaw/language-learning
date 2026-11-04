"""Serializable conversation transitions; storage and canonical learning commits stay in backend."""

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import unicodedata
from packages.contracts import TurnSubmit, Outcome
from .service import AIService
from .types import ConversationConflict, ProviderError

ASSESSABLE = {Outcome.correct, Outcome.incorrect, Outcome.absent, Outcome.assisted}


def _time(now: datetime) -> datetime:
    if now.tzinfo is None:
        raise ValueError("A timezone-aware clock is required")
    return now.astimezone(timezone.utc)


def _normalized(text: str) -> str:
    return "".join(unicodedata.normalize("NFKC", text).split()).casefold()


def utterance_fingerprint(text: str) -> str | None:
    normalized = _normalized(text)
    return hashlib.sha256(normalized.encode()).hexdigest() if normalized else None


def _elapsed(state: dict, now: datetime) -> float:
    since = state.get("active_since")
    return state.get("active_elapsed_seconds", 0) + (
        max(0, (now - datetime.fromisoformat(since)).total_seconds()) if since else 0
    )


def _pause_clock(state: dict, now: datetime):
    state["active_elapsed_seconds"] = _elapsed(state, now)
    state["active_since"] = None


def _sync_aliases(state: dict) -> dict:
    state["success_count"] = state["successes"]
    state["assessable_count"] = state["assessable"]
    if state["mode"] == "guided" and state["state"] in {"completed", "incomplete"}:
        from packages.learning import score_speaking

        result = score_speaking(
            [t["evidence"]["outcome"] for t in state["turns"] if t.get("evidence")], terminal=True
        )
        state["score"] = result.score.model_dump() if result.score else None
    else:
        state["score"] = None
    return state


class ConversationOrchestrator:
    def __init__(self, service: AIService):
        self.service = service

    async def start(
        self,
        context: dict,
        *,
        session_id: str,
        mode: str = "guided",
        now: datetime,
        duration_seconds: int = 480,
    ) -> dict:
        if mode not in {"guided", "free"}:
            raise ValueError("Unknown conversation mode")
        if mode == "guided" and not context.get("sense_id"):
            raise ValueError("Guided conversation needs an intended sense")
        context = deepcopy(context)
        context["mode"] = mode
        duration = min(480, duration_seconds) if mode == "guided" else min(1800, duration_seconds)
        if duration < 30:
            raise ValueError("Duration too short")
        tutor = await self.service.tutor(context, [])
        return _sync_aliases(
            {
                "id": session_id,
                "mode": mode,
                "sense_id": context.get("sense_id"),
                "revision": 0,
                "state": "active",
                "opportunity_id": f"{session_id}:1",
                "opportunity_sequence": 1,
                "prompt": tutor.text,
                "turns": [],
                "successes": 0,
                "assessable": 0,
                "goal_achieved": False,
                "terminal_reason": None,
                "started_at": _time(now).isoformat(),
                "active_since": _time(now).isoformat(),
                "last_observed_at": _time(now).isoformat(),
                "active_elapsed_seconds": 0,
                "duration_seconds": duration,
                "context": context,
                "feedback": "",
                "summary": {},
                "model_version": tutor.model_version,
                "last_error": None,
                "last_tutor_turn": tutor.model_dump(),
                "last_tutor_at": now.isoformat(),
                "payload_hashes": {},
                "closing_count": 0,
            }
        )

    async def submit(self, state: dict, turn: TurnSubmit, *, now: datetime) -> dict:
        result = deepcopy(state)
        now = _time(now)
        digest = hashlib.sha256(
            json.dumps({"text": turn.text, "audio_key": turn.audio_key}, sort_keys=True).encode()
        ).hexdigest()
        old = result["payload_hashes"].get(turn.opportunity_id)
        if old:
            if old != digest:
                raise ConversationConflict("Opportunity already committed with different content")
            return result
        if result["revision"] != turn.expected_revision:
            raise ConversationConflict("Stale conversation revision")
        if result["state"] != "active":
            raise ConversationConflict("Conversation is not active")
        if turn.opportunity_id != result["opportunity_id"]:
            raise ConversationConflict("Not the current opportunity")
        result["last_observed_at"] = now.isoformat()
        if _elapsed(result, now) >= result["duration_seconds"]:
            return self.end(result, now=now, reason="time_limit")
        normalized = _normalized(turn.text)
        fingerprint = utterance_fingerprint(turn.text)
        corrections = [
            t["evidence"].get("suggested_correction") for t in result["turns"] if t.get("evidence")
        ]
        corrections = [value for value in corrections if value]
        assisted = bool(normalized) and (
            any(_normalized(t.get("text", "")) == normalized for t in result["turns"])
            or any(_normalized(value) == normalized for value in corrections)
            or any(
                fingerprint in {t.get("utterance_fingerprint"), t.get("correction_fingerprint")}
                for t in result["turns"]
            )
        )
        try:
            if result["mode"] == "guided":
                evidence = await self.service.assess_speaking(
                    turn.opportunity_id,
                    turn.text,
                    result["sense_id"],
                    assisted,
                    sense_description=result["context"].get("sense_description", ""),
                    prompt=result["prompt"],
                    supplied_corrections=corrections,
                )
                outcome = evidence.outcome
                result["assessable"] += int(outcome in ASSESSABLE)
                result["successes"] += int(outcome == Outcome.correct)
                result["feedback"] = evidence.feedback
                evidence_data = evidence.model_dump(mode="json")
            else:
                outcome = None
                evidence_data = None
                result["feedback"] = ""
            result["turns"].append(
                {
                    "opportunity_id": turn.opportunity_id,
                    "text": turn.text,
                    "utterance_fingerprint": fingerprint,
                    "correction_fingerprint": utterance_fingerprint(
                        (evidence_data or {}).get("suggested_correction") or ""
                    ),
                    "evidence": evidence_data,
                    "at": now.isoformat(),
                }
            )
            result["payload_hashes"][turn.opportunity_id] = digest
            result["revision"] += 1
            result["last_error"] = None
            if result["mode"] == "free":
                # Persist the utterance even when optional feedback fails. Resume retries this observation,
                # rather than requiring another recording or adding a duplicate conversation turn.
                result["turns"][-1]["feedback_pending"] = True
                await self._observe_free_turn(result, result["turns"][-1])
            if result["mode"] == "guided" and result["successes"] >= 3:
                result["goal_achieved"] = True
                return self._close(result, "goal_achieved")
            if result["mode"] == "free" and len(result["turns"]) >= 100:
                return self._close(result, "turn_limit")
            if result["mode"] == "guided" and result["assessable"] >= 8:
                return self._close(result, "opportunity_limit")
            tutor = await self.service.tutor(result["context"], result["turns"])
            self._fresh_opportunity(result)
            result["prompt"] = tutor.text
            result["last_tutor_turn"] = tutor.model_dump()
            result["last_tutor_at"] = now.isoformat()
        except ProviderError as exc:
            # A validated turn remains committed if only subsequent tutoring fails.
            # An unvalidated turn creates no failure or payload hash and is retryable.
            if len(result["turns"]) == len(state["turns"]):
                result["revision"] += 1
            _pause_clock(result, now)
            result["state"] = "paused"
            result["last_error"] = exc.code
        return _sync_aliases(result)

    async def _observe_free_turn(self, result: dict, turn: dict):
        observation = await self.service.free_feedback(turn["text"], result["context"])
        turn["free_feedback"] = observation.model_dump(mode="json")
        turn["feedback_pending"] = False
        result["feedback"] = "\n".join(
            f"{correction.explanation} {correction.suggestion}" for correction in observation.corrections
        )

    @staticmethod
    def _fresh_opportunity(result: dict):
        # A failed provider call may still have an acknowledged HTTP operation receipt. A fresh
        # prompt must get a new ID even if no response was assessable, so native idempotency keys
        # cannot accidentally replay that old paused response forever.
        sequence = result.get("opportunity_sequence", int(result["opportunity_id"].rsplit(":", 1)[-1]))
        result["opportunity_sequence"] = sequence + 1
        result["opportunity_id"] = f"{result['id']}:{sequence + 1}"

    def _close(self, result: dict, reason: str) -> dict:
        if result["state"] in {"completed", "incomplete"}:
            return result
        result["state"] = "completed" if result["goal_achieved"] or result["mode"] == "free" else "incomplete"
        result["terminal_reason"] = reason
        result["closing_count"] += 1
        result["prompt"] = "Practice finished. Your independent work has been saved."
        observations = [
            {"opportunity_id": turn["opportunity_id"], **observation}
            for turn in result["turns"]
            for observation in (turn.get("free_feedback") or {}).get("practiced_senses", [])
        ]
        observations.extend(
            {
                "opportunity_id": turn["opportunity_id"],
                "sense_id": sense_id,
                "evidence_retention_expired": True,
            }
            for turn in result["turns"]
            for sense_id in turn.get("retained_sense_ids", [])
        )
        corrections = [
            f"{correction['explanation']} {correction['suggestion']}"
            for turn in result["turns"]
            for correction in (turn.get("free_feedback") or {}).get("corrections", [])
        ]
        if result["mode"] == "guided":
            corrections = [
                turn["evidence"]["feedback"]
                for turn in result["turns"]
                if turn.get("evidence") and turn["evidence"]["outcome"] in {"incorrect", "absent", "assisted"}
            ]
        result["summary"] = {
            "sense_ids": list(dict.fromkeys(observation["sense_id"] for observation in observations))
            if result["mode"] == "free"
            else list(
                dict.fromkeys(
                    turn["evidence"]["sense_id"] for turn in result["turns"] if turn.get("evidence")
                )
            ),
            "turn_count": len(result["turns"]),
            "formal_assessment": result["mode"] == "guided",
            "corrections": list(dict.fromkeys(corrections)),
            "observations": observations,
            "feedback_pending": any(turn.get("feedback_pending") for turn in result["turns"]),
        }
        return _sync_aliases(result)

    def end(self, state: dict, *, now: datetime, pause: bool = False, reason: str = "voluntary_end") -> dict:
        _time(now)
        result = deepcopy(state)
        if result["state"] in {"completed", "incomplete"}:
            return result
        result["revision"] += 1
        if (
            reason == "time_limit"
            and result["mode"] == "guided"
            and result["assessable"] == 0
            and result["turns"]
            and all(
                turn.get("evidence", {}).get("outcome") in {"uncertain", "invalid_prompt"}
                for turn in result["turns"]
            )
        ):
            # An unusable sitting is a technical interruption, not a failed vocabulary assessment.
            # Explicit resume begins a fresh active-time budget; voluntary end still keeps its
            # documented incomplete result. Retain excluded turns for an auditable explanation.
            result["technical_elapsed_seconds"] = result.get("technical_elapsed_seconds", 0) + _elapsed(
                result, now
            )
            result["active_elapsed_seconds"] = 0
            result["active_since"] = None
            result["state"] = "paused"
            result["terminal_reason"] = None
            result["last_error"] = "assessment_unavailable"
            return _sync_aliases(result)
        if pause:
            _pause_clock(result, now)
            result["state"] = "paused"
            result["terminal_reason"] = None
            return _sync_aliases(result)
        return self._close(result, reason)

    def recover(self, state: dict, *, now: datetime) -> dict:
        """Pause a restored client after interruption, excluding unobserved absence."""
        now = _time(now)
        result = deepcopy(state)
        if result["state"] != "active":
            return result
        fallback = (result.get("turns") or [{}])[-1].get("at", result["started_at"])
        observed = datetime.fromisoformat(result.get("last_observed_at", fallback))
        if observed > now:
            raise ConversationConflict("Recovery predates acknowledged activity")
        _pause_clock(result, observed)
        result["state"] = "paused"
        result["terminal_reason"] = None
        result["last_error"] = "client_interrupted"
        result["revision"] += 1
        return _sync_aliases(result)

    async def resume(self, state: dict, *, now: datetime) -> dict:
        _time(now)
        result = deepcopy(state)
        if result["state"] != "paused":
            raise ConversationConflict("Only paused conversations resume")
        if _elapsed(result, now) >= result["duration_seconds"]:
            return self.end(result, now=now, reason="time_limit")
        if result["mode"] == "free":
            try:
                for turn in result["turns"]:
                    if turn.get("feedback_pending"):
                        await self._observe_free_turn(result, turn)
            except ProviderError as exc:
                result["last_error"] = exc.code
                result["revision"] += 1
                return _sync_aliases(result)
        tutor = await self.service.tutor(result["context"], result["turns"])
        self._fresh_opportunity(result)
        result.update(
            state="active",
            active_since=now.isoformat(),
            last_observed_at=now.isoformat(),
            last_error=None,
            prompt=tutor.text,
            last_tutor_turn=tutor.model_dump(),
            last_tutor_at=now.isoformat(),
            revision=result["revision"] + 1,
        )
        return _sync_aliases(result)
