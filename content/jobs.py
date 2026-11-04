"""Executable durable content job processor; repository owns leases and atomic draft commits."""

from typing import Protocol
from content.generation import GenerationBrief, CandidateGenerator, generate_candidate
from content.provider import GenerationUnavailable
from packages.contracts import Lexeme
from pydantic import ValidationError


class GenerationRepository(Protocol):
    def claim(self, worker_id: str, lease_seconds: int = 120) -> dict | None: ...
    def complete(self, job_id: str, lease_token: str, asset: dict, validation_errors: list[str]) -> None: ...
    def retry(self, job_id: str, lease_token: str, error_code: str) -> None: ...


class GenerationWorker:
    def __init__(self, repository: GenerationRepository, generator: CandidateGenerator):
        self.repository = repository
        self.generator = generator

    def run_once(self, worker_id: str = "content-worker") -> bool:
        job = self.repository.claim(worker_id, lease_seconds=120)
        if job is None:
            return False
        job_id, lease = job["id"], job["lease_token"]
        try:
            brief = GenerationBrief.model_validate(job["payload"]["brief"])
            if brief.approved_job_id != job_id:
                raise ValueError("approved job does not match claimed receipt")
            entries = [Lexeme.model_validate(e) for e in job["payload"]["lexemes"]]
            asset, issues = generate_candidate(brief, self.generator, entries, approved_jobs={job_id})
            # Bind provider result identity to receipt so duplicate jobs cannot create unrelated versions.
            asset.provenance = {
                **asset.provenance,
                "approved_job_id": job_id,
                "generation_brief_id": brief.id,
                "generation_brief_version": str(brief.version),
            }
            from content.validation import asset_checksum

            asset.checksum = asset_checksum(asset)
            self.repository.complete(job_id, lease, asset.model_dump(mode="json"), issues)
        except GenerationUnavailable:
            self.repository.retry(job_id, lease, "provider_unavailable")
        except (ValidationError, KeyError, ValueError, TypeError, PermissionError):
            # No raw prompt, source payload or provider response enters error telemetry.
            self.repository.retry(job_id, lease, "invalid_generation_evidence")
        return True
