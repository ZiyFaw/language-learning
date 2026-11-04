"""Versioned REST application. PostgreSQL is authoritative; providers supply evidence only."""
import base64
import hashlib
import json
import uuid
from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Request, Header, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import select, func, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from packages.contracts.models import *
from services.api.app.config import Settings
from services.api.app.auth import Authenticator
from services.api.app.db import *
from services.api.app.service import *
from services.api.app.privacy import export_account,erase_account

class RevisionBody(BaseModel):
    model_config=ConfigDict(extra="forbid")
    expected_revision:int=Field(ge=0)
    continue_original:bool=False
class ExposureBody(BaseModel):
    model_config=ConfigDict(extra="forbid")
    sense_id:str
    asset_id:str|None=None
    kind:Literal["served","consumed","introduction"]
class ReportBody(BaseModel):
    kind:Literal["content","assessment"]
    resource_id:str
    reason:str=Field(max_length=4000)
class DiagnosticBody(BaseModel):
    self_report:Literal["beginner","returning"]
class AssetImportBody(BaseModel):
    asset:Asset
class AdminActionBody(BaseModel):
    expected_revision:int=Field(ge=0)
    reason:str=""
    review:dict|None=None
    corrected_evidence:WritingEvidence|None=None
class ResourceView(BaseModel):
    model_config=ConfigDict(extra="allow")
    id:str
class AttemptView(ResourceView):
    cycle_id:str
    skill:Skill
    asset_id:str
    slot:int
    revision:int
    state:str
    assisted:bool
    canonical:bool
    answers:list[int|None]|None
    score:Score|None
class CycleView(ResourceView):
    sense_id:str
    required_modules:list[Skill]
    preference_revision:int
    policy_version:str
    revision:int
    state:str
    results:list[ModuleResult]
    result:dict|None
    assets:list[Asset]
class ConversationView(ResourceView):
    mode:str
    cycle_id:str|None
    sense_id:str|None
    revision:int
    state:str
    prompt:str
    opportunity_id:str
    success_count:int
    assessable_count:int
    feedback:str
    summary:dict
class WritingView(ResourceView):
    cycle_id:str
    state:str
    job_id:str|None
    revision_of:str|None
    assessment:WritingEvidence|None
class PausedPlan(BaseModel):
    state:Literal["paused"]="paused"
    cycle:None=None
    score:None=None


def create_app(settings=None,engine=None,ai=None):
    settings=settings or Settings.from_env()
    if engine is None: engine,sessions=database(settings.database_url)
    else: sessions=sessionmaker(engine,expire_on_commit=False)
    if ai is None:
        from packages.ai_adapters.service import AIService
        ai=AIService()
    if settings.environment in {"staging","production"} and ai.config.provider=="mock":
        raise ValueError("Deployed API cannot use mock AI")
    auth=Authenticator(settings)
    operations=Operations(settings,ai)
    app=FastAPI(title="Language Learning",version=CONTRACT_VERSION)
    app.state.settings=settings;app.state.sessions=sessions;app.state.engine=engine;app.state.operations=operations

    @app.middleware("http")
    async def correlation(request,call_next):
        request.state.correlation_id=str(uuid.uuid4())
        response=await call_next(request)
        response.headers["X-Request-ID"]=request.state.correlation_id
        response.headers["Cache-Control"]="no-store"
        return response

    @app.exception_handler(HTTPException)
    async def http_error(request,exc):
        return JSONResponse(status_code=exc.status_code,content=Error(code=str(exc.detail),
            message=str(exc.detail).replace("_"," "),retryable=exc.status_code>=500,
            correlation_id=request.state.correlation_id).model_dump())
    @app.exception_handler(RequestValidationError)
    async def validation_error(request,exc):
        # Do not echo learner submissions, token headers or validation input.
        return JSONResponse(status_code=422,content=Error(code="invalid_request",message="Request did not match contract",
            correlation_id=request.state.correlation_id).model_dump())
    @app.exception_handler(PermissionError)
    async def permission_error(request,exc):return await http_error(request,HTTPException(403,"forbidden"))
    @app.exception_handler(ValueError)
    async def value_error(request,exc):
        return JSONResponse(status_code=422,content=Error(code="invalid_operation",message="Operation could not be validated",
            correlation_id=request.state.correlation_id).model_dump())
    try:
        from packages.ai_adapters.types import ConversationConflict,ProviderError
        @app.exception_handler(ConversationConflict)
        async def conversation_error(request,exc):
            return await http_error(request,HTTPException(409,"conversation_conflict"))
        @app.exception_handler(ProviderError)
        async def provider_error(request,exc):
            return await http_error(request,HTTPException(503,exc.code))
    except ImportError: pass

    def identity(request):return auth.authenticate(request.headers.get("Authorization"))
    def account(session,actor,lock=False):
        if engine.dialect.name=="postgresql":
            session.execute(pg_insert(Account).values(id=actor.id,subject=actor.subject).on_conflict_do_nothing(index_elements=[Account.id]))
        elif session.get(Account,actor.id) is None:
            session.add(Account(id=actor.id,subject=actor.subject));session.flush()
        query=select(Account).where(Account.id==actor.id)
        if lock:query=query.with_for_update()
        row=session.scalar(query)
        if row.deleted:fail("account_deleted",403)
        return row

    async def mutation(request,kind,payload,resource_id=None,handler=None):
        actor=identity(request);key=request.headers.get("Idempotency-Key","")
        if not key or len(key)>150 or not key.isascii():fail("idempotency_key_required",400)
        digest=hashlib.sha256(json.dumps({"kind":kind,"payload":payload,"resource_id":resource_id},sort_keys=True,
            separators=(",",":"),default=str).encode()).hexdigest()
        with sessions.begin() as session:
            account(session,actor,True)
            old=session.get(OperationRow,(actor.id,key))
            if old:
                if old.payload_hash!=digest:fail("idempotency_conflict")
                return old.response
            if kind.startswith(("conversation.","writing.")):
                recent=session.scalar(select(func.count()).select_from(OperationRow).where(OperationRow.account_id==actor.id,
                    OperationRow.created_at>now()-timedelta(minutes=1)))
                if recent>=60:fail("rate_limited",429)
            result=await handler(session,actor) if handler else await operations.execute(session,actor,kind,payload,resource_id)
            result=jsonable(result)
            session.add(OperationRow(account_id=actor.id,key=key,payload_hash=digest,response=result))
            session.add(OutboxRow(account_id=actor.id,resource_type=kind,resource_id=resource_id or result.get("id",actor.id)))
            return result

    def reader(request):
        actor=identity(request)
        return actor

    @app.get("/health/live")
    def health_live():return {"status":"ok","contract_version":CONTRACT_VERSION}
    @app.get("/health/ready")
    def health_ready():
        with engine.connect() as connection:connection.execute(text("SELECT 1"))
        return {"status":"ready"}
    @app.get("/v1/profile")
    @app.get("/v1/preferences",response_model=Preferences)
    def get_preferences(request:Request):
        actor=reader(request)
        with sessions.begin() as session:
            account(session,actor,True);return prefs(session,actor).preferences
    @app.patch("/v1/preferences",response_model=Preferences)
    async def update_preferences(body:PreferencesUpdate,request:Request):
        return await mutation(request,"preferences.update",body.model_dump(exclude_unset=True))
    @app.get("/v1/catalog",response_model=list[Lexeme])
    def catalog(request:Request,q:str="",hsk_edition:str|None=None,level:str|None=None,max_rank:int|None=None):
        reader(request)
        from content.catalog import Catalog
        with sessions() as session:return Catalog(lexemes(session)).search(q,hsk_edition=hsk_edition,level=level,max_rank=max_rank)
    @app.get("/v1/lexemes/{lexeme_id}",response_model=Lexeme)
    def lexeme(lexeme_id:str,request:Request):
        reader(request)
        with sessions() as session:
            row=session.get(LexemeRow,lexeme_id)
            if not row:fail("not_found",404)
            return row.attributes
    @app.get("/v1/content/{asset_id}",response_model=Asset)
    def content(asset_id:str,request:Request):
        reader(request)
        with sessions() as session:
            row=session.get(AssetRow,asset_id)
            if not row or not content_allowed(row,settings):fail("content_unavailable",404)
            return asset_model(row)
    @app.post("/v1/cycles",response_model=CycleView|PausedPlan)
    async def create_cycle(body:CycleCreate,request:Request):return await mutation(request,"cycle.create",body.model_dump())
    @app.get("/v1/cycles/{cycle_id}",response_model=CycleView)
    def get_cycle(cycle_id:str,request:Request):
        actor=reader(request)
        with sessions() as session:return cycle_view(session,owned(session,CycleRow,cycle_id,actor),settings)
    @app.post("/v1/cycles/{cycle_id}/resume",response_model=CycleView)
    async def resume_cycle(cycle_id:str,body:RevisionBody,request:Request):
        return await mutation(request,"cycle.resume",body.model_dump(),cycle_id)
    @app.post("/v1/cycles/{cycle_id}/stop",response_model=CycleView)
    async def stop_cycle(cycle_id:str,body:RevisionAction,request:Request):
        return await mutation(request,"cycle.stop",body.model_dump(),cycle_id)
    @app.post("/v1/cycles/{cycle_id}/pause",response_model=CycleView)
    async def pause_cycle(cycle_id:str,body:RevisionAction,request:Request):
        return await mutation(request,"cycle.pause",body.model_dump(),cycle_id)
    @app.post("/v1/attempts",response_model=AttemptView)
    async def create_attempt(body:AttemptCreate,request:Request):return await mutation(request,"attempt.create",body.model_dump())
    @app.get("/v1/attempts/{attempt_id}",response_model=AttemptView)
    def get_attempt(attempt_id:str,request:Request):
        actor=reader(request)
        with sessions() as session:return attempt_view(owned(session,AttemptRow,attempt_id,actor))
    @app.post("/v1/attempts/{attempt_id}/answers",response_model=AttemptView)
    async def submit_answers(attempt_id:str,body:AnswerSubmit,request:Request):
        return await mutation(request,"attempt.answers",body.model_dump(),attempt_id)
    @app.post("/v1/attempts/{attempt_id}/assistance",response_model=AttemptView)
    async def reveal(attempt_id:str,body:RevisionAction,request:Request):
        return await mutation(request,"attempt.assistance",body.model_dump(),attempt_id)
    @app.post("/v1/exposures")
    async def exposure(body:ExposureBody,request:Request):return await mutation(request,"exposure.create",body.model_dump())
    @app.post("/v1/vocabulary-queue")
    async def queue_add(body:QueueAdd,request:Request):return await mutation(request,"queue.add",body.model_dump())
    @app.get("/v1/vocabulary-queue")
    def queue_get(request:Request):
        actor=reader(request)
        with sessions() as session:
            return [{"id":r.id,"lexeme_id":r.lexeme_id,"sense_id":r.sense_id,"asset_id":r.asset_id,"span":r.span,"state":r.state}
                for r in session.scalars(select(QueueRow).where(QueueRow.account_id==actor.id))]
    @app.post("/v1/conversations",response_model=ConversationView)
    async def conversation_start(body:ConversationCreate,request:Request):
        return await mutation(request,"conversation.create",body.model_dump())
    @app.get("/v1/conversations/{conversation_id}",response_model=ConversationView)
    def conversation_get(conversation_id:str,request:Request):
        actor=reader(request)
        with sessions() as session:return conversation_view(owned(session,ConversationRow,conversation_id,actor))
    @app.post("/v1/conversations/{conversation_id}/turns",response_model=ConversationView)
    async def conversation_turn(conversation_id:str,body:TurnSubmit,request:Request):
        return await mutation(request,"conversation.turn",body.model_dump(),conversation_id)
    @app.post("/v1/conversations/{conversation_id}/end",response_model=ConversationView)
    async def conversation_end(conversation_id:str,body:RevisionAction,request:Request):
        return await mutation(request,"conversation.end",body.model_dump(),conversation_id)
    @app.post("/v1/conversations/{conversation_id}/pause",response_model=ConversationView)
    async def conversation_pause(conversation_id:str,body:RevisionAction,request:Request):
        return await mutation(request,"conversation.pause",body.model_dump(),conversation_id)
    @app.post("/v1/conversations/{conversation_id}/resume",response_model=ConversationView)
    async def conversation_resume(conversation_id:str,body:RevisionAction,request:Request):
        return await mutation(request,"conversation.resume",body.model_dump(),conversation_id)
    @app.post("/v1/writing-submissions",response_model=WritingView)
    async def writing_submit(body:WritingCreate,request:Request):return await mutation(request,"writing.create",body.model_dump())
    @app.get("/v1/writing-submissions/{submission_id}",response_model=WritingView)
    def writing_get(submission_id:str,request:Request):
        actor=reader(request)
        with sessions() as session:return writing_view(session,owned(session,WritingRow,submission_id,actor))
    @app.get("/v1/jobs/{job_id}",response_model=Job)
    def job_get(job_id:str,request:Request):
        actor=reader(request)
        with sessions() as session:
            row=owned(session,JobRow,job_id,actor)
            return {"id":row.id,"state":row.state,"attempts":row.attempts,"result_id":row.submission_id,"error_code":row.error_code}
    @app.get("/v1/progress")
    def progress(request:Request):
        actor=reader(request)
        with sessions.begin() as session:
            account(session,actor);p=Preferences.model_validate(prefs(session,actor).preferences)
            rows=session.scalars(select(ProgressRow).where(ProgressRow.account_id==actor.id)).all()
            from packages.learning import sense_coverage, LearningState
            states=[LearningState.model_validate(r.state) for r in rows]
            senses={r.sense_id for r in rows}
            selected=[];all_four=[]
            for sense in sorted(senses):
                mastered={r.skill for r in rows if r.sense_id==sense and r.state.get("status")=="mastered"}
                if p.enabled_modules and set(p.enabled_modules)<=mastered:selected.append(sense)
                if set(SKILLS)<=mastered:all_four.append(sense)
            return {"skills":[r.state|{"revision":r.revision,"due_at":r.due_at,"active":r.skill in p.enabled_modules} for r in rows],
                "selected_skills":p.enabled_modules,"selected_mastered_senses":selected,"all_four_mastered_senses":all_four}
    @app.get("/v1/study-plans")
    def plans(request:Request):
        actor=reader(request)
        with sessions.begin() as session:
            account(session,actor);p=Preferences.model_validate(prefs(session,actor).preferences)
            from content.selection import select_assets
            from packages.learning import build_plan,Candidate,UnfinishedWork,LearningState
            rows=session.scalars(select(ProgressRow).where(ProgressRow.account_id==actor.id)).all()
            cycles=session.scalars(select(CycleRow).where(CycleRow.account_id==actor.id,CycleRow.state.in_(["active","ready","paused","pending"]))).all()
            assets=all_assets(session);entries=lexemes(session)
            candidates=[]
            for entry in entries:
                if not entry.frequency:continue
                frequency=entry.frequency[0]
                for sense in entry.senses:
                    candidates.append(Candidate(lexeme_id=entry.id,sense_id=sense.id,frequency_rank=frequency.rank,
                        frequency_dataset=frequency.dataset,frequency_version=frequency.version,
                        approved_counts={skill:len(select_assets(assets,sense.id,skill,allow_demo=settings.demo_content,limit=1000)) for skill in SKILLS}))
            histories=[LearningState.model_validate(r.state) for r in rows]
            unfinished=[UnfinishedWork(cycle=Cycle(id=c.id,sense_id=c.sense_id,required_modules=tuple(c.required_modules),
                preference_revision=c.preference_revision,policy_version=c.policy_version,revision=c.revision,state=c.state),remaining_seconds=300) for c in cycles]
            plan=build_plan(p,now(),histories,candidates,unfinished)
            planned_new={w.sense_id for w in plan.work if w.kind=="new"}
            due=[w.model_dump(mode="json") for w in plan.work if w.kind in {"review","relearning"}]
            return plan.model_dump(mode="json")|{"daily_minutes":p.daily_minutes,"due":due,"due_count":len(due),
                "cycles":[cycle_view(session,c,settings)|{"requires_scope_confirmation":c.id in plan.mismatched_cycle_ids} for c in cycles],
                "candidates":[e.model_dump(mode="json") for e in entries if any(s.id in planned_new for s in e.senses)],"score":None}
    @app.post("/v1/diagnostic")
    async def diagnostic(body:DiagnosticBody,request:Request):return await mutation(request,"diagnostic.create",body.model_dump())
    @app.post("/v1/reports")
    async def report(body:ReportBody,request:Request):return await mutation(request,"report.create",body.model_dump())
    @app.post("/v1/sync")
    async def sync(body:SyncRequest,request:Request):
        actor=identity(request);ack=[]
        for operation in body.operations:
            if abs((operation.client_time-now()).total_seconds())>86400*365 or operation.client_time>now()+timedelta(minutes=5):
                ack.append({"id":operation.id,"state":"rejected","code":"invalid_client_time"});continue
            digest=hashlib.sha256(operation.model_dump_json().encode()).hexdigest()
            try:
                with sessions.begin() as session:
                    account(session,actor,True);old=session.get(OperationRow,(actor.id,operation.id))
                    if old:
                        if old.payload_hash!=digest:fail("idempotency_conflict")
                        result=old.response
                    else:
                        payload=dict(operation.payload)
                        if operation.expected_revision is not None:payload["expected_revision"]=operation.expected_revision
                        result=jsonable(await operations.execute(session,actor,operation.kind,payload,operation.resource_id))
                        session.add(OperationRow(account_id=actor.id,key=operation.id,payload_hash=digest,response=result))
                        session.add(OutboxRow(account_id=actor.id,resource_type=operation.kind,resource_id=operation.resource_id or result.get("id",actor.id)))
                    ack.append({"id":operation.id,"state":"acknowledged","result":result})
            except HTTPException as exc:ack.append({"id":operation.id,"state":"conflict" if exc.status_code==409 else "rejected","code":exc.detail})
        try:
            cursor=0 if not body.cursor else int(base64.urlsafe_b64decode(body.cursor).decode())
            if cursor<0:raise ValueError()
        except Exception:fail("invalid_cursor",422)
        with sessions() as session:
            changes=session.scalars(select(OutboxRow).where(OutboxRow.account_id==actor.id,OutboxRow.sequence>cursor).order_by(OutboxRow.sequence).limit(500)).all()
            new_cursor=max([cursor]+[r.sequence for r in changes])
            return {"acknowledgements":ack,"changes":[{"kind":r.resource_type,"resource_id":r.resource_id} for r in changes],
                "cursor":base64.urlsafe_b64encode(str(new_cursor).encode()).decode(),"has_more":len(changes)==500}
    @app.get("/v1/account/export")
    def account_export(request:Request):
        actor=reader(request)
        with sessions() as session:return export_account(session,actor.id)
    @app.post("/v1/account/deletion")
    async def account_deletion(request:Request):
        actor=identity(request)
        if not request.headers.get("Idempotency-Key"):fail("idempotency_key_required",400)
        with sessions.begin() as session:
            row=session.scalar(select(Account).where(Account.id==actor.id).with_for_update())
            if not row:return {"state":"deleted"}
            from services.api.app.media import MediaStore
            media=MediaStore(settings) if settings.media_bucket else None
            erase_account(session,actor.id,media)
            return {"state":"deleted","backup_expiry_days":35,"provider_deletion":"no_stored_provider_objects"}

    register_admin(app,mutation,reader,sessions,settings)
    register_media(app,mutation,reader,sessions,settings,operations)
    return app


def register_admin(app,mutation,reader,sessions,settings):
    def require(actor,role):
        if role not in actor.roles:fail("forbidden",403)
    @app.get("/v1/admin/assets")
    def admin_assets(request:Request):
        actor=reader(request)
        if not actor.roles & {"editor","reviewer","publisher","support"}:fail("forbidden",403)
        with sessions() as session:return [asset_model(r).model_dump(mode="json")|{"revision":r.revision} for r in session.scalars(select(AssetRow))]
    @app.post("/v1/admin/assets/import")
    async def admin_import(body:AssetImportBody,request:Request):
        async def handle(session,actor):
            require(actor,"editor");asset=body.asset
            if asset.status!="draft":fail("import_requires_draft",422)
            if session.get(AssetRow,asset.id):fail("immutable_asset_exists")
            if not session.get(SenseRow,asset.sense_id):fail("sense_not_found",422)
            row=AssetRow(id=asset.id,version=asset.version,family_id=asset.family_id,sense_id=asset.sense_id,
                skill=asset.skill,status=asset.status,demo=asset.demo,payload=asset.model_dump(mode="json"))
            session.add(row);session.add(AuditRow(actor_id=actor.id,action="content.import",resource_id=asset.id,reason="imported draft"))
            return {"id":asset.id,"state":"draft","revision":0}
        return await mutation(request,"admin.import",body.model_dump(),handler=handle)
    @app.post("/v1/admin/assets/{asset_id}/{action}")
    async def admin_action(asset_id:str,action:str,body:AdminActionBody,request:Request):
        async def handle(session,actor):
            from content.workflow import transition,ReviewRecord
            from content.validation import validate_asset
            row=session.scalar(select(AssetRow).where(AssetRow.id==asset_id).with_for_update())
            if not row:fail("not_found",404)
            revision(row,body.expected_revision)
            review=ReviewRecord(**body.review) if body.review else None
            if action=="publish":
                stored=session.scalar(select(EditorialReviewRow).where(EditorialReviewRow.asset_id==asset_id).order_by(EditorialReviewRow.at.desc()).limit(1))
                if not stored:fail("review_required",422)
                review=ReviewRecord(**stored.payload)
            if action=="review" and review:
                session.add(EditorialReviewRow(id=review.id,asset_id=asset_id,reviewer_id=actor.id,payload=body.review))
            errors=validate_asset(asset_model(row),lexemes(session)) if action in {"validate","publish"} else None
            updated,audit=transition(asset_model(row),action,actor.id,set(actor.roles),review=review,reason=body.reason,validation_errors=errors)
            row.status=updated.status;row.payload=updated.model_dump(mode="json");row.revision+=1
            session.add(AuditRow(actor_id=actor.id,action=f"content.{action}",resource_id=asset_id,reason=body.reason or action))
            return updated.model_dump(mode="json")|{"revision":row.revision,"validation_errors":errors}
        return await mutation(request,f"admin.{action}",body.model_dump(),asset_id,handle)
    @app.get("/v1/admin/reports")
    def admin_reports(request:Request):
        actor=reader(request);require(actor,"support")
        with sessions.begin() as session:
            rows=session.scalars(select(ReportRow)).all()
            session.add(AuditRow(actor_id=actor.id,action="support.reports.read",resource_id="reports",reason="support investigation"))
            return [{"id":r.id,"kind":r.kind,"resource_id":r.resource_id,"state":r.state,"reason":r.reason,"revision":0} for r in rows]
    @app.post("/v1/admin/reports/{report_id}/resolve")
    async def resolve_report(report_id:str,body:AdminActionBody,request:Request):
        async def handle(session,actor):
            require(actor,"support");row=session.get(ReportRow,report_id)
            if not row:fail("not_found",404)
            if row.state!="open" or body.expected_revision!=0:fail("revision_conflict")
            if not body.reason:fail("reason_required",422)
            if body.corrected_evidence:
                require(actor,"assessment_reviewer")
                previous=session.get(AssessmentRow,row.resource_id)
                if row.kind!="assessment" or not previous or previous.skill!="writing":fail("unsupported_correction",422)
                evidence=body.corrected_evidence
                from packages.learning import score_writing
                cycle=session.get(CycleRow,previous.cycle_id)
                result=score_writing(evidence.content_score,evidence.usage_score,evidence.validity)
                record_module(session,cycle,result,evidence.model_dump(mode="json"),correction=True);finalize(session,cycle)
            row.state="resolved";session.add(AuditRow(actor_id=actor.id,action="report.resolve",resource_id=row.id,reason=body.reason))
            return {"id":row.id,"state":row.state,"revision":1}
        return await mutation(request,"admin.report.resolve",body.model_dump(),report_id,handle)


def register_media(app,mutation,reader,sessions,settings,operations):
    @app.post("/v1/conversations/{conversation_id}/audio")
    async def audio_upload(conversation_id:str,request:Request):
        if request.headers.get("Content-Type") not in {"audio/mp4","audio/wav","audio/mpeg"}:fail("unsupported_audio_type",415)
        if request.headers.get("X-Microphone-Consent")!="true":fail("consent_required",403)
        try:duration=int(request.headers.get("X-Audio-Duration-Seconds","0"))
        except ValueError:fail("audio_duration_required",422)
        if not 0<duration<=120:fail("audio_duration_required",422)
        audio=await request.body()
        if not audio or len(audio)>10*1024*1024:fail("audio_size_invalid",413)
        digest=hashlib.sha256(audio).hexdigest()
        async def handle(session,actor):
            operations.require_consent(session,actor,True);owned(session,ConversationRow,conversation_id,actor)
            if not settings.media_bucket:fail("object_storage_unavailable",503)
            from services.api.app.media import MediaStore
            key=f"learners/{actor.id}/{conversation_id}/{digest}"
            MediaStore(settings).put(key,audio,request.headers["Content-Type"])
            session.add(MediaRow(account_id=actor.id,object_key=key,expires_at=now()+timedelta(hours=24),mime=request.headers["Content-Type"],duration_seconds=duration,checksum=digest))
            return {"audio_key":key,"checksum":digest}
        return await mutation(request,"audio.upload",{"sha256":digest},conversation_id,handle)
    @app.get("/v1/media/{key:path}")
    def media_url(key:str,request:Request):
        actor=reader(request)
        with sessions() as session:
            row=session.scalar(select(MediaRow).where(MediaRow.account_id==actor.id,MediaRow.object_key==key,MediaRow.deleted.is_(False)))
            published=any(a.audio_key==key for a in all_assets(session) if a.status=="published" and (settings.demo_content or not a.demo))
            if not row and not published:fail("not_found",404)
        if not settings.media_bucket:fail("object_storage_unavailable",503)
        from services.api.app.media import MediaStore
        return MediaStore(settings).url(key)

app=create_app()
