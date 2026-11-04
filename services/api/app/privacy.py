"""Data lifecycle controls, including queued work and quoted evidence."""

from datetime import timedelta
from sqlalchemy import select, delete, update, or_
from services.api.app.db import (
    Account,
    AssessmentRow,
    AttemptRow,
    AuditRow,
    Consent,
    ConversationRow,
    CycleRow,
    DiagnosticRow,
    ExposureRow,
    JobRow,
    MediaRow,
    OperationRow,
    OpportunityRow,
    OutboxRow,
    Profile,
    PreferenceSnapshot,
    ProgressRow,
    QueueRow,
    ReportRow,
    ReviewRow,
    WritingRow,
    database,
    now,
)

PERSONAL_TABLES = (
    Profile,
    PreferenceSnapshot,
    Consent,
    CycleRow,
    AttemptRow,
    AssessmentRow,
    ReviewRow,
    ProgressRow,
    ExposureRow,
    QueueRow,
    ConversationRow,
    OpportunityRow,
    WritingRow,
    JobRow,
    OperationRow,
    OutboxRow,
    ReportRow,
    MediaRow,
    DiagnosticRow,
)


def export_account(session, account_id):
    result = {"format_version": 1, "exported_at": now().isoformat()}
    for table in PERSONAL_TABLES:
        if table in {OperationRow, OutboxRow, JobRow}:
            continue
        rows = session.scalars(select(table).where(table.account_id == account_id)).all()
        result[table.__tablename__] = [
            {column.name: getattr(row, column.name) for column in table.__table__.columns} for row in rows
        ]
    return result


def erase_account(session, account_id, media_store=None, identity_mode="development"):
    # Media deletion must succeed before database erasure; retry remains safe after any object is already absent.
    media = session.scalars(
        select(MediaRow).where(MediaRow.account_id == account_id, MediaRow.deleted.is_(False))
    ).all()
    if media and media_store is None:
        raise RuntimeError("object_storage_unavailable")
    for row in media:
        media_store.delete(row.object_key)
    # A support actor can quote this learner while resolving or inspecting their evidence.
    # Capture ownership through live rows before erasing those references, retaining only
    # non-content action/timestamp/operator audit metadata.
    resource_tables = [table for table in PERSONAL_TABLES if hasattr(table, "id")]
    session.execute(
        update(AuditRow)
        .where(
            or_(
                AuditRow.resource_id == account_id,
                *(
                    AuditRow.resource_id.in_(select(table.id).where(table.account_id == account_id))
                    for table in resource_tables
                ),
            )
        )
        .values(reason="learner_data_erased", resource_id="erased_learner_resource")
    )
    session.execute(delete(AuditRow).where(AuditRow.actor_id == account_id))
    # Keep only a one-way identity tombstone to reject still-valid OIDC tokens.
    account = session.get(Account, account_id)
    original = account.subject
    for table in reversed(PERSONAL_TABLES):
        session.execute(delete(table).where(table.account_id == account_id))
    account.deleted = True
    account.subject = "erased:" + account_id
    account.deletion_state = "identity_pending" if identity_mode == "oidc" else "completed"
    account.deletion_subject = original if identity_mode == "oidc" else None


def expire_retained_data(session, *, clock=None, media_store=None):
    clock = clock or now()
    cutoff = clock - timedelta(days=30)
    counts = {"audio": 0, "submissions": 0, "conversations": 0, "evidence": 0}
    for row in session.scalars(
        select(MediaRow).where(MediaRow.expires_at <= clock, MediaRow.deleted.is_(False))
    ):
        if media_store is None:
            continue
        media_store.delete(row.object_key)
        row.deleted = True
        counts["audio"] += 1
    for row in session.scalars(select(WritingRow).where(WritingRow.created_at < cutoff)):
        row.text = None
        if row.assessment:
            # Provider category/reason strings are free text too. Retain only the
            # outcome and version references, never unknown future quote fields.
            row.assessment = {
                key: value
                for key, value in row.assessment.items()
                if key
                in {
                    "submission_id",
                    "content_score",
                    "usage_score",
                    "validity",
                    "prompt_version",
                    "rubric_version",
                    "model_version",
                }
            } | {"evidence": [], "feedback": "", "suggested_improvement": "", "error_categories": []}
        counts["submissions"] += 1
        for job in session.scalars(
            select(JobRow).where(JobRow.submission_id == row.id, JobRow.state != "completed")
        ):
            job.state = "cancelled"
            job.lease_token = None
    from packages.ai_adapters.retention import redact_conversation

    for row in session.scalars(select(ConversationRow)):
        state = redact_conversation(row.state, cutoff)
        if state != row.state:
            row.state = state
            counts["conversations"] += 1
    for collection in session.scalars(
        select(QueueRow).where(QueueRow.conversation_id.is_not(None), QueueRow.source_at < cutoff)
    ):
        collection.span = {"start": 0, "end": 0, "text": ""}
    for row in session.scalars(select(OpportunityRow).where(OpportunityRow.created_at < cutoff)):
        row.evidence = {
            key: value
            for key, value in row.evidence.items()
            if key
            in {"opportunity_id", "sense_id", "outcome", "rubric_version", "model_version", "prompt_version"}
        } | {"evidence": [], "feedback": "", "suggested_correction": None, "uncertainty_reason": None}
        counts["evidence"] += 1
    for row in session.scalars(select(AssessmentRow).where(AssessmentRow.created_at < cutoff)):
        row.evidence = {}
        counts["evidence"] += 1
    for row in session.scalars(select(ReportRow).where(ReportRow.created_at < cutoff)):
        row.reason = None
    # Arbitrary operator notes can contain quotes, independent of who authored the audit.
    session.execute(update(AuditRow).where(AuditRow.at < cutoff).values(reason="retention_expired"))
    # Cached idempotency responses can carry retained feedback, so age them out too.
    for row in session.scalars(select(OperationRow).where(OperationRow.created_at < cutoff)):
        row.response = {"state": "receipt_expired", "effect_already_committed": True}
    for row in session.scalars(select(DiagnosticRow).where(DiagnosticRow.at < cutoff)):
        row.evidence = {"state": "retention_expired"}
        row.state = "retention_expired"
    return counts


def process_identity_deletions(session, client=None, user_pool_id=None):
    """Retry managed identity erasure; never mark a missing capability successful."""
    if client is None or not user_pool_id:
        return {"state": "blocked", "code": "identity_admin_not_configured"}
    completed = 0
    for row in session.scalars(
        select(Account)
        .where(Account.deleted.is_(True), Account.deletion_state == "identity_pending")
        .with_for_update(skip_locked=True)
    ):
        try:
            client.admin_user_global_sign_out(UserPoolId=user_pool_id, Username=row.deletion_subject)
            client.admin_delete_user(UserPoolId=user_pool_id, Username=row.deletion_subject)
        except client.exceptions.UserNotFoundException:
            pass
        row.deletion_state = "completed"
        row.deletion_subject = None
        completed += 1
    return {"state": "completed", "count": completed}


def main():
    import os
    import boto3
    from services.api.app.config import Settings
    from services.api.app.media import MediaStore

    settings = Settings.from_env()
    _, sessions = database(settings.database_url)
    media = MediaStore(settings) if settings.media_bucket else None
    pool = os.getenv("COGNITO_USER_POOL_ID")
    with sessions.begin() as session:
        print(expire_retained_data(session, media_store=media))
        print(process_identity_deletions(session, boto3.client("cognito-idp") if pool else None, pool))


if __name__ == "__main__":
    main()
