"""Pure editorial state transitions; API supplies trusted actor roles and persists atomically."""

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal
from packages.contracts import Asset


@dataclass(frozen=True)
class ReviewRecord:
    id: str
    asset_id: str
    version: int
    checksum: str
    reviewer_id: str
    reviewer_kind: Literal["qualified_human", "automated"]
    decision: Literal["approve", "reject"]
    naturalness: bool
    intended_sense: bool
    level: bool
    question_evidence: bool
    audio_checked: bool
    findings: str

    def __post_init__(self):
        for key in ("id", "asset_id", "checksum", "reviewer_id", "findings"):
            if not isinstance(getattr(self, key), str) or not getattr(self, key).strip():
                raise ValueError(f"{key} must be a nonempty string")
        if type(self.version) is not int or self.version < 1:
            raise ValueError("version must be a positive integer")
        if self.reviewer_kind not in ("qualified_human", "automated"):
            raise ValueError("invalid reviewer kind")
        if self.decision not in ("approve", "reject"):
            raise ValueError("invalid review decision")
        for key in ("naturalness", "intended_sense", "level", "question_evidence", "audio_checked"):
            if type(getattr(self, key)) is not bool:
                raise ValueError(f"{key} requires a boolean, not a truthy string")


def transition(
    asset: Asset,
    action: str,
    actor_id: str,
    roles: set[str],
    *,
    review: ReviewRecord | None = None,
    reason: str | None = None,
    validation_errors: list[str] | None = None,
    now: datetime | None = None,
) -> tuple[Asset, dict]:
    permissions = {
        "validate": "editor",
        "review": "reviewer",
        "publish": "publisher",
        "withdraw": "publisher",
        "quarantine": "support",
    }
    if action not in permissions or permissions[action] not in roles:
        raise PermissionError("role does not permit this action")
    status = asset.status
    if action == "validate":
        if status not in ("draft", "validated"):
            raise ValueError("published and reviewed content is immutable; create a new version")
        if validation_errors is None or validation_errors:
            raise ValueError("successful validation required")
        new_status = "validated"
    elif action == "review":
        if status != "validated" or not review:
            raise ValueError("validated asset and explicit review required")
        if review.reviewer_id != actor_id:
            raise PermissionError("review cannot impersonate another reviewer")
        if review.reviewer_kind == "qualified_human" and "mandarin_reviewer" not in roles:
            raise PermissionError("qualified reviewer role must be provisioned by account operator")
        _validate_review_identity(asset, review)
        if review.decision == "reject":
            new_status = "draft"
        elif review.reviewer_kind != "qualified_human":
            raise ValueError("AI review cannot satisfy the human editorial gate")
        elif not all(
            [
                review.naturalness,
                review.intended_sense,
                review.level,
                review.question_evidence,
                review.audio_checked or asset.skill != "listening",
            ]
        ):
            raise ValueError("editorial checks incomplete")
        else:
            new_status = "reviewed"
    elif action == "publish":
        if status != "reviewed" or not review or review.reviewer_kind != "qualified_human":
            raise ValueError("qualified human review required")
        _validate_review_identity(asset, review)
        if review.decision != "approve" or not all(
            [
                review.naturalness,
                review.intended_sense,
                review.level,
                review.question_evidence,
                review.audio_checked or asset.skill != "listening",
            ]
        ):
            raise ValueError("approval required")
        if asset.demo:
            raise ValueError("demo content cannot enter production publication")
        if validation_errors is None or validation_errors:
            raise ValueError("revalidate dependencies before publication")
        new_status = "published"
    else:
        if not reason or not reason.strip():
            raise ValueError("withdrawal/quarantine needs an audit reason")
        new_status = "withdrawn"
    audit = {
        "actor_id": actor_id,
        "action": action,
        "asset_id": asset.id,
        "asset_version": asset.version,
        "checksum": asset.checksum,
        "before": status,
        "after": new_status,
        "reason": reason,
        "review_id": review.id if review else None,
        "at": (now or datetime.now(timezone.utc)).isoformat(),
    }
    # Do not mutate the caller's historical object.
    return asset.model_copy(update={"status": new_status}, deep=True), audit


def _validate_review_identity(asset: Asset, review: ReviewRecord) -> None:
    if (review.asset_id, review.version, review.checksum) != (asset.id, asset.version, asset.checksum):
        raise ValueError("review belongs to a different immutable content version")


def release_manifest(assets: list[Asset], *, release_id: str, allow_demo: bool = False) -> dict:
    if len({a.id for a in assets}) != len(assets):
        raise ValueError("duplicate asset ID")
    if any(a.status != "published" or (a.demo and not allow_demo) for a in assets):
        raise ValueError("manifest contains ineligible content")
    return {
        "release_id": release_id,
        "demo": allow_demo,
        "assets": [
            {"id": a.id, "version": a.version, "checksum": a.checksum, "audio_key": a.audio_key}
            for a in sorted(assets, key=lambda a: a.id)
        ],
    }
