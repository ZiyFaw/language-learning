"""PostgreSQL durable assessment queue with expiring leases and idempotent commits."""

from datetime import timedelta
from sqlalchemy import select, or_
from packages.contracts import WritingEvidence, Validity
from services.api.app.db import (
    Account,
    CycleRow,
    JobRow,
    OutboxRow,
    Profile,
    SenseRow,
    WritingRow,
    database,
    now,
    uid,
)
from services.api.app.service import record_module, finalize
from services.api.app.config import Settings


class DatabaseJobStore:
    def __init__(self, sessions):
        self.sessions = sessions

    async def claim(self, worker_id, lease_seconds=60):
        with self.sessions.begin() as session:
            current = now()
            job = session.scalar(
                select(JobRow)
                .where(
                    JobRow.state.in_(["queued", "pending", "running"]),
                    JobRow.available_at <= current,
                    or_(JobRow.lease_until.is_(None), JobRow.lease_until < current),
                )
                .order_by(JobRow.available_at, JobRow.id)
                .with_for_update(skip_locked=True)
                .limit(1)
            )
            if job is None:
                return None
            if job.attempts >= 5:
                job.state = "failed"
                job.error_code = "retry_exhausted"
                job.lease_until = None
                return None
            submission = session.get(WritingRow, job.submission_id)
            profile = session.get(Profile, (job.account_id, "zh-Hans"))
            if (
                submission is None
                or not submission.text
                or not profile
                or not profile.preferences.get("ai_consent")
            ):
                job.state = "cancelled"
                return None
            job.state = "running"
            job.attempts += 1
            job.lease_token = uid()
            job.lease_until = current + timedelta(seconds=lease_seconds)
            cycle = session.get(CycleRow, submission.cycle_id)
            sense = session.get(SenseRow, cycle.sense_id)
            return {
                "id": job.id,
                "lease_token": job.lease_token,
                "payload": {
                    "id": submission.id,
                    "text": submission.text,
                    "sense_id": cycle.sense_id,
                    "sense_description": sense.meaning,
                    "prompt": "Use the intended sense and provide a reason.",
                },
            }

    async def complete(self, job_id, lease_token, evidence):
        evidence = WritingEvidence.model_validate(evidence)
        with self.sessions.begin() as session:
            account_id = session.scalar(select(JobRow.account_id).where(JobRow.id == job_id))
            if not account_id:
                return
            account = session.scalar(select(Account).where(Account.id == account_id).with_for_update())
            if not account or account.deleted:
                return
            job = session.scalar(select(JobRow).where(JobRow.id == job_id).with_for_update())
            if not job or job.state in {"cancelled", "completed"}:
                return
            if job.lease_token != lease_token or job.lease_until < now():
                return
            submission = session.get(WritingRow, job.submission_id)
            if evidence.submission_id != submission.id:
                raise ValueError("assessment submission mismatch")
            from packages.ai_adapters.evidence import validate_writing

            # Provider service already verifies evidence; verify again at persistence boundary.
            validate_writing(submission.text, evidence, submission.id)
            profile = session.get(Profile, (job.account_id, "zh-Hans"))
            if not profile or not profile.preferences.get("ai_consent"):
                job.state = "cancelled"
                job.lease_token = None
                return
            submission.assessment = evidence.model_dump(mode="json")
            if evidence.validity in {Validity.uncertain, Validity.invalid}:
                submission.state = "pending"
                job.state = "failed" if job.attempts >= 5 else "pending"
                job.error_code = "assessment_uncertain"
                job.available_at = now() + timedelta(seconds=min(3600, 2**job.attempts))
                job.lease_until = None
                return
            submission.state = "completed"
            job.state = "completed"
            job.lease_until = None
            if submission.revision_of is None:
                from packages.learning import score_writing

                result = score_writing(evidence.content_score, evidence.usage_score, evidence.validity)
                cycle = session.get(CycleRow, submission.cycle_id)
                if cycle.state != "incomplete":
                    record_module(session, cycle, result, evidence.model_dump(mode="json"))
                    finalize(session, cycle, occurred_at=submission.created_at)
            session.add(
                OutboxRow(account_id=job.account_id, resource_type="writing", resource_id=submission.id)
            )

    async def retry(self, job_id, lease_token, error_code):
        with self.sessions.begin() as session:
            job = session.scalar(select(JobRow).where(JobRow.id == job_id).with_for_update())
            if not job or job.state in {"completed", "cancelled"} or job.lease_token != lease_token:
                return
            job.state = "failed" if job.attempts >= 5 else "pending"
            job.error_code = error_code[:100]
            job.lease_until = None
            job.available_at = now() + timedelta(seconds=min(3600, 2**job.attempts))

    async def cancel(self, job_id):
        with self.sessions.begin() as session:
            job = session.get(JobRow, job_id)
            if job and job.state != "completed":
                job.state = "cancelled"
                job.lease_token = None


def create_job_store():
    _, sessions = database(Settings.from_env().database_url)
    return DatabaseJobStore(sessions)
