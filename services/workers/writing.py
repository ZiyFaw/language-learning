"""Durable writing worker; the store owns leases, retries, deletion and atomic scoring."""

from typing import Protocol
import inspect
from packages.ai_adapters import AIService, ProviderError
from packages.contracts import WritingEvidence


class JobStore(Protocol):
    def claim(self, worker_id: str, lease_seconds: int = 60) -> dict | None: ...
    def complete(self, job_id: str, lease_token: str, result: WritingEvidence) -> None: ...
    def retry(self, job_id: str, lease_token: str, error_code: str) -> None: ...


async def _resolve(value):
    return await value if inspect.isawaitable(value) else value


class WritingWorker:
    def __init__(self, store: JobStore, service: AIService, worker_id: str = "writing-worker"):
        self.store, self.service, self.worker_id = store, service, worker_id

    async def run_once(self) -> bool:
        job = await _resolve(self.store.claim(self.worker_id, 120))
        if job is None:
            return False
        job_id, lease = job["id"], job["lease_token"]
        payload = job["payload"]
        try:
            evidence = await self.service.assess_writing(
                payload["id"],
                payload["text"],
                payload["sense_id"],
                payload.get("prompt", ""),
                sense_description=payload.get("sense_description", ""),
            )
            # Store rechecks account/consent and lease in the commit transaction.
            await _resolve(self.store.complete(job_id, lease, evidence))
        except ProviderError as exc:
            await _resolve(self.store.retry(job_id, lease, exc.code))
        except (KeyError, TypeError, ValueError):
            await _resolve(self.store.retry(job_id, lease, "invalid_job_payload"))
        return True
