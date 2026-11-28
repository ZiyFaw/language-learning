"""Data lifecycle controls, including queued work and quoted evidence."""

from datetime import datetime, timedelta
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


WRITING_METADATA = {
    "submission_id",
    "content_score",
    "usage_score",
    "validity",
    "prompt_version",
    "rubric_version",
    "model_version",
    "pipeline_version",
}
SPEAKING_METADATA = {
    "opportunity_id",
    "sense_id",
    "outcome",
    "rubric_version",
    "model_version",
    "prompt_version",
    "pipeline_version",
}
EXPIRED_RECEIPT = {"state": "receipt_expired", "effect_already_committed": True}


def redact_writing_evidence(evidence):
    return {key: value for key, value in evidence.items() if key in WRITING_METADATA} | {
        "evidence": [],
        "feedback": "",
        "suggested_improvement": "",
        "error_categories": [],
    }


def expire_retained_data(session, *, clock=None, media_store=None):
    clock = clock or now()
    cutoff = clock - timedelta(days=30)
    counts = {"audio": 0, "submissions": 0, "conversations": 0, "evidence": 0}
    # Skip busy accounts so a sweep never deadlocks with support transactions that
    # lock multiple accounts. Their data remains for the next scheduled sweep.
    account_ids = session.scalars(
        select(Account.id).order_by(Account.id).with_for_update(skip_locked=True)
    ).all()
    for row in session.scalars(
        select(MediaRow).where(
            MediaRow.account_id.in_(account_ids), MediaRow.expires_at <= clock, MediaRow.deleted.is_(False)
        )
    ):
        if media_store is None:
            continue
        media_store.delete(row.object_key)
        row.deleted = True
        counts["audio"] += 1
    for row in session.scalars(
        select(WritingRow).where(WritingRow.account_id.in_(account_ids), WritingRow.created_at < cutoff)
    ):
        row.text = None
        if row.assessment:
            # Provider category/reason strings are free text too. Retain only the
            # outcome and version references, never unknown future quote fields.
            row.assessment = redact_writing_evidence(row.assessment)
        counts["submissions"] += 1
        for job in session.scalars(
            select(JobRow).where(JobRow.submission_id == row.id, JobRow.state != "completed")
        ):
            job.state = "cancelled"
            job.lease_token = None
    from packages.ai_adapters.retention import redact_conversation

    expired_opportunities = set()
    for row in session.scalars(select(ConversationRow).where(ConversationRow.account_id.in_(account_ids))):
        for turn in row.state.get("turns", []):
            if datetime.fromisoformat(turn.get("at", row.state["started_at"])) < cutoff:
                expired_opportunities.add(turn.get("opportunity_id"))
        state = redact_conversation(row.state, cutoff)
        if state != row.state:
            row.state = state
            counts["conversations"] += 1
    for collection in session.scalars(
        select(QueueRow).where(
            QueueRow.account_id.in_(account_ids),
            QueueRow.conversation_id.is_not(None),
            QueueRow.source_at < cutoff,
        )
    ):
        collection.span = {"start": 0, "end": 0, "text": ""}
    for row in session.scalars(select(OpportunityRow).where(OpportunityRow.account_id.in_(account_ids))):
        if row.id not in expired_opportunities and row.created_at >= cutoff:
            continue
        row.evidence = {key: value for key, value in row.evidence.items() if key in SPEAKING_METADATA} | {
            "evidence": [],
            "feedback": "",
            "suggested_correction": None,
            "uncertainty_reason": None,
        }
        counts["evidence"] += 1
    # A correction or a delayed worker can be created long after its source submission.
    # Missing sources are redacted conservatively; outcome and version references survive.
    submissions = {
        row.id: row
        for row in session.scalars(select(WritingRow).where(WritingRow.account_id.in_(account_ids)))
    }
    for row in session.scalars(select(AssessmentRow).where(AssessmentRow.account_id.in_(account_ids))):
        submission_id = row.evidence.get("submission_id")
        source = submissions.get(submission_id) if submission_id else None
        if submission_id and (source is None or source.created_at < cutoff):
            row.evidence = redact_writing_evidence(row.evidence)
            counts["evidence"] += 1
        elif not submission_id and row.created_at < cutoff and row.evidence:
            # Non-writing assessment evidence must not retain arbitrary free text either.
            row.evidence = {key: value for key, value in row.evidence.items() if key in SPEAKING_METADATA}
            counts["evidence"] += 1
    for row in session.scalars(
        select(ReportRow).where(ReportRow.account_id.in_(account_ids), ReportRow.created_at < cutoff)
    ):
        row.reason = None
    # Arbitrary operator notes can contain quotes, independent of who authored the audit.
    session.execute(update(AuditRow).where(AuditRow.at < cutoff).values(reason="retention_expired"))
    # Cached snapshots can contain older source content even when the operation is recent.
    # Retire the response, not the idempotency key/hash, so retries cannot repeat effects.
    for row in session.scalars(select(OperationRow).where(OperationRow.account_id.in_(account_ids))):
        response = row.response
        expired = row.created_at < cutoff
        if isinstance(response, dict):
            assessment = response.get("assessment")
            submission_id = assessment.get("submission_id") if isinstance(assessment, dict) else None
            source = submissions.get(submission_id or response.get("id"))
            if submission_id and source is None:
                expired = True
            if source is not None and source.created_at < cutoff:
                expired = True
            if "started_at" in response and "turns" in response:
                expired = expired or redact_conversation(response, cutoff) != response
        if expired:
            receipt = EXPIRED_RECEIPT.copy()
            # A new conversation's initial response identifies its canonical resource.
            # Keep only its ID so clients can recover it without creating another session.
            if (
                isinstance(response, dict)
                and response.get("id")
                and (
                    (
                        "started_at" in response
                        and response.get("revision") == 0
                        and response.get("turns") == []
                    )
                    or (
                        response.get("state") == "receipt_expired"
                        and response.get("effect_already_committed")
                    )
                )
            ):
                receipt["id"] = response["id"]
            row.response = receipt
    for row in session.scalars(
        select(DiagnosticRow).where(DiagnosticRow.account_id.in_(account_ids), DiagnosticRow.at < cutoff)
    ):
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
