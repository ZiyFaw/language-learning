"""Application operations. Every mutation runs under a learner lock in one transaction."""

import json
from datetime import datetime, timedelta
from fastapi import HTTPException
from sqlalchemy import select
from packages.contracts.models import (
    AnswerSubmit,
    Asset,
    AttemptCreate,
    AttemptActivate,
    ConversationCreate,
    CycleCreate,
    Lexeme,
    ModuleResult,
    Outcome,
    Preferences,
    PreferencesUpdate,
    QueueAdd,
    RevisionAction,
    Skill,
    TurnSubmit,
    WritingCreate,
)
from services.api.app.db import (
    AssessmentRow,
    AssetRow,
    AttemptRow,
    Consent,
    ConversationRow,
    CycleRow,
    DiagnosticRow,
    ExposureRow,
    IntroductionRow,
    JobRow,
    LexemeRow,
    MediaRow,
    OpportunityRow,
    Profile,
    PreferenceSnapshot,
    ProgressRow,
    QueueRow,
    ReportRow,
    ReviewRow,
    SenseRow,
    WritingRow,
    now,
    uid,
)


def fail(code, status=409):
    raise HTTPException(status, code)


def jsonable(value):
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    if hasattr(value, "__dataclass_fields__"):
        from dataclasses import asdict

        return json.loads(
            json.dumps(asdict(value), default=lambda x: x.isoformat() if isinstance(x, datetime) else str(x))
        )
    return json.loads(
        json.dumps(value, default=lambda x: x.isoformat() if isinstance(x, datetime) else str(x))
    )


def revision(row, expected):
    if row.revision != expected:
        fail("revision_conflict")


def owned(session, cls, key, actor):
    row = session.get(cls, key)
    if row is None or row.account_id != actor.id:
        fail("not_found", 404)
    return row


def prefs(session, actor, language="zh-Hans"):
    row = session.get(Profile, (actor.id, language))
    if row is None:
        p = Preferences(language=language)
        row = Profile(
            account_id=actor.id, language=language, preferences=p.model_dump(mode="json"), revision=0
        )
        session.add(row)
        session.flush()
        session.add(
            PreferenceSnapshot(
                account_id=actor.id, language=language, revision=0, preferences=row.preferences
            )
        )
    return row


def asset_model(row):
    return Asset.model_validate(row.payload | {"status": row.status})


def all_assets(session):
    return [asset_model(r) for r in session.scalars(select(AssetRow)).all()]


def lexemes(session):
    return [Lexeme.model_validate(r.attributes) for r in session.scalars(select(LexemeRow)).all()]


def content_allowed(row, settings):
    return row.status == "published" or (settings.demo_content and row.demo and row.status != "withdrawn")


def selection_context(session, account_id):
    rows = session.scalars(select(ProgressRow).where(ProgressRow.account_id == account_id)).all()
    known = {
        skill: {row.sense_id for row in rows if row.skill == skill and row.state.get("status") == "mastered"}
        for skill in Skill
    }
    exposures = session.scalars(select(ExposureRow).where(ExposureRow.account_id == account_id)).all()
    prerequisites = {event.sense_id for event in exposures if event.kind == "introduction"}
    prerequisites |= {row.sense_id for row in rows if row.state.get("status") == "mastered"}
    latest = {}
    for event in exposures:
        if event.kind in {"consumed", "introduction"}:
            latest[event.sense_id] = max(latest.get(event.sense_id, event.at), event.at)
    neglected = {
        row.sense_id
        for row in rows
        if row.state.get("status") == "mastered"
        and now() - latest.get(row.sense_id, datetime.fromisoformat(row.state["mastered_at"]))
        >= timedelta(days=7)
    }
    return known, prerequisites, neglected


def eligible_assets(session, account_id, sense_id, skill, settings, *, seen_families=(), limit=1000):
    from content.selection import select_assets

    known, prerequisites, neglected = selection_context(session, account_id)
    assets = all_assets(session)
    profile = session.get(Profile, (account_id, "zh-Hans"))
    language = profile.preferences["question_language"] if profile else "en"
    assets = [
        asset
        for asset in assets
        if all(
            language == question.base_language or language in question.localized_versions
            for question in asset.questions
        )
    ]
    entries = lexemes(session)
    ranks = {
        sense.id: min((frequency.rank for frequency in entry.frequency), default=10**12)
        for entry in entries
        for sense in entry.senses
    }
    target_rank = ranks.get(sense_id, 10**12)
    assets = [
        asset
        for asset in assets
        if asset.provenance.get("scaffolded") == "true"
        or all(ranks.get(support, 10**12) <= target_rank for support in asset.support_sense_ids)
    ]
    selected = select_assets(
        assets,
        sense_id,
        skill,
        seen_families=seen_families,
        allow_demo=settings.demo_content,
        limit=len(assets),
        known_senses=known.get(Skill(skill), set()),
        prerequisites=prerequisites,
        maintenance_senses=neglected,
    )
    diagnostic = session.scalar(
        select(DiagnosticRow)
        .where(DiagnosticRow.account_id == account_id)
        .order_by(DiagnosticRow.at.desc())
        .limit(1)
    )
    objective = session.get(ProgressRow, (account_id, sense_id, skill))
    intervention = bool(objective and objective.state.get("intervention_recommended"))
    estimate = None
    if diagnostic:
        estimates = diagnostic.evidence.get("recommendation", {}).get("skill_estimates", [])
        estimate = next((value for value in estimates if value["skill"] == skill), None)
    if intervention or estimate:
        scaffolded = intervention or estimate["recommended_difficulty"] == "scaffolded_foundation"
        selected.sort(
            key=lambda asset: (
                (asset.provenance.get("scaffolded") == "true") != scaffolded,
                -len(neglected & set(asset.support_sense_ids)),
            )
        )
    return selected[:limit]


def diagnostic_recommendation(session, row):
    from packages.learning import DiagnosticContext, estimate_starting_knowledge

    contexts = {}
    for asset_id in row.evidence["asset_ids"]:
        asset = asset_model(session.get(AssetRow, asset_id))
        contexts[asset.skill] = DiagnosticContext(
            sense_id=asset.sense_id,
            family_id=asset.family_id,
            prerequisite_ids=tuple(asset.prerequisite_ids),
            target_tested=True,
        )
    return estimate_starting_knowledge(
        row.evidence["responses"],
        row.scope,
        row.evidence["self_report"],
        contexts=contexts,
        start_from_zero=row.evidence.get("start_from_zero", False),
    ).model_dump(mode="json")


def cycle_view(session, row, settings=None):
    assessments = latest_assessments(session, row.id)
    assets = []
    attempts = session.scalars(select(AttemptRow).where(AttemptRow.cycle_id == row.id)).all()
    seen = {session.get(AssetRow, attempt.asset_id).family_id for attempt in attempts}
    if settings:
        for skill in row.required_modules:
            assets.extend(eligible_assets(session, row.account_id, row.sense_id, skill, settings))
    else:
        assets = [
            asset_model(asset)
            for asset in session.scalars(
                select(AssetRow).where(AssetRow.sense_id == row.sense_id, AssetRow.status == "published")
            )
        ]
    # Historical versions remain available for restoring committed or pending attempts.
    historic = {
        attempt.asset_id: asset_model(session.get(AssetRow, attempt.asset_id)) for attempt in attempts
    }
    all_versions = {asset.id: asset for asset in assets} | historic
    intro = session.get(IntroductionRow, row.introduction_id) if row.introduction_id else None
    introduction = (
        None
        if not intro
        else {
            "id": intro.id,
            "version": intro.version,
            "example": intro.example,
            "pronunciation_audio_key": intro.pronunciation_audio_key,
            "checksum": intro.checksum,
            "demo": intro.demo,
            "provenance": intro.provenance,
            "status": intro.status,
        }
    )
    return {
        "id": row.id,
        "sense_id": row.sense_id,
        "introduction": introduction,
        "required_modules": row.required_modules,
        "preference_revision": row.preference_revision,
        "policy_version": row.policy_version,
        "revision": row.revision,
        "state": row.state,
        "results": [r.result for r in assessments],
        "result": row.result,
        "assets": [asset.model_dump(mode="json") for asset in all_versions.values()],
        "eligible_assets": [asset.model_dump(mode="json") for asset in assets if asset.family_id not in seen],
        "seen_family_ids": sorted(seen),
    }


def localize_questions(asset, language):
    localized = []
    for question in asset.questions:
        if language == question.base_language:
            localized.append(question.model_dump(mode="json"))
            continue
        version = question.localized_versions.get(language)
        if version is None:
            fail("question_language_unavailable", 422)
        localized.append(
            question.model_dump(mode="json")
            | {
                "prompt": version.prompt,
                "options": version.options,
                "base_language": language,
                "localized_versions": {},
            }
        )
    return localized


def attempt_view(row):
    return {
        "id": row.id,
        "cycle_id": row.cycle_id,
        "skill": row.skill,
        "asset_id": row.asset_id,
        "slot": row.slot,
        "revision": row.revision,
        "state": row.state,
        "assisted": row.assisted,
        "canonical": row.canonical,
        "question_language": row.question_language,
        "questions": row.questions,
        "replay_count": row.replay_count,
        "playback_speed": row.playback_speed,
        "answers": row.answers,
        "score": None if row.numerator is None else {"numerator": row.numerator, "denominator": 3},
    }


def latest_assessments(session, cycle_id):
    rows = session.scalars(
        select(AssessmentRow).where(AssessmentRow.cycle_id == cycle_id).order_by(AssessmentRow.revision)
    ).all()
    return list({r.skill: r for r in rows}.values())


def record_module(session, cycle, result, evidence=None, correction=False):
    current = next((a for a in latest_assessments(session, cycle.id) if a.skill == result.skill), None)
    if current and not correction:
        return current
    row = AssessmentRow(
        account_id=cycle.account_id,
        cycle_id=cycle.id,
        skill=result.skill,
        revision=0 if current is None else current.revision + 1,
        result=result.model_dump(mode="json"),
        evidence=evidence or {},
    )
    session.add(row)
    session.flush()
    return row


def finalize(session, cycle, occurred_at=None):
    from packages.learning import finalize_cycle

    rows = latest_assessments(session, cycle.id)
    result = finalize_cycle(
        tuple(Skill(s) for s in cycle.required_modules),
        {Skill(r.skill): ModuleResult.model_validate(r.result) for r in rows},
    )
    cycle.result = jsonable(result) if result is not None else None
    cycle.state = "completed" if result is not None else "pending"
    cycle.revision += 1
    if not rows:
        return
    if result is None and not session.scalar(
        select(ReviewRow).where(ReviewRow.cycle_id == cycle.id).limit(1)
    ):
        return
    for row in rows:
        histories = session.scalars(
            select(ReviewRow).where(ReviewRow.cycle_id == cycle.id, ReviewRow.skill == row.skill)
        ).all()
        previous = max(histories, key=lambda event: event.observation.get("revision", 1), default=None)
        stamp = now()
        attempts = session.scalars(
            select(AttemptRow).where(
                AttemptRow.cycle_id == cycle.id, AttemptRow.skill == row.skill, AttemptRow.canonical.is_(True)
            )
        ).all()
        family = session.get(AssetRow, attempts[0].asset_id).family_id if attempts else cycle.id
        prior = session.scalar(
            select(ReviewRow)
            .where(
                ReviewRow.account_id == cycle.account_id,
                ReviewRow.sense_id == cycle.sense_id,
                ReviewRow.skill == row.skill,
                ReviewRow.cycle_id != cycle.id,
            )
            .limit(1)
        )
        current = {
            "result": row.result,
            "classification": cycle.result["classification"] if cycle.result else "long",
            "policy_version": cycle.policy_version,
            "mastery_qualified": bool(cycle.result and row.skill in cycle.result["mastered_skills"]),
            "context_family_id": family,
            "initial_cycle": previous.observation.get("initial_cycle", False) if previous else prior is None,
        }
        if previous and all(previous.observation.get(key) == value for key, value in current.items()):
            continue
        rev = previous.observation["revision"] + 1 if previous else 1
        data = current | {
            "received_at": stamp.isoformat(),
            "revision": rev,
            "supersedes_id": previous.id if previous else None,
        }
        event = ReviewRow(
            id=f"{cycle.id}:{row.skill}:{rev}",
            account_id=cycle.account_id,
            cycle_id=cycle.id,
            sense_id=cycle.sense_id,
            skill=row.skill,
            assessment_id=row.id,
            observation=data,
            at=previous.at if previous else (occurred_at or stamp),
        )
        session.add(event)
        session.flush()
        replay_progress(session, cycle.account_id, cycle.sense_id, row.skill)


def replay_progress(session, account_id, sense_id, skill):
    from packages.learning import replay_review_events, ReviewObservation

    rows = session.scalars(
        select(ReviewRow)
        .where(ReviewRow.account_id == account_id, ReviewRow.sense_id == sense_id, ReviewRow.skill == skill)
        .order_by(ReviewRow.at, ReviewRow.id)
    ).all()
    observations = []
    for row in rows:
        data = row.observation
        common = dict(
            id=row.id,
            episode_id=f"{row.cycle_id}:{skill}" if row.cycle_id else row.id,
            learner_id=account_id,
            sense_id=sense_id,
            skill=Skill(skill),
            occurred_at=row.at,
            received_at=datetime.fromisoformat(data["received_at"]),
        )
        if data.get("kind") == "unknown":
            observations.append(ReviewObservation(**common, kind="unknown"))
        else:
            observations.append(
                ReviewObservation(
                    **common,
                    result=ModuleResult.model_validate(data["result"]),
                    initial_cycle=data.get("initial_cycle", False),
                    cycle_classification=data["classification"],
                    mastery_qualified=data["mastery_qualified"],
                    context_family_id=data.get("context_family_id"),
                    revision=data["revision"],
                    supersedes_id=data["supersedes_id"],
                )
            )
    state = replay_review_events(observations)
    data = state.model_dump(mode="json")
    row = session.get(ProgressRow, (account_id, sense_id, skill))
    if row is None:
        row = ProgressRow(account_id=account_id, sense_id=sense_id, skill=skill, revision=0, state=data)
        session.add(row)
    else:
        row.revision += 1
        row.state = data
    row.due_at = state.next_due


class Operations:
    def __init__(self, settings, ai=None):
        self.settings = settings
        self.ai = ai

    async def execute(self, session, actor, kind, payload, resource_id=None, event_time=None):
        if kind == "preferences.update":
            req = PreferencesUpdate.model_validate(payload)
            row = prefs(session, actor)
            revision(row, req.expected_revision)
            changed = req.model_dump(exclude_unset=True, exclude={"expected_revision"})
            value = Preferences.model_validate(row.preferences | changed | {"revision": row.revision + 1})
            for name in ("ai_consent", "microphone_consent"):
                if name in changed:
                    session.add(Consent(account_id=actor.id, kind=name, granted=changed[name]))
            row.preferences = value.model_dump(mode="json")
            row.revision += 1
            session.add(
                PreferenceSnapshot(
                    account_id=actor.id,
                    language=row.language,
                    revision=row.revision,
                    preferences=row.preferences,
                )
            )
            return row.preferences
        if kind == "cycle.create":
            req = CycleCreate.model_validate(payload)
            p = Preferences.model_validate(prefs(session, actor).preferences)
            if p.revision != req.expected_preference_revision:
                fail("preference_revision_conflict")
            if not p.enabled_modules:
                return {"state": "paused", "cycle": None, "score": None}
            if session.get(SenseRow, req.sense_id) is None:
                fail("sense_not_found", 404)
            scope = [req.review_skill] if req.review_skill else p.enabled_modules
            if req.review_skill:
                state = session.get(ProgressRow, (actor.id, req.sense_id, req.review_skill))
                if (
                    req.review_skill not in p.enabled_modules
                    or not state
                    or not state.due_at
                    or state.due_at > now()
                ):
                    fail("review_not_due", 422)
            if any(
                len(eligible_assets(session, actor.id, req.sense_id, skill, self.settings))
                < (5 if skill in {Skill.reading, Skill.listening} else 1)
                for skill in scope
            ):
                fail("content_unavailable", 422)
            active = session.scalar(
                select(CycleRow).where(
                    CycleRow.account_id == actor.id,
                    CycleRow.sense_id == req.sense_id,
                    CycleRow.state.in_(["ready", "active", "paused", "pending"]),
                )
            )
            if active and active.required_modules == [s.value for s in scope]:
                return cycle_view(session, active, self.settings)
            intro = session.scalar(
                select(IntroductionRow)
                .where(
                    IntroductionRow.sense_id == req.sense_id,
                    IntroductionRow.status == "published",
                    IntroductionRow.demo.is_(False) if not self.settings.demo_content else True,
                )
                .order_by(IntroductionRow.version.desc())
                .limit(1)
            )
            if intro is None:
                fail("introduction_unavailable", 422)
            prior_cycle = session.scalar(
                select(CycleRow.id)
                .where(CycleRow.account_id == actor.id, CycleRow.sense_id == req.sense_id)
                .limit(1)
            )
            if not prior_cycle:
                for collected in session.scalars(
                    select(QueueRow).where(
                        QueueRow.account_id == actor.id,
                        QueueRow.sense_id == req.sense_id,
                        QueueRow.state == "queued",
                    )
                ):
                    collected.state = "introduced"
            row = CycleRow(
                account_id=actor.id,
                introduction_id=intro.id,
                sense_id=req.sense_id,
                required_modules=[s.value for s in scope],
                preference_revision=p.revision,
                language=p.language,
                state="ready",
            )
            session.add(row)
            session.flush()
            return cycle_view(session, row, self.settings)
        if kind in {"cycle.resume", "cycle.stop", "cycle.pause"}:
            row = owned(session, CycleRow, resource_id, actor)
            revision(row, payload["expected_revision"])
            if row.state in {"completed", "incomplete"}:
                fail("cycle_terminal")
            if (
                kind == "cycle.resume"
                and row.required_modules != prefs(session, actor).preferences["enabled_modules"]
                and not payload.get("continue_original")
            ):
                fail("cycle_scope_confirmation_required")
            row.state = {"cycle.resume": "active", "cycle.stop": "incomplete", "cycle.pause": "paused"}[kind]
            row.revision += 1
            return cycle_view(session, row, self.settings)
        if kind == "attempt.create":
            req = AttemptCreate.model_validate(payload)
            cycle = owned(session, CycleRow, req.cycle_id, actor)
            if req.reserve_only:
                if req.skill not in cycle.required_modules or cycle.state in {"incomplete", "completed"}:
                    fail("cycle_not_reservable")
            else:
                self.require_module(session, cycle, req.skill)
            asset = session.get(AssetRow, req.asset_id)
            if (
                not asset
                or not content_allowed(asset, self.settings)
                or asset.skill != req.skill
                or asset.sense_id != cycle.sense_id
            ):
                fail("asset_unavailable", 422)
            if asset.id not in {
                candidate.id
                for candidate in eligible_assets(session, actor.id, cycle.sense_id, req.skill, self.settings)
            }:
                fail("content_not_eligible", 422)
            attempts = session.scalars(select(AttemptRow).where(AttemptRow.cycle_id == cycle.id)).all()
            if any(a.asset_id == req.asset_id for a in attempts):
                fail("asset_already_seen")
            families = {session.get(AssetRow, a.asset_id).family_id for a in attempts}
            if asset.family_id in families:
                fail("family_already_seen")
            same = [a for a in attempts if a.skill == req.skill and a.slot == req.slot]
            if any(a.state in {"active", "reserved"} for a in same):
                fail("slot_active")
            if len([a for a in attempts if a.skill == req.skill and a.assisted]) > 2:
                fail("replacement_limit")
            selected_language = prefs(session, actor).preferences["question_language"]
            expected_language = getattr(req, "question_language", None)
            if expected_language is not None and expected_language != selected_language:
                fail("question_language_preference_conflict")
            localized = [] if req.reserve_only else localize_questions(asset_model(asset), selected_language)
            row = AttemptRow(
                account_id=actor.id,
                state="reserved" if req.reserve_only else "active",
                question_language="" if req.reserve_only else selected_language,
                questions=localized,
                cycle_id=cycle.id,
                asset_id=asset.id,
                skill=req.skill,
                slot=req.slot,
            )
            session.add(row)
            session.add(
                ExposureRow(account_id=actor.id, sense_id=cycle.sense_id, asset_id=asset.id, kind="served")
            )
            for support in asset_model(asset).support_sense_ids:
                session.add(
                    ExposureRow(account_id=actor.id, sense_id=support, asset_id=asset.id, kind="served")
                )
            cycle.state = "active"
            cycle.revision += 1
            session.flush()
            return attempt_view(row)
        if kind == "attempt.activate":
            req = AttemptActivate.model_validate(payload)
            row = owned(session, AttemptRow, resource_id, actor)
            revision(row, req.expected_revision)
            if row.state != "reserved":
                fail("attempt_not_reserved")
            cycle = owned(session, CycleRow, row.cycle_id, actor)
            self.require_module(session, cycle, row.skill)
            asset = session.get(AssetRow, row.asset_id)
            if not content_allowed(asset, self.settings):
                fail("asset_unavailable", 422)
            current = prefs(session, actor)
            selected = current.preferences
            if req.preference_revision is not None:
                snapshot = session.get(
                    PreferenceSnapshot, (actor.id, current.language, req.preference_revision)
                )
                if not snapshot:
                    fail("preference_revision_unknown")
                selected = snapshot.preferences
            language = selected["question_language"]
            if req.question_language is not None and req.question_language != language:
                fail("question_language_preference_conflict")
            row.questions = localize_questions(asset_model(asset), language)
            row.question_language = language
            row.state = "active"
            row.revision += 1
            return attempt_view(row)
        if kind in {"attempt.answers", "attempt.assistance"}:
            row = owned(session, AttemptRow, resource_id, actor)
            cycle = owned(session, CycleRow, row.cycle_id, actor)
            req = (AnswerSubmit if kind == "attempt.answers" else RevisionAction).model_validate(payload)
            revision(row, req.expected_revision)
            if kind == "attempt.assistance":
                row.assisted = True
                if row.state != "completed":
                    row.state = "assisted"
                row.revision += 1
                attempts = session.scalars(select(AttemptRow).where(AttemptRow.cycle_id == cycle.id)).all()
                seen = {session.get(AssetRow, attempt.asset_id).family_id for attempt in attempts}
                candidate = None
                if sum(attempt.assisted for attempt in attempts if attempt.skill == row.skill) <= 2:
                    choices = eligible_assets(
                        session,
                        actor.id,
                        cycle.sense_id,
                        row.skill,
                        self.settings,
                        seen_families=seen,
                        limit=1,
                    )
                    candidate = choices[0] if choices else None
                result = attempt_view(row)
                result["replacement_asset_id"] = candidate.id if candidate else None
                return result
            if row.state != "active" or row.assisted:
                fail("attempt_not_assessable")
            asset = asset_model(session.get(AssetRow, row.asset_id))
            if asset.status == "withdrawn":
                fail("asset_withdrawn")
            row.answers = req.answers
            row.replay_count = getattr(req, "replay_count", 0)
            row.playback_speed = getattr(req, "playback_speed", 1.0)
            row.numerator = sum(a == q.answer for a, q in zip(req.answers, asset.questions, strict=True))
            existing = session.scalar(
                select(AttemptRow).where(
                    AttemptRow.cycle_id == cycle.id,
                    AttemptRow.skill == row.skill,
                    AttemptRow.slot == row.slot,
                    AttemptRow.canonical.is_(True),
                )
            )
            row.canonical = existing is None and cycle.state not in {"incomplete", "completed"}
            row.state = "completed"
            row.revision += 1
            session.flush()
            if not row.canonical:
                return attempt_view(row)
            scored = session.scalars(
                select(AttemptRow).where(
                    AttemptRow.cycle_id == cycle.id,
                    AttemptRow.skill == row.skill,
                    AttemptRow.canonical.is_(True),
                )
            ).all()
            if len(scored) == 3:
                from packages.learning import score_receptive, ComprehensionItem

                items = [
                    ComprehensionItem(
                        id=a.id,
                        slot=a.slot,
                        family_id=session.get(AssetRow, a.asset_id).family_id,
                        answers=tuple(
                            answer == q.answer
                            for answer, q in zip(
                                a.answers,
                                asset_model(session.get(AssetRow, a.asset_id)).questions,
                                strict=True,
                            )
                        ),
                        submitted=True,
                    )
                    for a in scored
                ]
                result = score_receptive(Skill(row.skill), items)
                record_module(session, cycle, result)
                finalize(session, cycle, occurred_at=event_time)
            return attempt_view(row)
        if kind == "exposure.create":
            sense = session.get(SenseRow, payload.get("sense_id"))
            if sense is None or payload.get("kind") not in {"served", "consumed", "introduction"}:
                fail("invalid_exposure", 422)
            asset_id = payload.get("asset_id")
            if asset_id and session.get(AssetRow, asset_id) is None:
                fail("asset_not_found", 404)
            row = ExposureRow(account_id=actor.id, sense_id=sense.id, asset_id=asset_id, kind=payload["kind"])
            session.add(row)
            if asset_id:
                asset = asset_model(session.get(AssetRow, asset_id))
                if sense.id != asset.sense_id and sense.id not in asset.support_sense_ids:
                    fail("exposure_sense_mismatch", 422)
                for support in asset.support_sense_ids:
                    if support != sense.id:
                        session.add(
                            ExposureRow(
                                account_id=actor.id, sense_id=support, asset_id=asset_id, kind=payload["kind"]
                            )
                        )
            session.flush()
            return {"id": row.id, "kind": row.kind}
        if kind == "queue.add":
            from content.catalog import resolve_span

            req = QueueAdd.model_validate(payload)
            asset = session.get(AssetRow, req.asset_id)
            if not asset:
                fail("asset_not_found", 404)
            candidates = resolve_span(asset_model(asset), req.span, lexemes(session))
            if req.lexeme_id and req.lexeme_id not in {
                c.id if hasattr(c, "id") else c.get("lexeme_id") for c in candidates
            }:
                fail("selection_mismatch", 422)
            if req.sense_id:
                sense = session.get(SenseRow, req.sense_id)
                if not sense or sense.lexeme_id != req.lexeme_id:
                    fail("sense_mismatch", 422)
            key = (
                f"{req.lexeme_id}:{req.sense_id}"
                if req.lexeme_id
                else f"unresolved:{req.asset_id}:{req.span.start}:{req.span.end}"
            )
            existing = session.scalar(
                select(QueueRow).where(QueueRow.account_id == actor.id, QueueRow.dedup_key == key)
            )
            if existing:
                if req.sense_id:
                    progress = session.get(ProgressRow, (actor.id, req.sense_id, asset.skill))
                    if progress and progress.state.get("status") == "mastered":
                        stamp = now()
                        session.add(
                            ReviewRow(
                                id=uid(),
                                account_id=actor.id,
                                sense_id=req.sense_id,
                                skill=asset.skill,
                                observation={"kind": "unknown", "received_at": stamp.isoformat()},
                                at=stamp,
                            )
                        )
                        session.flush()
                        replay_progress(session, actor.id, req.sense_id, asset.skill)
                return {"id": existing.id, "state": existing.state, "deduplicated": True}
            row = QueueRow(
                account_id=actor.id,
                dedup_key=key,
                lexeme_id=req.lexeme_id,
                sense_id=req.sense_id,
                asset_id=req.asset_id,
                span=req.span.model_dump(),
                state="queued",
            )
            session.add(row)
            if req.sense_id:
                progress = session.get(ProgressRow, (actor.id, req.sense_id, asset.skill))
                if progress:
                    stamp = now()
                    event = ReviewRow(
                        id=uid(),
                        account_id=actor.id,
                        sense_id=req.sense_id,
                        skill=asset.skill,
                        observation={"kind": "unknown", "received_at": stamp.isoformat()},
                        at=stamp,
                    )
                    session.add(event)
                    session.flush()
                    replay_progress(session, actor.id, req.sense_id, asset.skill)
            session.flush()
            return {"id": row.id, "state": row.state, "deduplicated": False}
        if kind == "writing.create":
            req = WritingCreate.model_validate(payload)
            self.require_consent(session, actor)
            cycle = owned(session, CycleRow, req.cycle_id, actor)
            self.require_module(session, cycle, Skill.writing, revision=bool(req.revision_of))
            if req.revision_of:
                previous = owned(session, WritingRow, req.revision_of, actor)
                if previous.cycle_id != cycle.id:
                    fail("revision_cycle_mismatch")
            elif session.scalar(
                select(WritingRow).where(WritingRow.cycle_id == cycle.id, WritingRow.revision_of.is_(None))
            ):
                fail("first_submission_exists")
            row = WritingRow(
                account_id=actor.id, cycle_id=cycle.id, text=req.text, revision_of=req.revision_of
            )
            session.add(row)
            session.flush()
            job = JobRow(account_id=actor.id, submission_id=row.id)
            session.add(job)
            if cycle.state == "ready" and not req.revision_of:
                cycle.state = "active"
                cycle.revision += 1
            session.flush()
            return writing_view(session, row)
        if kind == "conversation.collect":
            conversation = owned(session, ConversationRow, resource_id, actor)
            sense = session.get(SenseRow, payload["sense_id"])
            if not sense:
                fail("sense_not_found", 404)
            state = conversation.state
            context = state.get("context", {})
            mentioned = set(context.get("recent_sense_ids", context.get("recent_senses", [])))
            if state.get("sense_id"):
                mentioned.add(state["sense_id"])
            for turn in state.get("turns", []):
                if turn.get("evidence", {}):
                    mentioned.add(turn["evidence"].get("sense_id"))
            selected_entry = Lexeme.model_validate(session.get(LexemeRow, sense.lexeme_id).attributes)
            if any(
                any(
                    form in turn.get("text", "")
                    for form in [selected_entry.form, *selected_entry.alternate_forms]
                )
                for turn in state.get("turns", [])
            ):
                mentioned.add(sense.id)
            if sense.id not in mentioned:
                fail("sense_not_in_conversation", 422)
            key = f"{sense.lexeme_id}:{sense.id}"
            existing = session.scalar(
                select(QueueRow).where(QueueRow.account_id == actor.id, QueueRow.dedup_key == key)
            )
            if existing:
                return {"id": existing.id, "state": existing.state, "deduplicated": True}
            entry = Lexeme.model_validate(session.get(LexemeRow, sense.lexeme_id).attributes)
            source_turn = next(
                (
                    turn
                    for turn in state.get("turns", [])
                    if any(form in turn.get("text", "") for form in [entry.form, *entry.alternate_forms])
                ),
                None,
            )
            source = source_turn.get("text", "") if source_turn else None
            from packages.language_packs.text import utf16_span

            span = (
                utf16_span(source, 0, len(source)).model_dump()
                if source
                else {"start": 0, "end": 0, "text": ""}
            )
            row = QueueRow(
                account_id=actor.id,
                dedup_key=key,
                lexeme_id=sense.lexeme_id,
                sense_id=sense.id,
                conversation_id=conversation.id,
                source_at=datetime.fromisoformat(source_turn["at"])
                if source_turn and source_turn.get("at")
                else now(),
                asset_id=None,
                span=span,
                state="queued",
            )
            session.add(row)
            session.flush()
            return {
                "id": row.id,
                "state": row.state,
                "deduplicated": False,
                "source_conversation_id": conversation.id,
            }
        if kind.startswith("conversation."):
            return await self.conversation(session, actor, kind, payload, resource_id)
        if kind == "report.create":
            category = payload.get("kind")
            target = payload.get("resource_id")
            reason = payload.get("reason", "")
            if category not in {"content", "assessment"} or not isinstance(reason, str) or len(reason) > 4000:
                fail("invalid_report", 422)
            if category == "assessment":
                owned(session, AssessmentRow, target, actor)
            elif session.get(AssetRow, target) is None:
                fail("asset_not_found", 404)
            row = ReportRow(account_id=actor.id, kind=category, resource_id=target, reason=reason)
            session.add(row)
            session.flush()
            return {"id": row.id, "state": row.state}
        if kind == "diagnostic.create":
            if payload.get("self_report") not in {"beginner", "returning"}:
                fail("invalid_diagnostic", 422)
            p = Preferences.model_validate(prefs(session, actor).preferences)
            selected = []
            for skill in p.enabled_modules:
                candidates = [
                    asset
                    for entry in lexemes(session)
                    for sense in entry.senses
                    for asset in eligible_assets(session, actor.id, sense.id, skill, self.settings, limit=1)
                ]
                if candidates:
                    selected.append(candidates[0])
            row = DiagnosticRow(
                account_id=actor.id,
                scope=[s.value for s in p.enabled_modules],
                preference_revision=p.revision,
                state="started" if selected else "unavailable",
                evidence={
                    "self_report": payload["self_report"],
                    "start_from_zero": payload.get("start_from_zero", False),
                    "question_language": p.question_language,
                    "asset_ids": [a.id for a in selected],
                    "responses": {},
                },
            )
            session.add(row)
            session.flush()
            recommendation = diagnostic_recommendation(session, row)
            row.evidence = row.evidence | {"recommendation": recommendation}
            return {
                "id": row.id,
                "state": row.state,
                "self_report": payload["self_report"],
                "mastery_granted": False,
                "enabled_modules": row.scope,
                "assets": [
                    a.model_dump(mode="json") | {"questions": localize_questions(a, p.question_language)}
                    for a in selected
                ],
                "recommendation": recommendation["recommendation"],
                "starting_estimate": recommendation,
            }
        if kind == "diagnostic.response":
            row = owned(session, DiagnosticRow, resource_id, actor)
            if row.state not in {"started", "estimated"}:
                fail("diagnostic_unavailable", 422)
            if payload["asset_id"] not in row.evidence["asset_ids"]:
                fail("diagnostic_asset_mismatch", 422)
            asset = asset_model(session.get(AssetRow, payload["asset_id"]))
            if asset.status == "withdrawn":
                fail("asset_withdrawn", 422)
            if asset.skill in row.evidence["responses"]:
                fail("diagnostic_response_committed")
            if asset.skill in {Skill.listening, Skill.reading}:
                answers = payload.get("answers")
                if not isinstance(answers, list) or len(answers) != 3:
                    fail("invalid_answers", 422)
                evidence = {
                    "correct": sum(
                        answer == question.answer
                        for answer, question in zip(answers, asset.questions, strict=True)
                    ),
                    "total": 3,
                }
            else:
                self.require_consent(session, actor)
                text = payload.get("text", "")
                if asset.skill == Skill.writing:
                    if not isinstance(text, str) or not text.strip():
                        fail("text_required", 422)
                    evidence = (
                        await self.ai.assess_writing(
                            row.id,
                            text,
                            asset.sense_id,
                            asset.text,
                            sense_description=session.get(SenseRow, asset.sense_id).meaning,
                        )
                    ).model_dump(mode="json")
                else:
                    self.require_consent(session, actor, True)
                    key = payload.get("audio_key")
                    if not key:
                        fail("audio_required", 422)
                    media = session.scalar(
                        select(MediaRow).where(
                            MediaRow.account_id == actor.id,
                            MediaRow.object_key == key,
                            MediaRow.deleted.is_(False),
                        )
                    )
                    if not media or not key.startswith(f"learners/{actor.id}/diagnostic-{row.id}/"):
                        fail("media_not_found", 404)
                    from services.api.app.media import MediaStore

                    store = MediaStore(self.settings)
                    recognized = await self.ai.recognize(
                        store.read(key), media.mime, duration_seconds=media.duration_seconds
                    )
                    text = recognized.text if recognized.usable else ""
                    evidence = (
                        await self.ai.assess_speaking(
                            row.id,
                            text,
                            asset.sense_id,
                            sense_description=session.get(SenseRow, asset.sense_id).meaning,
                            prompt=asset.text,
                        )
                    ).model_dump(mode="json")
                    store.delete(key)
                    media.deleted = True
            row.evidence = row.evidence | {"responses": row.evidence["responses"] | {asset.skill: evidence}}
            row.state = "estimated"
            recommendation = diagnostic_recommendation(session, row)
            row.evidence = row.evidence | {"recommendation": recommendation}
            return {
                "id": row.id,
                "state": row.state,
                "estimates": row.evidence["responses"],
                "recommendation": recommendation["recommendation"],
                "starting_estimate": recommendation,
                "mastery_granted": False,
                "scope": row.scope,
            }
        fail("unsupported_operation", 422)

    def require_module(self, session, cycle, skill, revision=False):
        if skill not in cycle.required_modules:
            fail("module_not_required", 422)
        if cycle.state in {"incomplete", "completed"} and not revision:
            fail("cycle_terminal")
        results = {a.skill: a.result for a in latest_assessments(session, cycle.id)}
        for required in cycle.required_modules:
            if required == skill:
                break
            if required not in results or not results[required].get("terminal"):
                fail("previous_module_pending")

    def require_consent(self, session, actor, microphone=False):
        p = prefs(session, actor).preferences
        if not p.get("ai_consent") or (microphone and not p.get("microphone_consent")):
            fail("consent_required", 403)

    async def conversation(self, session, actor, kind, payload, resource_id):
        from packages.ai_adapters.conversation import ConversationOrchestrator

        orchestrator = ConversationOrchestrator(self.ai)
        self.require_consent(session, actor)
        if kind == "conversation.create":
            req = ConversationCreate.model_validate(payload)
            if req.mode == "guided":
                if not req.cycle_id:
                    fail("cycle_required", 422)
                cycle = owned(session, CycleRow, req.cycle_id, actor)
                self.require_module(session, cycle, Skill.speaking)
                if cycle.state == "ready":
                    cycle.state = "active"
                    cycle.revision += 1
                existing = session.scalar(
                    select(ConversationRow)
                    .where(ConversationRow.cycle_id == cycle.id, ConversationRow.account_id == actor.id)
                    .order_by(ConversationRow.created_at)
                    .limit(1)
                )
                if existing:
                    return conversation_view(existing)
                sense_id = cycle.sense_id
            else:
                if req.cycle_id is not None:
                    fail("free_conversation_has_no_cycle", 422)
                sense_id = req.sense_id
            recent = session.scalars(
                select(ProgressRow)
                .where(ProgressRow.account_id == actor.id)
                .order_by(
                    ProgressRow.state["last_assessed_at"].as_string().desc().nullslast(), ProgressRow.sense_id
                )
                .limit(40)
            ).all()
            _, _, neglected = selection_context(session, actor.id)
            context = {
                "sense_id": sense_id,
                "interests": prefs(session, actor).preferences["interests"],
                "recent_senses": list(dict.fromkeys(r.sense_id for r in recent))[:20],
                "weak_skills": [
                    {"sense_id": r.sense_id, "skill": r.skill}
                    for r in recent
                    if r.state.get("status") != "mastered"
                ][:20],
                "neglected_senses": sorted(neglected)[:20],
                "correction_intensity": req.correction_intensity,
                "sense_description": session.get(SenseRow, sense_id).meaning if sense_id else "",
                "allowed_vocabulary": [
                    entry.form
                    for entry in lexemes(session)
                    if any(
                        s.id == sense_id
                        or any(r.sense_id == s.id and r.state.get("status") == "mastered" for r in recent)
                        for s in entry.senses
                    )
                ],
            }
            if req.mode == "free" and not context["allowed_vocabulary"]:
                approved_senses = {
                    asset.sense_id
                    for asset in all_assets(session)
                    if asset.status == "published" and (self.settings.demo_content or not asset.demo)
                }
                context["allowed_vocabulary"] = [
                    entry.form
                    for entry in lexemes(session)
                    if any(sense.id in approved_senses for sense in entry.senses)
                ][:100]
                context["scaffolded"] = True
                context["support_terms_are_unassessed"] = True
            permitted = set(context["recent_senses"])
            if sense_id:
                permitted.add(sense_id)
            context["sense_catalog"] = {
                sense.id: {"forms": [entry.form, *entry.alternate_forms], "description": sense.meaning}
                for entry in lexemes(session)
                for sense in entry.senses
                if sense.id in permitted
                or (context.get("scaffolded") and entry.form in context["allowed_vocabulary"])
            }
            row = ConversationRow(id=uid(), account_id=actor.id, cycle_id=req.cycle_id)
            row.state = await orchestrator.start(
                context, session_id=row.id, mode=req.mode, now=now(), duration_seconds=req.duration_seconds
            )
            session.add(row)
            session.flush()
            return conversation_view(row)
        row = owned(session, ConversationRow, resource_id, actor)
        if kind == "conversation.turn":
            req = TurnSubmit.model_validate(payload)
            if row.state["revision"] != req.expected_revision:
                fail("revision_conflict")
            media = None
            if (
                self.settings.environment in {"staging", "production"}
                and row.state["mode"] == "guided"
                and not req.audio_key
            ):
                fail("audio_required", 422)
            if req.audio_key:
                self.require_consent(session, actor, True)
                media = session.scalar(
                    select(MediaRow).where(
                        MediaRow.account_id == actor.id,
                        MediaRow.object_key == req.audio_key,
                        MediaRow.deleted.is_(False),
                    )
                )
                if not media:
                    fail("media_not_found", 404)
                from services.api.app.media import MediaStore

                audio = MediaStore(self.settings).read(req.audio_key)
                recognition = await self.ai.recognize(
                    audio, media.mime, duration_seconds=media.duration_seconds
                )
                req = req.model_copy(update={"text": recognition.text if recognition.usable else ""})
            row.state = await orchestrator.submit(row.state, req, now=now())
            if media:
                MediaStore(self.settings).delete(req.audio_key)
                media.deleted = True
            for turn in row.state.get("turns", []):
                evidence = turn.get("evidence")
                if evidence:
                    identifier = evidence.get("opportunity_id", turn.get("opportunity_id"))
                    if identifier and not session.get(OpportunityRow, identifier):
                        session.add(
                            OpportunityRow(
                                id=identifier, account_id=actor.id, conversation_id=row.id, evidence=evidence
                            )
                        )
        else:
            req = RevisionAction.model_validate(payload)
            if row.state["revision"] != req.expected_revision:
                fail("revision_conflict")
            if kind == "conversation.recover":
                row.state = orchestrator.recover(row.state, now=now())
            elif kind == "conversation.resume":
                row.state = await orchestrator.resume(row.state, now=now())
            else:
                row.state = orchestrator.end(row.state, now=now(), pause=kind == "conversation.pause")
        session.flush()
        if (
            row.cycle_id
            and row.state.get("mode") == "guided"
            and row.state.get("state") in {"completed", "incomplete"}
        ):
            from packages.learning import score_speaking

            outcomes = [
                Outcome(o.evidence["outcome"])
                for o in session.scalars(
                    select(OpportunityRow).where(OpportunityRow.conversation_id == row.id)
                )
            ]
            result = score_speaking(outcomes, terminal=True)
            cycle = owned(session, CycleRow, row.cycle_id, actor)
            if cycle.state != "incomplete":
                record_module(session, cycle, result)
                finalize(session, cycle)
        return conversation_view(row)


def writing_view(session, row):
    job = session.scalar(select(JobRow).where(JobRow.submission_id == row.id))
    assessment = session.scalar(
        select(AssessmentRow)
        .where(AssessmentRow.cycle_id == row.cycle_id, AssessmentRow.skill == "writing")
        .order_by(AssessmentRow.revision.desc())
        .limit(1)
    )
    return {
        "id": row.id,
        "cycle_id": row.cycle_id,
        "state": row.state,
        "job_id": job.id if job else None,
        "assessment_id": assessment.id if assessment else None,
        "revision_of": row.revision_of,
        "assessment": row.assessment,
    }


def conversation_view(row):
    state = dict(row.state)
    return state | {
        "id": row.id,
        "cycle_id": row.cycle_id,
        "success_count": state.get("successes", 0),
        "assessable_count": state.get("assessable", 0),
        "feedback": state.get("feedback", ""),
        "summary": state.get("summary", ""),
    }
