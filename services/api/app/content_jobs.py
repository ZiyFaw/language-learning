"""Generation uses the same durable database lease discipline as assessment."""

from datetime import timedelta
from sqlalchemy import select, or_
from services.api.app.db import AssetRow, AuditRow, ContentGenerationJobRow, database, now, uid
from services.api.app.config import Settings
from services.api.app.service import lexemes
from packages.contracts import Asset


class ContentJobStore:
    def __init__(self, sessions):
        self.sessions = sessions

    def claim(self, worker_id, lease_seconds=120):
        with self.sessions.begin() as session:
            stamp = now()
            job = session.scalar(
                select(ContentGenerationJobRow)
                .where(
                    ContentGenerationJobRow.approved_by.is_not(None),
                    ContentGenerationJobRow.state.in_(["queued", "pending", "running"]),
                    ContentGenerationJobRow.next_attempt_at <= stamp,
                    or_(
                        ContentGenerationJobRow.lease_until.is_(None),
                        ContentGenerationJobRow.lease_until < stamp,
                    ),
                )
                .order_by(ContentGenerationJobRow.next_attempt_at)
                .with_for_update(skip_locked=True)
                .limit(1)
            )
            if not job:
                return None
            if job.attempts >= 5:
                job.state = "failed"
                job.error_code = "retry_exhausted"
                job.lease_until = None
                return None
            job.attempts += 1
            job.state = "running"
            job.lease_token = uid()
            job.lease_until = stamp + timedelta(seconds=lease_seconds)
            return {
                "id": job.id,
                "lease_token": job.lease_token,
                "payload": {
                    "brief": job.brief,
                    "lexemes": [entry.model_dump(mode="json") for entry in lexemes(session)],
                },
            }

    def complete(self, job_id, lease_token, asset, validation_errors):
        asset = Asset.model_validate(asset)
        if asset.status != "draft":
            raise ValueError("generation only creates drafts")
        with self.sessions.begin() as session:
            job = session.scalar(
                select(ContentGenerationJobRow).where(ContentGenerationJobRow.id == job_id).with_for_update()
            )
            if not job or job.state != "running" or job.lease_token != lease_token or job.lease_until < now():
                return
            if session.get(AssetRow, asset.id):
                raise ValueError("immutable asset already exists")
            session.add(
                AssetRow(
                    id=asset.id,
                    version=asset.version,
                    family_id=asset.family_id,
                    sense_id=asset.sense_id,
                    skill=asset.skill,
                    status="draft",
                    demo=asset.demo,
                    payload=asset.model_dump(mode="json"),
                )
            )
            session.flush()
            job.result_asset_id = asset.id
            job.state = "validation_failed" if validation_errors else "needs_review"
            job.error_code = ",".join(validation_errors)[:100] or None
            job.lease_token = None
            job.lease_until = None
            job.revision += 1
            session.add(
                AuditRow(
                    actor_id=job.actor_id,
                    action="content.generation.completed",
                    resource_id=job.id,
                    reason=job.state,
                )
            )

    def retry(self, job_id, lease_token, error_code):
        with self.sessions.begin() as session:
            job = session.scalar(
                select(ContentGenerationJobRow).where(ContentGenerationJobRow.id == job_id).with_for_update()
            )
            if not job or job.state != "running" or job.lease_token != lease_token:
                return
            job.state = "failed" if job.attempts >= 5 else "pending"
            job.error_code = error_code[:100]
            job.lease_until = None
            job.next_attempt_at = now() + timedelta(seconds=min(3600, 2**job.attempts))
            job.revision += 1


def create_store():
    _, sessions = database(Settings.from_env().database_url)
    return ContentJobStore(sessions)
