"""Data lifecycle controls, including queued work and quoted evidence."""
from datetime import timedelta
from sqlalchemy import select,delete
from services.api.app.db import *

PERSONAL_TABLES=(Profile,Consent,CycleRow,AttemptRow,AssessmentRow,ReviewRow,ProgressRow,ExposureRow,
    QueueRow,ConversationRow,OpportunityRow,WritingRow,JobRow,OperationRow,OutboxRow,ReportRow,MediaRow)

def export_account(session,account_id):
    result={"format_version":1,"exported_at":now().isoformat()}
    for table in PERSONAL_TABLES:
        if table in {OperationRow,OutboxRow,JobRow}: continue
        rows=session.scalars(select(table).where(table.account_id==account_id)).all()
        result[table.__tablename__]=[{column.name:getattr(row,column.name) for column in table.__table__.columns} for row in rows]
    return result

def erase_account(session,account_id,media_store=None):
    # Media deletion must succeed before database erasure; retry remains safe after any object is already absent.
    media=session.scalars(select(MediaRow).where(MediaRow.account_id==account_id,MediaRow.deleted.is_(False))).all()
    if media and media_store is None: raise RuntimeError("object_storage_unavailable")
    for row in media: media_store.delete(row.object_key)
    session.execute(delete(AuditRow).where(AuditRow.actor_id==account_id))
    session.execute(delete(Account).where(Account.id==account_id))


def expire_retained_data(session,*,clock=None,media_store=None):
    clock=clock or now(); cutoff=clock-timedelta(days=30)
    counts={"audio":0,"submissions":0,"conversations":0,"evidence":0}
    for row in session.scalars(select(MediaRow).where(MediaRow.expires_at<=clock,MediaRow.deleted.is_(False))):
        if media_store is None: continue
        media_store.delete(row.object_key);row.deleted=True;counts["audio"]+=1
    for row in session.scalars(select(WritingRow).where(WritingRow.created_at<cutoff)):
        row.text=None
        if row.assessment: row.assessment=row.assessment|{"evidence":[],"feedback":"","suggested_improvement":"","suggested_correction":None}
        counts["submissions"]+=1
        for job in session.scalars(select(JobRow).where(JobRow.submission_id==row.id,JobRow.state!="completed")):
            job.state="cancelled";job.lease_token=None
    for row in session.scalars(select(ConversationRow).where(ConversationRow.created_at<cutoff)):
        state=dict(row.state);state["turns"]=[];state["prompt"]="";state["feedback"]="";state["summary"]={}
        state["context"]={};state["last_tutor_turn"]={};state["payload_hashes"]={};row.state=state;counts["conversations"]+=1
    for row in session.scalars(select(OpportunityRow).where(OpportunityRow.created_at<cutoff)):
        row.evidence=row.evidence|{"evidence":[],"feedback":"","suggested_improvement":"","suggested_correction":None};counts["evidence"]+=1
    for row in session.scalars(select(AssessmentRow).where(AssessmentRow.created_at<cutoff)):
        row.evidence={};counts["evidence"]+=1
    for row in session.scalars(select(ReportRow).where(ReportRow.created_at<cutoff)):
        row.reason=None
    # Cached idempotency responses can carry retained feedback, so age them out too.
    session.execute(delete(OperationRow).where(OperationRow.created_at<cutoff))
    return counts
