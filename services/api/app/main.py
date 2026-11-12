"""Versioned REST application. PostgreSQL is authoritative; providers supply evidence only."""

import base64
import hashlib
import json
import uuid
from datetime import timedelta
from typing import Literal
from sqlalchemy.orm import sessionmaker
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, Response
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import select, func, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from content.sources import CurriculumImport, FrequencyDataset, ProficiencyFramework
from packages.contracts.models import (
    AnswerSubmit,
    Asset,
    AttemptCreate,
    AttemptActivate,
    CONTRACT_VERSION,
    ConversationCreate,
    Cycle,
    CycleCreate,
    Error,
    Job,
    Lexeme,
    ModuleResult,
    Preferences,
    PreferencesUpdate,
    Question,
    QueueAdd,
    RevisionAction,
    SKILLS,
    Score,
    Skill,
    SyncRequest,
    TurnSubmit,
    Validity,
    WritingCreate,
    WritingEvidence,
)
from services.api.app.config import Settings
from services.api.app.auth import Authenticator
from services.api.app.db import (
    Account,
    AssessmentRow,
    AssetRow,
    AttemptRow,
    AuditRow,
    ContentGenerationJobRow,
    ConversationRow,
    CycleRow,
    DiagnosticRow,
    EditorialReviewRow,
    IntroductionRow,
    JobRow,
    LexemeRow,
    MediaRow,
    OperationRow,
    OutboxRow,
    ProgressRow,
    QueueRow,
    ReportRow,
    SenseRow,
    SourceManifestRow,
    WritingRow,
    database,
    now,
    uid,
)
from services.api.app.service import (
    Operations,
    all_assets,
    asset_model,
    attempt_view,
    content_allowed,
    conversation_view,
    cycle_view,
    eligible_assets,
    selection_context,
    fail,
    finalize,
    jsonable,
    lexemes,
    owned,
    prefs,
    record_module,
    revision,
    writing_view,
)
from services.api.app.privacy import export_account, erase_account


class IntroductionImportBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    sense_id: str
    version: int = Field(ge=1)
    example: str = Field(min_length=1, max_length=2000)
    pronunciation_audio_key: str | None = None
    demo: bool = True
    provenance: dict[str, str]


class ConversationCollectBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sense_id: str


class RevisionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=0)
    continue_original: bool = False


class ExposureBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sense_id: str
    asset_id: str | None = None
    kind: Literal["served", "consumed", "introduction"]


class ReportBody(BaseModel):
    kind: Literal["content", "assessment"]
    resource_id: str
    reason: str = Field(max_length=4000)


class DiagnosticBody(BaseModel):
    self_report: Literal["beginner", "returning"]
    start_from_zero: bool = False


class DiagnosticAnswerBody(BaseModel):
    asset_id: str
    answers: list[int | None] | None = None
    text: str | None = Field(default=None, max_length=10000)
    audio_key: str | None = None


class GenerationBody(BaseModel):
    brief: dict


class CatalogImportBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    entries: list[Lexeme] = Field(min_length=1, max_length=1000)
    frequency_datasets: list[FrequencyDataset] = Field(default_factory=list)
    frameworks: list[ProficiencyFramework] = Field(default_factory=list)


class AssetImportBody(BaseModel):
    asset: Asset


class AdminActionBody(BaseModel):
    expected_revision: int = Field(ge=0)
    reason: str = ""
    review: dict | None = None
    corrected_evidence: WritingEvidence | None = None
    invalidate: bool = False


class ResourceView(BaseModel):
    model_config = ConfigDict(extra="allow")
    id: str


class AttemptView(ResourceView):
    cycle_id: str
    skill: Skill
    asset_id: str
    slot: int
    revision: int
    state: str
    assisted: bool
    canonical: bool
    question_language: str
    questions: list[Question]
    replay_count: int
    playback_speed: float
    answers: list[int | None] | None
    score: Score | None


class CycleView(ResourceView):
    sense_id: str
    required_modules: list[Skill]
    preference_revision: int
    policy_version: str
    revision: int
    state: str
    results: list[ModuleResult]
    result: dict | None
    assets: list[Asset]
    eligible_assets: list[Asset] = Field(default_factory=list)
    seen_family_ids: list[str] = Field(default_factory=list)
    introduction: dict | None = None


class ConversationView(ResourceView):
    mode: str
    cycle_id: str | None
    sense_id: str | None
    revision: int
    state: str
    prompt: str
    opportunity_id: str
    success_count: int
    assessable_count: int
    feedback: str
    summary: dict


class WritingView(ResourceView):
    cycle_id: str
    state: str
    job_id: str | None
    assessment_id: str | None = None
    revision_of: str | None
    assessment: WritingEvidence | None


class PausedPlan(BaseModel):
    state: Literal["paused"] = "paused"
    cycle: None = None
    score: None = None


def create_app(settings=None, engine=None, ai=None):
    settings = settings or Settings.from_env()
    if engine is None:
        engine, sessions = database(settings.database_url)
    else:
        sessions = sessionmaker(engine, expire_on_commit=False)
    if ai is None:
        from packages.ai_adapters.service import AIService

        ai = AIService()
    if settings.environment in {"staging", "production"} and ai.config.provider == "mock":
        raise ValueError("Deployed API cannot use mock AI")
    auth = Authenticator(settings)
    operations = Operations(settings, ai)
    app = FastAPI(title="Language Learning", version=CONTRACT_VERSION)
    app.state.settings = settings
    app.state.sessions = sessions
    app.state.engine = engine
    app.state.operations = operations

    @app.middleware("http")
    async def correlation(request, call_next):
        request.state.correlation_id = str(uuid.uuid4())
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.correlation_id
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        return JSONResponse(
            status_code=exc.status_code,
            content=Error(
                code=str(exc.detail),
                message=str(exc.detail).replace("_", " "),
                retryable=exc.status_code >= 500,
                correlation_id=request.state.correlation_id,
            ).model_dump(),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        # Do not echo learner submissions, token headers or validation input.
        return JSONResponse(
            status_code=422,
            content=Error(
                code="invalid_request",
                message="Request did not match contract",
                correlation_id=request.state.correlation_id,
            ).model_dump(),
        )

    @app.exception_handler(PermissionError)
    async def permission_error(request, exc):
        return await http_error(request, HTTPException(403, "forbidden"))

    @app.exception_handler(Exception)
    async def internal_error(request, exc):
        # Telemetry should count this code, never include arbitrary provider/DB error strings.
        return JSONResponse(
            status_code=500,
            content=Error(
                code="internal_error",
                message="Request could not be completed; retry safely with the same operation ID",
                retryable=True,
                correlation_id=getattr(request.state, "correlation_id", str(uuid.uuid4())),
            ).model_dump(),
        )

    @app.exception_handler(ValueError)
    async def value_error(request, exc):
        return JSONResponse(
            status_code=422,
            content=Error(
                code="invalid_operation",
                message="Operation could not be validated",
                correlation_id=request.state.correlation_id,
            ).model_dump(),
        )

    try:
        from packages.ai_adapters.types import ConversationConflict, ProviderError

        @app.exception_handler(ConversationConflict)
        async def conversation_error(request, exc):
            return await http_error(request, HTTPException(409, "conversation_conflict"))

        @app.exception_handler(ProviderError)
        async def provider_error(request, exc):
            return await http_error(request, HTTPException(503, exc.code))
    except ImportError:
        pass

    def identity(request):
        return auth.authenticate(request.headers.get("Authorization"))

    def account(session, actor, lock=False):
        if engine.dialect.name == "postgresql":
            session.execute(
                pg_insert(Account)
                .values(id=actor.id, subject=actor.subject)
                .on_conflict_do_nothing(index_elements=[Account.id])
            )
        elif session.get(Account, actor.id) is None:
            session.add(Account(id=actor.id, subject=actor.subject))
            session.flush()
        query = select(Account).where(Account.id == actor.id)
        if lock:
            query = query.with_for_update()
        row = session.scalar(query)
        if row.deleted:
            fail("account_deleted", 403)
        return row

    async def mutation(request, kind, payload, resource_id=None, handler=None):
        actor = identity(request)
        key = request.headers.get("Idempotency-Key", "")
        if not key or len(key) > 150 or not key.isascii():
            fail("idempotency_key_required", 400)
        digest = hashlib.sha256(
            json.dumps(
                {"kind": kind, "payload": payload, "resource_id": resource_id},
                sort_keys=True,
                separators=(",", ":"),
                default=str,
            ).encode()
        ).hexdigest()
        with sessions.begin() as session:
            account(session, actor, True)
            old = session.get(OperationRow, (actor.id, key))
            if old:
                if old.payload_hash != digest:
                    fail("idempotency_conflict")
                if old.response.get("state") == "receipt_expired" and old.response.get(
                    "effect_already_committed"
                ):
                    return JSONResponse(content=old.response)
                return old.response
            if kind.startswith(("conversation.", "writing.")):
                recent = session.scalar(
                    select(func.count())
                    .select_from(OperationRow)
                    .where(
                        OperationRow.account_id == actor.id,
                        OperationRow.created_at > now() - timedelta(minutes=1),
                    )
                )
                if recent >= 60:
                    fail("rate_limited", 429)
            result = (
                await handler(session, actor)
                if handler
                else await operations.execute(session, actor, kind, payload, resource_id)
            )
            result = jsonable(result)
            session.add(OperationRow(account_id=actor.id, key=key, payload_hash=digest, response=result))
            session.add(
                OutboxRow(
                    account_id=actor.id,
                    resource_type=kind,
                    resource_id=resource_id or result.get("id", actor.id),
                )
            )
            return result

    def reader(request):
        actor = identity(request)
        with sessions() as session:
            stored = session.get(Account, actor.id)
            if stored and stored.deleted:
                fail("account_deleted", 403)
        return actor

    @app.get("/health/live")
    def health_live():
        return {"status": "ok", "contract_version": CONTRACT_VERSION}

    @app.get("/health/ready")
    def health_ready():
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ready"}

    @app.get("/v1/profile")
    @app.get("/v1/preferences", response_model=Preferences)
    def get_preferences(request: Request):
        actor = reader(request)
        with sessions.begin() as session:
            account(session, actor, True)
            return prefs(session, actor).preferences

    @app.patch("/v1/preferences", response_model=Preferences)
    async def update_preferences(body: PreferencesUpdate, request: Request):
        return await mutation(request, "preferences.update", body.model_dump(exclude_unset=True))

    @app.get("/v1/catalog", response_model=list[Lexeme])
    def catalog(
        request: Request,
        q: str = "",
        hsk_edition: str | None = None,
        level: str | None = None,
        max_rank: int | None = None,
        learning_status: str | None = None,
    ):
        actor = reader(request)
        from content.catalog import Catalog

        with sessions() as session:
            states = session.scalars(select(ProgressRow).where(ProgressRow.account_id == actor.id)).all()
            entries = lexemes(session)
            statuses = {
                entry.id: (
                    "mastered"
                    if all(
                        any(
                            r.sense_id == sense.id
                            and r.skill == skill
                            and r.state.get("status") == "mastered"
                            for r in states
                        )
                        for sense in entry.senses
                        if sense.common
                        for skill in SKILLS
                    )
                    else "learning"
                )
                for entry in entries
                if any(r.sense_id in {sense.id for sense in entry.senses} for r in states)
            }
            return Catalog(entries).search(
                q,
                hsk_edition=hsk_edition,
                level=level,
                max_rank=max_rank,
                learning_status=learning_status,
                statuses=statuses,
            )

    @app.get("/v1/lexemes/{lexeme_id}", response_model=Lexeme)
    def lexeme(lexeme_id: str, request: Request):
        reader(request)
        with sessions() as session:
            row = session.get(LexemeRow, lexeme_id)
            if not row:
                fail("not_found", 404)
            return row.attributes

    @app.get("/v1/content/{asset_id}", response_model=Asset)
    def content(asset_id: str, request: Request):
        reader(request)
        with sessions() as session:
            row = session.get(AssetRow, asset_id)
            if not row or not content_allowed(row, settings):
                fail("content_unavailable", 404)
            return asset_model(row)

    @app.post("/v1/cycles", response_model=CycleView | PausedPlan)
    async def create_cycle(body: CycleCreate, request: Request):
        return await mutation(request, "cycle.create", body.model_dump())

    @app.get("/v1/cycles/{cycle_id}", response_model=CycleView)
    def get_cycle(cycle_id: str, request: Request):
        actor = reader(request)
        with sessions() as session:
            return cycle_view(session, owned(session, CycleRow, cycle_id, actor), settings)

    @app.post("/v1/cycles/{cycle_id}/resume", response_model=CycleView)
    async def resume_cycle(cycle_id: str, body: RevisionBody, request: Request):
        return await mutation(request, "cycle.resume", body.model_dump(), cycle_id)

    @app.post("/v1/cycles/{cycle_id}/stop", response_model=CycleView)
    async def stop_cycle(cycle_id: str, body: RevisionAction, request: Request):
        return await mutation(request, "cycle.stop", body.model_dump(), cycle_id)

    @app.post("/v1/cycles/{cycle_id}/pause", response_model=CycleView)
    async def pause_cycle(cycle_id: str, body: RevisionAction, request: Request):
        return await mutation(request, "cycle.pause", body.model_dump(), cycle_id)

    @app.post("/v1/attempts", response_model=AttemptView)
    async def create_attempt(body: AttemptCreate, request: Request):
        return await mutation(request, "attempt.create", body.model_dump())

    @app.get("/v1/attempts/{attempt_id}", response_model=AttemptView)
    def get_attempt(attempt_id: str, request: Request):
        actor = reader(request)
        with sessions() as session:
            return attempt_view(owned(session, AttemptRow, attempt_id, actor))

    @app.post("/v1/attempts/{attempt_id}/activate", response_model=AttemptView)
    async def activate_attempt(attempt_id: str, body: AttemptActivate, request: Request):
        return await mutation(request, "attempt.activate", body.model_dump(), attempt_id)

    @app.post("/v1/attempts/{attempt_id}/answers", response_model=AttemptView)
    async def submit_answers(attempt_id: str, body: AnswerSubmit, request: Request):
        return await mutation(request, "attempt.answers", body.model_dump(), attempt_id)

    @app.post("/v1/attempts/{attempt_id}/assistance", response_model=AttemptView)
    async def reveal(attempt_id: str, body: RevisionAction, request: Request):
        return await mutation(request, "attempt.assistance", body.model_dump(), attempt_id)

    @app.post("/v1/exposures")
    async def exposure(body: ExposureBody, request: Request):
        return await mutation(request, "exposure.create", body.model_dump())

    @app.post("/v1/vocabulary-queue")
    async def queue_add(body: QueueAdd, request: Request):
        return await mutation(request, "queue.add", body.model_dump())

    @app.get("/v1/vocabulary-queue")
    def queue_get(request: Request):
        actor = reader(request)
        with sessions() as session:
            return [
                {
                    "id": r.id,
                    "lexeme_id": r.lexeme_id,
                    "sense_id": r.sense_id,
                    "asset_id": r.asset_id,
                    "conversation_id": r.conversation_id,
                    "span": r.span,
                    "state": r.state,
                }
                for r in session.scalars(select(QueueRow).where(QueueRow.account_id == actor.id))
            ]

    @app.post("/v1/conversations", response_model=ConversationView)
    async def conversation_start(body: ConversationCreate, request: Request):
        return await mutation(request, "conversation.create", body.model_dump())

    @app.get("/v1/conversations/{conversation_id}", response_model=ConversationView)
    def conversation_get(conversation_id: str, request: Request):
        actor = reader(request)
        with sessions() as session:
            return conversation_view(owned(session, ConversationRow, conversation_id, actor))

    @app.post("/v1/conversations/{conversation_id}/collect")
    async def conversation_collect(conversation_id: str, body: ConversationCollectBody, request: Request):
        return await mutation(request, "conversation.collect", body.model_dump(), conversation_id)

    @app.post("/v1/conversations/{conversation_id}/turns", response_model=ConversationView)
    async def conversation_turn(conversation_id: str, body: TurnSubmit, request: Request):
        return await mutation(request, "conversation.turn", body.model_dump(), conversation_id)

    @app.post("/v1/conversations/{conversation_id}/end", response_model=ConversationView)
    async def conversation_end(conversation_id: str, body: RevisionAction, request: Request):
        return await mutation(request, "conversation.end", body.model_dump(), conversation_id)

    @app.post("/v1/conversations/{conversation_id}/pause", response_model=ConversationView)
    async def conversation_pause(conversation_id: str, body: RevisionAction, request: Request):
        return await mutation(request, "conversation.pause", body.model_dump(), conversation_id)

    @app.post("/v1/conversations/{conversation_id}/recover", response_model=ConversationView)
    async def conversation_recover(conversation_id: str, body: RevisionAction, request: Request):
        return await mutation(request, "conversation.recover", body.model_dump(), conversation_id)

    @app.post("/v1/conversations/{conversation_id}/resume", response_model=ConversationView)
    async def conversation_resume(conversation_id: str, body: RevisionAction, request: Request):
        return await mutation(request, "conversation.resume", body.model_dump(), conversation_id)

    @app.post("/v1/writing-submissions", response_model=WritingView)
    async def writing_submit(body: WritingCreate, request: Request):
        return await mutation(request, "writing.create", body.model_dump())

    @app.get("/v1/writing-submissions/{submission_id}", response_model=WritingView)
    def writing_get(submission_id: str, request: Request):
        actor = reader(request)
        with sessions() as session:
            return writing_view(session, owned(session, WritingRow, submission_id, actor))

    @app.get("/v1/jobs/{job_id}", response_model=Job)
    def job_get(job_id: str, request: Request):
        actor = reader(request)
        with sessions() as session:
            row = owned(session, JobRow, job_id, actor)
            return {
                "id": row.id,
                "state": row.state,
                "attempts": row.attempts,
                "result_id": row.submission_id,
                "error_code": row.error_code,
            }

    @app.get("/v1/progress")
    def progress(request: Request):
        actor = reader(request)
        with sessions.begin() as session:
            account(session, actor)
            p = Preferences.model_validate(prefs(session, actor).preferences)
            rows = session.scalars(select(ProgressRow).where(ProgressRow.account_id == actor.id)).all()
            senses = {r.sense_id for r in rows}
            selected = []
            all_four = []
            for sense in sorted(senses):
                mastered = {
                    r.skill for r in rows if r.sense_id == sense and r.state.get("status") == "mastered"
                }
                if p.enabled_modules and set(p.enabled_modules) <= mastered:
                    selected.append(sense)
                if set(SKILLS) <= mastered:
                    all_four.append(sense)
            from services.api.app.progress import coverage_summary

            coverage = coverage_summary(session, actor, p, rows)
            return coverage | {
                "skills": [
                    r.state
                    | {"revision": r.revision, "due_at": r.due_at, "active": r.skill in p.enabled_modules}
                    for r in rows
                ],
                "selected_skills": p.enabled_modules,
                "selected_mastered_senses": selected,
                "all_four_mastered_senses": all_four,
            }

    @app.get("/v1/study-plans")
    def plans(request: Request):
        actor = reader(request)
        with sessions.begin() as session:
            account(session, actor)
            p = Preferences.model_validate(prefs(session, actor).preferences)
            from packages.learning import build_plan, Candidate, UnfinishedWork, LearningState

            rows = session.scalars(select(ProgressRow).where(ProgressRow.account_id == actor.id)).all()
            cycles = session.scalars(
                select(CycleRow).where(
                    CycleRow.account_id == actor.id,
                    CycleRow.state.in_(["active", "ready", "paused", "pending"]),
                )
            ).all()
            entries = lexemes(session)
            known, known_prerequisites, neglected = selection_context(session, actor.id)
            requested = {
                row.sense_id
                for row in session.scalars(
                    select(QueueRow).where(QueueRow.account_id == actor.id, QueueRow.state == "queued")
                )
            }
            candidates = []
            pinned_dataset = next(
                (
                    (entry.frequency[0].dataset, entry.frequency[0].version)
                    for entry in entries
                    if entry.frequency and entry.language == p.language
                ),
                None,
            )
            for entry in entries:
                if not entry.frequency:
                    continue
                frequency = entry.frequency[0]
                if (frequency.dataset, frequency.version) != pinned_dataset:
                    continue
                for sense in entry.senses:
                    inventory = {
                        skill: eligible_assets(session, actor.id, sense.id, skill, settings)
                        for skill in SKILLS
                    }
                    intro = session.scalar(
                        select(IntroductionRow)
                        .where(
                            IntroductionRow.sense_id == sense.id,
                            IntroductionRow.status == "published",
                            IntroductionRow.demo.is_(False) if not settings.demo_content else True,
                        )
                        .limit(1)
                    )
                    candidates.append(
                        Candidate(
                            lexeme_id=entry.id,
                            sense_id=sense.id,
                            frequency_rank=frequency.rank,
                            frequency_dataset=frequency.dataset,
                            frequency_version=frequency.version,
                            approved_counts={
                                skill: len(inventory[skill]) if intro else 0 for skill in SKILLS
                            },
                            learner_requested=sense.id in requested,
                            support_sense_ids=tuple(
                                sorted(
                                    {
                                        support
                                        for values in inventory.values()
                                        for asset in values
                                        for support in asset.support_sense_ids
                                    }
                                )
                            ),
                        )
                    )
            histories = [LearningState.model_validate(r.state) for r in rows]
            unfinished = [
                UnfinishedWork(
                    cycle=Cycle(
                        id=c.id,
                        sense_id=c.sense_id,
                        required_modules=tuple(c.required_modules),
                        preference_revision=c.preference_revision,
                        policy_version=c.policy_version,
                        revision=c.revision,
                        state=c.state,
                    ),
                    remaining_seconds=300,
                )
                for c in cycles
            ]
            plan = build_plan(
                p,
                now(),
                histories,
                candidates,
                unfinished,
                known_prerequisites=known_prerequisites,
                neglected_senses=neglected,
                introduced_count=session.scalar(
                    select(func.count(func.distinct(CycleRow.sense_id))).where(
                        CycleRow.account_id == actor.id
                    )
                ),
                collected_introduced_count=session.scalar(
                    select(func.count(func.distinct(QueueRow.sense_id))).where(
                        QueueRow.account_id == actor.id, QueueRow.state == "introduced"
                    )
                ),
            )
            diagnostic = session.scalar(
                select(DiagnosticRow)
                .where(DiagnosticRow.account_id == actor.id)
                .order_by(DiagnosticRow.at.desc())
                .limit(1)
            )
            planned_new = {w.sense_id for w in plan.work if w.kind == "new"}
            due = [w.model_dump(mode="json") for w in plan.work if w.kind in {"review", "relearning"}]
            return plan.model_dump(mode="json") | {
                "starting_estimate": diagnostic.evidence.get("recommendation") if diagnostic else None,
                "daily_minutes": p.daily_minutes,
                "due": due,
                "due_count": len(due),
                "cycles": [
                    cycle_view(session, c, settings)
                    | {"requires_scope_confirmation": c.id in plan.mismatched_cycle_ids}
                    for c in cycles
                ],
                "candidates": [
                    e.model_dump(mode="json") for e in entries if any(s.id in planned_new for s in e.senses)
                ],
                "score": None,
            }

    @app.post("/v1/diagnostic")
    async def diagnostic(body: DiagnosticBody, request: Request):
        return await mutation(request, "diagnostic.create", body.model_dump())

    @app.post("/v1/diagnostic/{diagnostic_id}/responses")
    async def diagnostic_response(diagnostic_id: str, body: DiagnosticAnswerBody, request: Request):
        return await mutation(request, "diagnostic.response", body.model_dump(), diagnostic_id)

    @app.post("/v1/reports")
    async def report(body: ReportBody, request: Request):
        return await mutation(request, "report.create", body.model_dump())

    @app.post("/v1/sync")
    async def sync(body: SyncRequest, request: Request):
        actor = reader(request)
        ack = []
        for operation in body.operations:
            if abs(
                (operation.client_time - now()).total_seconds()
            ) > 86400 * 365 or operation.client_time > now() + timedelta(minutes=5):
                ack.append({"id": operation.id, "state": "rejected", "code": "invalid_client_time"})
                continue
            digest = hashlib.sha256(operation.model_dump_json().encode()).hexdigest()
            try:
                with sessions.begin() as session:
                    account(session, actor, True)
                    old = session.get(OperationRow, (actor.id, operation.id))
                    if old:
                        if old.payload_hash != digest:
                            fail("idempotency_conflict")
                        result = old.response
                    else:
                        payload = dict(operation.payload)
                        if operation.expected_revision is not None:
                            payload["expected_revision"] = operation.expected_revision
                        result = jsonable(
                            await operations.execute(
                                session,
                                actor,
                                operation.kind,
                                payload,
                                operation.resource_id,
                                event_time=operation.client_time,
                            )
                        )
                        session.add(
                            OperationRow(
                                account_id=actor.id, key=operation.id, payload_hash=digest, response=result
                            )
                        )
                        session.add(
                            OutboxRow(
                                account_id=actor.id,
                                resource_type=operation.kind,
                                resource_id=operation.resource_id or result.get("id", actor.id),
                            )
                        )
                    ack.append({"id": operation.id, "state": "acknowledged", "result": result})
            except HTTPException as exc:
                ack.append(
                    {
                        "id": operation.id,
                        "state": "conflict" if exc.status_code == 409 else "rejected",
                        "code": exc.detail,
                    }
                )
        try:
            cursor = 0 if not body.cursor else int(base64.urlsafe_b64decode(body.cursor).decode())
            if cursor < 0:
                raise ValueError()
        except Exception:
            fail("invalid_cursor", 422)
        with sessions() as session:
            changes = session.scalars(
                select(OutboxRow)
                .where(OutboxRow.account_id == actor.id, OutboxRow.sequence > cursor)
                .order_by(OutboxRow.sequence)
                .limit(500)
            ).all()
            new_cursor = max([cursor] + [r.sequence for r in changes])
            return {
                "acknowledgements": ack,
                "changes": [{"kind": r.resource_type, "resource_id": r.resource_id} for r in changes],
                "cursor": base64.urlsafe_b64encode(str(new_cursor).encode()).decode(),
                "has_more": len(changes) == 500,
            }

    @app.get("/v1/account/export")
    def account_export(request: Request):
        actor = reader(request)
        with sessions() as session:
            return export_account(session, actor.id)

    @app.post("/v1/account/deletion")
    async def account_deletion(request: Request):
        actor = identity(request)
        if not request.headers.get("Idempotency-Key"):
            fail("idempotency_key_required", 400)
        with sessions.begin() as session:
            row = session.scalar(select(Account).where(Account.id == actor.id).with_for_update())
            if not row or row.deleted:
                return {"state": "deleted", "identity_state": row.deletion_state if row else "unknown"}
            from services.api.app.media import MediaStore

            media = MediaStore(settings) if settings.media_bucket else None
            erase_account(session, actor.id, media, settings.auth_mode)
            return {
                "state": "deleted",
                "identity_state": row.deletion_state,
                "backup_expiry_days": 35,
                "provider_retention": "configured_provider_terms_apply; no persistent provider object IDs retained",
            }

    register_admin(app, mutation, reader, sessions, settings)
    register_media(app, mutation, reader, sessions, settings, operations)
    from services.api.app.dev_starter import register_dev_starter

    register_dev_starter(app, reader, settings)

    @app.get("/v1/admin/metrics", response_class=Response)
    def operational_metrics(request: Request):
        actor = reader(request)
        if "support" not in actor.roles:
            fail("forbidden", 403)
        metrics = app.state.metrics.render_prometheus()
        with sessions() as session:
            metrics += "# TYPE ll_jobs_current gauge\n"
            for model, kind in ((JobRow, "writing"), (ContentGenerationJobRow, "content_generation")):
                for state, count in session.execute(select(model.state, func.count()).group_by(model.state)):
                    if state in {
                        "queued",
                        "pending",
                        "running",
                        "failed",
                        "completed",
                        "cancelled",
                        "awaiting_approval",
                        "needs_review",
                        "validation_failed",
                    }:
                        metrics += f'll_jobs_current{{kind="{kind}",state="{state}"}} {count}\n'
        return Response(metrics, media_type="text/plain; version=0.0.4")

    from services.api.app.telemetry import Metrics, TelemetryMiddleware

    metrics = Metrics(route.path for route in app.routes)
    app.state.metrics = metrics
    from services.api.app.provider_metrics import MeteredAI

    operations.ai = MeteredAI(ai, metrics)
    app.add_middleware(TelemetryMiddleware, metrics=metrics)
    from services.api.app.body_limits import BodyLimitMiddleware

    app.add_middleware(BodyLimitMiddleware)
    return app


def register_admin(app, mutation, reader, sessions, settings):
    def require(actor, role):
        if role not in actor.roles:
            fail("forbidden", 403)

    @app.get("/v1/admin/session")
    def editorial_session(request: Request):
        actor = reader(request)
        if not actor.roles & {"editor", "reviewer", "publisher", "support"}:
            fail("forbidden", 403)
        return {"actor_id": actor.id, "roles": sorted(actor.roles)}

    @app.get("/v1/admin/assets")
    def admin_assets(request: Request):
        actor = reader(request)
        if not actor.roles & {"editor", "reviewer", "publisher", "support"}:
            fail("forbidden", 403)
        with sessions() as session:
            return [
                asset_model(r).model_dump(mode="json") | {"revision": r.revision}
                for r in session.scalars(select(AssetRow))
            ]

    @app.get("/v1/admin/introductions")
    def introductions_get(request: Request):
        actor = reader(request)
        if not actor.roles & {"editor", "reviewer", "publisher", "support"}:
            fail("forbidden", 403)
        with sessions() as session:
            return [
                {
                    "id": row.id,
                    "sense_id": row.sense_id,
                    "version": row.version,
                    "example": row.example,
                    "pronunciation_audio_key": row.pronunciation_audio_key,
                    "provenance": row.provenance,
                    "review": row.review,
                    "status": row.status,
                    "revision": row.revision,
                    "checksum": row.checksum,
                    "demo": row.demo,
                }
                for row in session.scalars(select(IntroductionRow))
            ]

    @app.get("/v1/admin/media/{key:path}")
    def editorial_media(key: str, request: Request):
        actor = reader(request)
        if not actor.roles & {"editor", "reviewer", "publisher", "support"}:
            fail("forbidden", 403)
        if not key.startswith("content/"):
            fail("not_found", 404)
        with sessions.begin() as session:
            referenced = (
                any(asset.audio_key == key for asset in all_assets(session))
                or session.scalar(
                    select(IntroductionRow).where(IntroductionRow.pronunciation_audio_key == key).limit(1)
                )
                is not None
            )
            if not referenced:
                fail("not_found", 404)
            if not settings.media_bucket:
                fail("object_storage_unavailable", 503)
            from services.api.app.media import MediaStore

            descriptor = MediaStore(settings).url(key)
            session.add(
                AuditRow(
                    actor_id=actor.id, action="editorial.audio.read", resource_id=key, reason="content review"
                )
            )
            return descriptor

    @app.post("/v1/admin/media")
    async def editorial_audio_upload(request: Request):
        mime = request.headers.get("Content-Type")
        if mime not in {"audio/mp4", "audio/wav", "audio/mpeg"}:
            fail("unsupported_audio_type", 415)
        audio = await request.body()
        if not audio or len(audio) > 8_000_000:
            fail("audio_size_invalid", 413)
        from services.api.app.media import inspect_audio, MediaStore

        duration = inspect_audio(audio, mime)
        digest = hashlib.sha256(audio).hexdigest()
        extension = {"audio/mp4": "m4a", "audio/wav": "wav", "audio/mpeg": "mp3"}[mime]
        key = f"content/{digest}.{extension}"

        async def handle(session, actor):
            require(actor, "editor")
            if not settings.media_bucket:
                fail("object_storage_unavailable", 503)
            store = MediaStore(settings)
            store.put(key, audio, mime)
            session.add(
                AuditRow(
                    actor_id=actor.id,
                    action="editorial.audio.upload",
                    resource_id=key,
                    reason="immutable checksum-addressed audio",
                )
            )
            return {"audio_key": key, "checksum": digest, "duration_seconds": duration}

        return await mutation(request, "admin.audio.upload", {"sha256": digest, "mime": mime}, key, handle)

    @app.post("/v1/admin/introductions")
    async def introduction_import(body: IntroductionImportBody, request: Request):
        async def handle(session, actor):
            require(actor, "editor")
            sense = session.scalar(select(SenseRow).where(SenseRow.id == body.sense_id).with_for_update())
            if not sense:
                fail("sense_not_found", 422)
            if session.get(IntroductionRow, body.id) or session.scalar(
                select(IntroductionRow.id).where(
                    IntroductionRow.sense_id == body.sense_id, IntroductionRow.version == body.version
                )
            ):
                fail("immutable_introduction_exists")
            if not body.provenance.get("source") or not body.provenance.get("license"):
                fail("provenance_required", 422)
            if body.pronunciation_audio_key and not body.pronunciation_audio_key.startswith("content/"):
                fail("invalid_audio_namespace", 422)
            checksum = hashlib.sha256(body.model_dump_json().encode()).hexdigest()
            row = IntroductionRow(**body.model_dump(), checksum=checksum, status="draft")
            session.add(row)
            session.flush()
            session.add(
                AuditRow(
                    actor_id=actor.id,
                    action="introduction.import",
                    resource_id=row.id,
                    reason="dedicated introduction draft",
                )
            )
            return {"id": row.id, "state": row.status, "revision": row.revision, "checksum": row.checksum}

        return await mutation(request, "admin.introduction.import", body.model_dump(), handler=handle)

    @app.post("/v1/admin/introductions/{introduction_id}/{action}")
    async def introduction_action(introduction_id: str, action: str, body: AdminActionBody, request: Request):
        async def handle(session, actor):
            row = session.scalar(
                select(IntroductionRow).where(IntroductionRow.id == introduction_id).with_for_update()
            )
            if not row:
                fail("not_found", 404)
            revision(row, body.expected_revision)
            if action == "review":
                require(actor, "reviewer")
                require(actor, "mandarin_reviewer")
                review = body.review or {}
                if (
                    row.status != "draft"
                    or review.get("reviewer_id") != actor.id
                    or review.get("checksum") != row.checksum
                    or review.get("approved") is not True
                ):
                    fail("qualified_review_required", 422)
                if any(
                    row.example in asset.text or asset.text in row.example for asset in all_assets(session)
                ):
                    fail("introduction_overlaps_assessment", 422)
                row.status = "reviewed"
                row.review = review
            elif action == "publish":
                require(actor, "publisher")
                if row.status != "reviewed" or row.demo or not row.review:
                    fail("reviewed_production_introduction_required", 422)
                if any(
                    row.example in asset.text or asset.text in row.example for asset in all_assets(session)
                ):
                    fail("introduction_overlaps_assessment", 422)
                row.status = "published"
            elif action == "withdraw":
                require(actor, "publisher")
                if not body.reason:
                    fail("reason_required", 422)
                row.status = "withdrawn"
            else:
                fail("unsupported_operation", 422)
            row.revision += 1
            session.add(
                AuditRow(
                    actor_id=actor.id,
                    action=f"introduction.{action}",
                    resource_id=row.id,
                    reason=body.reason or action,
                )
            )
            return {"id": row.id, "state": row.status, "revision": row.revision}

        return await mutation(
            request, f"admin.introduction.{action}", body.model_dump(), introduction_id, handle
        )

    @app.post("/v1/admin/catalog/import")
    async def catalog_import(body: CatalogImportBody, request: Request):
        async def handle(session, actor):
            require(actor, "editor")
            from content.catalog import Catalog

            production = settings.environment in {"staging", "production"}
            if production or body.frequency_datasets or body.frameworks:
                CurriculumImport(**body.model_dump(), production=production)
            elif any(entry.provenance.get("license") != "project-development-only" for entry in body.entries):
                fail("source_manifests_required", 422)
            for kind, sources in (("frequency", body.frequency_datasets), ("framework", body.frameworks)):
                for source in sources:
                    source_id = source.id if kind == "frequency" else source.framework
                    version = source.version if kind == "frequency" else source.edition
                    key = (kind, source_id, version)
                    stored = session.get(SourceManifestRow, key)
                    payload = source.model_dump(mode="json")
                    if stored and stored.payload != payload:
                        fail("immutable_source_manifest_conflict")
                    if not stored:
                        session.add(
                            SourceManifestRow(
                                kind=kind,
                                source_id=source_id,
                                version=version,
                                payload=payload,
                                reviewed_actor_id=actor.id,
                            )
                        )
            catalog = Catalog(lexemes(session))
            catalog.import_lexemes(body.entries)
            for entry in body.entries:
                row = session.get(LexemeRow, entry.id)
                if row is None:
                    row = LexemeRow(
                        id=entry.id,
                        language=entry.language,
                        form=entry.form,
                        attributes=entry.model_dump(mode="json"),
                    )
                    session.add(row)
                    session.flush()
                else:
                    original = Lexeme.model_validate(row.attributes)
                    if not {sense.id for sense in original.senses} <= {sense.id for sense in entry.senses}:
                        fail("historical_sense_removal_requires_migration", 422)
                    row.form = entry.form
                    row.attributes = entry.model_dump(mode="json")
                for sense in entry.senses:
                    stored = session.get(SenseRow, sense.id)
                    if stored and stored.lexeme_id != entry.id:
                        fail("sense_identity_conflict", 422)
                    if stored:
                        stored.meaning = sense.meaning
                        stored.common = sense.common
                        stored.patterns = sense.usage_patterns
                    else:
                        session.add(
                            SenseRow(
                                id=sense.id,
                                lexeme_id=entry.id,
                                meaning=sense.meaning,
                                common=sense.common,
                                patterns=sense.usage_patterns,
                            )
                        )
            from services.api.app.seed import persist_lexical_relations

            session.flush()
            for entry in body.entries:
                persist_lexical_relations(session, entry)
            session.add(
                AuditRow(
                    actor_id=actor.id,
                    action="catalog.import",
                    resource_id="catalog",
                    reason=f"Imported {len(body.entries)} versioned lexical entries",
                )
            )
            return {"state": "imported", "lexeme_ids": [entry.id for entry in body.entries]}

        return await mutation(request, "admin.catalog.import", body.model_dump(), handler=handle)

    @app.post("/v1/admin/assets/import")
    async def admin_import(body: AssetImportBody, request: Request):
        async def handle(session, actor):
            require(actor, "editor")
            asset = body.asset
            if asset.audio_key and not asset.audio_key.startswith("content/"):
                fail("invalid_audio_namespace", 422)
            if asset.status != "draft":
                fail("import_requires_draft", 422)
            if session.get(AssetRow, asset.id):
                fail("immutable_asset_exists")
            if not session.get(SenseRow, asset.sense_id):
                fail("sense_not_found", 422)
            row = AssetRow(
                id=asset.id,
                version=asset.version,
                family_id=asset.family_id,
                sense_id=asset.sense_id,
                skill=asset.skill,
                status=asset.status,
                demo=asset.demo,
                payload=asset.model_dump(mode="json"),
            )
            session.add(row)
            session.add(
                AuditRow(
                    actor_id=actor.id, action="content.import", resource_id=asset.id, reason="imported draft"
                )
            )
            return {"id": asset.id, "state": "draft", "revision": 0}

        return await mutation(request, "admin.import", body.model_dump(), handler=handle)

    @app.post("/v1/admin/assets/{asset_id}/{action}")
    async def admin_action(asset_id: str, action: str, body: AdminActionBody, request: Request):
        async def handle(session, actor):
            from content.workflow import transition, ReviewRecord
            from content.validation import validate_asset

            row = session.scalar(select(AssetRow).where(AssetRow.id == asset_id).with_for_update())
            if not row:
                fail("not_found", 404)
            revision(row, body.expected_revision)
            review = ReviewRecord(**body.review) if body.review else None
            if action == "publish":
                stored = session.scalar(
                    select(EditorialReviewRow)
                    .where(EditorialReviewRow.asset_id == asset_id)
                    .order_by(EditorialReviewRow.at.desc())
                    .limit(1)
                )
                if not stored:
                    fail("review_required", 422)
                review = ReviewRecord(**stored.payload)
            if action == "review" and review:
                session.add(
                    EditorialReviewRow(
                        id=review.id, asset_id=asset_id, reviewer_id=actor.id, payload=body.review
                    )
                )
            available_audio = set()
            if settings.media_bucket and asset_model(row).audio_key:
                from services.api.app.media import MediaStore

                try:
                    MediaStore(settings).url(asset_model(row).audio_key)
                    available_audio.add(asset_model(row).audio_key)
                except Exception:
                    pass
            errors = (
                validate_asset(asset_model(row), lexemes(session), available_audio_keys=available_audio)
                if action in {"validate", "publish"}
                else None
            )
            if action in {"validate", "publish"}:
                if any(
                    intro.example in asset_model(row).text or asset_model(row).text in intro.example
                    for intro in session.scalars(
                        select(IntroductionRow).where(IntroductionRow.status == "published")
                    )
                ):
                    errors = list(errors or []) + ["asset_overlaps_introduction"]
            if action == "validate" and errors:
                require(actor, "editor")
                if row.status not in {"draft", "validated"}:
                    fail("immutable_published_content", 422)
                session.add(
                    AuditRow(
                        actor_id=actor.id,
                        action="content.validation_failed",
                        resource_id=asset_id,
                        reason=",".join(errors),
                    )
                )
                return row.payload | {
                    "id": row.id,
                    "status": row.status,
                    "revision": row.revision,
                    "state": "validation_failed",
                    "validation_errors": errors,
                }
            updated, audit = transition(
                asset_model(row),
                action,
                actor.id,
                set(actor.roles),
                review=review,
                reason=body.reason,
                validation_errors=errors,
            )
            if action in {"withdraw", "quarantine"}:
                affected = session.scalars(select(AttemptRow).where(AttemptRow.asset_id == row.id)).all()
                for learner_id in sorted({attempt.account_id for attempt in affected}):
                    session.scalar(select(Account).where(Account.id == learner_id).with_for_update())
                for attempt in affected:
                    if attempt.state in {"active", "reserved"}:
                        attempt.state = "unavailable"
                        attempt.revision += 1
                    elif attempt.canonical:
                        assessments = session.scalars(
                            select(AssessmentRow).where(
                                AssessmentRow.cycle_id == attempt.cycle_id,
                                AssessmentRow.skill == attempt.skill,
                            )
                        ).all()
                        for assessment in assessments:
                            report = session.scalar(
                                select(ReportRow).where(
                                    ReportRow.resource_id == assessment.id,
                                    ReportRow.kind == "assessment",
                                    ReportRow.state == "open",
                                )
                            )
                            if not report:
                                session.add(
                                    ReportRow(
                                        account_id=attempt.account_id,
                                        kind="assessment",
                                        resource_id=assessment.id,
                                        reason=f"Content {row.id} {action}: qualified assessment investigation required",
                                    )
                                )
            row.status = updated.status
            row.payload = updated.model_dump(mode="json")
            row.revision += 1
            session.add(
                AuditRow(
                    actor_id=actor.id,
                    action=f"content.{action}",
                    resource_id=asset_id,
                    reason=body.reason or action,
                )
            )
            return updated.model_dump(mode="json") | {"revision": row.revision, "validation_errors": errors}

        return await mutation(request, f"admin.{action}", body.model_dump(), asset_id, handle)

    @app.get("/v1/admin/reports")
    def admin_reports(request: Request):
        actor = reader(request)
        require(actor, "support")
        with sessions.begin() as session:
            rows = session.scalars(select(ReportRow)).all()
            session.add(
                AuditRow(
                    actor_id=actor.id,
                    action="support.reports.read",
                    resource_id="reports",
                    reason="support investigation",
                )
            )
            return [
                {
                    "id": r.id,
                    "kind": r.kind,
                    "resource_id": r.resource_id,
                    "state": r.state,
                    "reason": r.reason,
                    "revision": 0,
                }
                for r in rows
            ]

    @app.post("/v1/admin/reports/{report_id}/resolve")
    async def resolve_report(report_id: str, body: AdminActionBody, request: Request):
        async def handle(session, actor):
            require(actor, "support")
            row = session.get(ReportRow, report_id)
            if not row:
                fail("not_found", 404)
            learner = session.scalar(select(Account).where(Account.id == row.account_id).with_for_update())
            if not learner or learner.deleted:
                fail("not_found", 404)
            row = session.scalar(
                select(ReportRow)
                .where(ReportRow.id == report_id)
                .with_for_update()
                .execution_options(populate_existing=True)
            )
            if not row:
                fail("not_found", 404)
            if row.state != "open" or body.expected_revision != 0:
                fail("revision_conflict")
            if not body.reason:
                fail("reason_required", 422)
            if body.corrected_evidence or body.invalidate:
                require(actor, "assessment_reviewer")
                previous = session.get(AssessmentRow, row.resource_id)
                if row.kind != "assessment" or not previous:
                    fail("unsupported_correction", 422)
                cycle = session.get(CycleRow, previous.cycle_id)
                if body.invalidate:
                    result = ModuleResult(skill=previous.skill, validity=Validity.invalid)
                    record_module(
                        session, cycle, result, {"reason_code": "assessment_invalidated"}, correction=True
                    )
                else:
                    if previous.skill != "writing":
                        fail("unsupported_correction", 422)
                    evidence = body.corrected_evidence
                    submission = session.get(WritingRow, evidence.submission_id)
                    if not submission or submission.cycle_id != cycle.id or not submission.text:
                        fail("retained_evidence_unavailable", 422)
                    from packages.ai_adapters.evidence import validate_writing
                    from packages.learning import score_writing

                    validate_writing(submission.text, evidence, submission.id)
                    result = score_writing(evidence.content_score, evidence.usage_score, evidence.validity)
                    record_module(session, cycle, result, evidence.model_dump(mode="json"), correction=True)
                finalize(session, cycle)
            row.state = "resolved"
            session.add(
                AuditRow(actor_id=actor.id, action="report.resolve", resource_id=row.id, reason=body.reason)
            )
            return {"id": row.id, "state": row.state, "revision": 1}

        return await mutation(request, "admin.report.resolve", body.model_dump(), report_id, handle)

    @app.get("/v1/admin/reports/{report_id}")
    def inspect_report(report_id: str, request: Request):
        actor = reader(request)
        require(actor, "assessment_reviewer")
        with sessions.begin() as session:
            row = session.get(ReportRow, report_id)
            if not row:
                fail("not_found", 404)
            learner = session.scalar(select(Account).where(Account.id == row.account_id).with_for_update())
            if not learner or learner.deleted:
                fail("not_found", 404)
            # Deletion may have committed while acquiring the learner lock.
            session.expire(row)
            row = session.get(ReportRow, report_id)
            if not row:
                fail("not_found", 404)
            assessment = session.get(AssessmentRow, row.resource_id) if row.kind == "assessment" else None
            session.add(
                AuditRow(
                    actor_id=actor.id,
                    action="support.retained_evidence.read",
                    resource_id=report_id,
                    reason="reported assessment investigation",
                )
            )
            return {
                "id": row.id,
                "kind": row.kind,
                "state": row.state,
                "assessment": assessment.evidence if assessment else None,
                "result": assessment.result if assessment else None,
                "resource_id": row.resource_id,
                "reason": row.reason,
            }

    @app.get("/v1/admin/generation-jobs")
    def generation_jobs(request: Request):
        actor = reader(request)
        require(actor, "editor")
        with sessions() as session:
            return [
                {
                    "id": r.id,
                    "brief": r.brief,
                    "state": r.state,
                    "revision": r.revision,
                    "attempts": r.attempts,
                    "result_asset_id": r.result_asset_id,
                    "error_code": r.error_code,
                }
                for r in session.scalars(select(ContentGenerationJobRow))
            ]

    @app.post("/v1/admin/generation-jobs")
    async def generation_create(body: GenerationBody, request: Request):
        async def handle(session, actor):
            require(actor, "editor")
            from content.generation import GenerationBrief

            job_id = uid()
            brief = GenerationBrief.model_validate(body.brief | {"approved_job_id": job_id})
            if not session.get(SenseRow, brief.sense_id):
                fail("sense_not_found", 422)
            row = ContentGenerationJobRow(id=job_id, actor_id=actor.id, brief=brief.model_dump(mode="json"))
            session.add(row)
            session.flush()
            return {"id": row.id, "state": row.state, "revision": row.revision}

        return await mutation(request, "admin.generation.create", body.model_dump(), handler=handle)

    @app.post("/v1/admin/generation-jobs/{job_id}/approve")
    async def generation_approve(job_id: str, body: AdminActionBody, request: Request):
        async def handle(session, actor):
            require(actor, "publisher")
            row = session.scalar(
                select(ContentGenerationJobRow).where(ContentGenerationJobRow.id == job_id).with_for_update()
            )
            if not row:
                fail("not_found", 404)
            revision(row, body.expected_revision)
            if row.state != "awaiting_approval":
                fail("job_not_approvable")
            row.state = "queued"
            row.approved_by = actor.id
            row.revision += 1
            session.add(
                AuditRow(
                    actor_id=actor.id, action="generation.approved", resource_id=row.id, reason=body.reason
                )
            )
            return {"id": row.id, "state": row.state, "revision": row.revision}

        return await mutation(request, "admin.generation.approve", body.model_dump(), job_id, handle)


def register_media(app, mutation, reader, sessions, settings, operations):
    @app.post("/v1/conversations/{conversation_id}/audio")
    async def audio_upload(conversation_id: str, request: Request):
        if request.headers.get("Content-Type") not in {"audio/mp4", "audio/wav", "audio/mpeg"}:
            fail("unsupported_audio_type", 415)
        if request.headers.get("X-Microphone-Consent") != "true":
            fail("consent_required", 403)
        try:
            duration = float(request.headers.get("X-Audio-Duration-Seconds", "0"))
        except ValueError:
            fail("invalid_audio_duration", 422)
        audio = await request.body()
        if not audio or len(audio) > 8_000_000:
            fail("audio_size_invalid", 413)
        from services.api.app.media import inspect_audio

        duration = inspect_audio(audio, request.headers["Content-Type"], duration)
        digest = hashlib.sha256(audio).hexdigest()

        async def handle(session, actor):
            operations.require_consent(session, actor, True)
            owned(session, ConversationRow, conversation_id, actor)
            if not settings.media_bucket:
                fail("object_storage_unavailable", 503)
            from services.api.app.media import MediaStore

            key = f"learners/{actor.id}/{conversation_id}/{digest}"
            MediaStore(settings).put(key, audio, request.headers["Content-Type"])
            session.add(
                MediaRow(
                    account_id=actor.id,
                    object_key=key,
                    expires_at=now() + timedelta(hours=23, minutes=30),
                    mime=request.headers["Content-Type"],
                    duration_seconds=duration,
                    checksum=digest,
                )
            )
            return {"audio_key": key, "checksum": digest}

        return await mutation(request, "audio.upload", {"sha256": digest}, conversation_id, handle)

    @app.post("/v1/diagnostic/{diagnostic_id}/audio")
    async def diagnostic_audio(diagnostic_id: str, request: Request):
        mime = request.headers.get("Content-Type")
        if mime not in {"audio/mp4", "audio/wav", "audio/mpeg"}:
            fail("unsupported_audio_type", 415)
        if request.headers.get("X-Microphone-Consent") != "true":
            fail("consent_required", 403)
        audio = await request.body()
        if not audio or len(audio) > 8_000_000:
            fail("audio_size_invalid", 413)
        from services.api.app.media import inspect_audio, MediaStore

        duration = inspect_audio(audio, mime)
        digest = hashlib.sha256(audio).hexdigest()

        async def handle(session, actor):
            operations.require_consent(session, actor, True)
            diagnostic = owned(session, DiagnosticRow, diagnostic_id, actor)
            if "speaking" not in diagnostic.scope:
                fail("module_not_required", 422)
            if not settings.media_bucket:
                fail("object_storage_unavailable", 503)
            key = f"learners/{actor.id}/diagnostic-{diagnostic.id}/{digest}"
            MediaStore(settings).put(key, audio, mime)
            if not session.scalar(select(MediaRow).where(MediaRow.object_key == key)):
                session.add(
                    MediaRow(
                        account_id=actor.id,
                        object_key=key,
                        mime=mime,
                        duration_seconds=duration,
                        checksum=digest,
                        expires_at=now() + timedelta(hours=23, minutes=30),
                    )
                )
            return {"audio_key": key, "checksum": digest}

        return await mutation(request, "diagnostic.audio", {"sha256": digest}, diagnostic_id, handle)

    @app.post("/v1/conversations/{conversation_id}/speech")
    async def tutor_speech(conversation_id: str, body: RevisionAction, request: Request):
        async def handle(session, actor):
            operations.require_consent(session, actor)
            row = owned(session, ConversationRow, conversation_id, actor)
            if row.state["revision"] != body.expected_revision:
                fail("revision_conflict")
            prompt = row.state.get("prompt", "")
            if not prompt:
                fail("prompt_unavailable", 422)
            if not settings.media_bucket:
                fail("object_storage_unavailable", 503)
            audio = await operations.ai.synthesize(prompt)
            from services.api.app.media import MediaStore

            store = MediaStore(settings)
            digest = hashlib.sha256(audio).hexdigest()
            key = f"learners/{actor.id}/{conversation_id}/tutor-{digest}.mp3"
            store.put(key, audio, "audio/mpeg")
            if not session.scalar(select(MediaRow).where(MediaRow.object_key == key)):
                session.add(
                    MediaRow(
                        account_id=actor.id,
                        object_key=key,
                        mime="audio/mpeg",
                        duration_seconds=0,
                        checksum=digest,
                        expires_at=now() + timedelta(hours=23, minutes=30),
                    )
                )
            return store.url(key) | {"audio_key": key, "checksum": digest}

        return await mutation(request, "conversation.speech", body.model_dump(), conversation_id, handle)

    if settings.structural_audio:

        @app.get("/v1/test-media/tone-v1.wav", response_class=Response)
        def test_media(request: Request):
            reader(request)
            from content.testing import structural_tone_wav

            return Response(
                structural_tone_wav(environment=settings.environment, enabled=settings.structural_audio),
                media_type="audio/wav",
                headers={"X-Content-Notice": "Structural audio test, not Mandarin"},
            )

    @app.get("/v1/media/{key:path}")
    def media_url(key: str, request: Request):
        actor = reader(request)
        if key == "structural-test/tone-v1.wav" and settings.structural_audio:
            from content.testing import structural_tone_wav

            data = structural_tone_wav(environment=settings.environment, enabled=settings.structural_audio)
            return {
                "url": str(request.base_url) + "v1/test-media/tone-v1.wav",
                "checksum": hashlib.sha256(data).hexdigest(),
                "expires_in": 300,
                "requires_authorization": True,
                "notice": "Structural audio test, not Mandarin",
            }
        with sessions() as session:
            row = session.scalar(
                select(MediaRow).where(
                    MediaRow.account_id == actor.id, MediaRow.object_key == key, MediaRow.deleted.is_(False)
                )
            )
            published = key.startswith("content/") and any(
                a.audio_key == key
                for a in all_assets(session)
                if a.status == "published" and (settings.demo_content or not a.demo)
            )
            if not published and key.startswith("content/"):
                published = (
                    session.scalar(
                        select(IntroductionRow)
                        .where(
                            IntroductionRow.pronunciation_audio_key == key,
                            IntroductionRow.status == "published",
                        )
                        .limit(1)
                    )
                    is not None
                )
            if not row and not published:
                fail("not_found", 404)
        if not settings.media_bucket:
            fail("object_storage_unavailable", 503)
        from services.api.app.media import MediaStore

        descriptor = MediaStore(settings).url(key)
        if row and row.checksum:
            descriptor["checksum"] = row.checksum
        return descriptor


app = create_app()
