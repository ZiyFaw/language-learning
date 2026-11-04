"""Relational source of truth. JSON is limited to versioned evidence and linguistic attributes."""

from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Float,
    JSON,
    String,
    Text,
    UniqueConstraint,
    CheckConstraint,
    Index,
    create_engine,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


def now():
    return datetime.now(timezone.utc)


def uid():
    return str(uuid4())


J = JSON().with_variant(JSONB, "postgresql")


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    subject: Mapped[str] = mapped_column(String(250), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    deleted: Mapped[bool] = mapped_column(Boolean, default=False)
    deletion_state: Mapped[str] = mapped_column(String(30), default="none")
    deletion_subject: Mapped[str | None] = mapped_column(String(250), nullable=True)


class Profile(Base):
    __tablename__ = "profiles"
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), primary_key=True)
    language: Mapped[str] = mapped_column(String(30), primary_key=True)
    revision: Mapped[int] = mapped_column(Integer, default=0)
    preferences: Mapped[dict] = mapped_column(J)


class PreferenceSnapshot(Base):
    __tablename__ = "preference_snapshots"
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), primary_key=True)
    language: Mapped[str] = mapped_column(String(30), primary_key=True)
    revision: Mapped[int] = mapped_column(Integer, primary_key=True)
    preferences: Mapped[dict] = mapped_column(J)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Consent(Base):
    __tablename__ = "consents"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(30))
    granted: Mapped[bool] = mapped_column(Boolean)
    policy_version: Mapped[str] = mapped_column(String(30), default="1.1.0")
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class LexemeRow(Base):
    __tablename__ = "lexemes"
    id: Mapped[str] = mapped_column(String(150), primary_key=True)
    language: Mapped[str] = mapped_column(String(30), index=True)
    form: Mapped[str] = mapped_column(String(250), index=True)
    attributes: Mapped[dict] = mapped_column(J)


class SenseRow(Base):
    __tablename__ = "senses"
    id: Mapped[str] = mapped_column(String(150), primary_key=True)
    lexeme_id: Mapped[str] = mapped_column(ForeignKey("lexemes.id"), index=True)
    meaning: Mapped[str] = mapped_column(Text)
    common: Mapped[bool] = mapped_column(Boolean)
    patterns: Mapped[list] = mapped_column(J)


class AssetRow(Base):
    __tablename__ = "assets"
    id: Mapped[str] = mapped_column(String(150), primary_key=True)
    version: Mapped[int] = mapped_column(Integer)
    family_id: Mapped[str] = mapped_column(String(150), index=True)
    sense_id: Mapped[str] = mapped_column(ForeignKey("senses.id"), index=True)
    skill: Mapped[str] = mapped_column(String(20), index=True)
    status: Mapped[str] = mapped_column(String(20), index=True)
    demo: Mapped[bool] = mapped_column(Boolean)
    revision: Mapped[int] = mapped_column(Integer, default=0)
    payload: Mapped[dict] = mapped_column(J)
    __table_args__ = (CheckConstraint("version > 0"),)


class CycleRow(Base):
    __tablename__ = "cycles"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    sense_id: Mapped[str] = mapped_column(ForeignKey("senses.id"))
    introduction_id: Mapped[str | None] = mapped_column(ForeignKey("introductions.id"), nullable=True)
    language: Mapped[str] = mapped_column(String(30), default="zh-Hans")
    preference_revision: Mapped[int] = mapped_column(Integer)
    required_modules: Mapped[list] = mapped_column(J)
    policy_version: Mapped[str] = mapped_column(String(30), default="1.1.0")
    revision: Mapped[int] = mapped_column(Integer, default=0)
    state: Mapped[str] = mapped_column(String(30), default="ready")
    result: Mapped[dict | None] = mapped_column(J, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class AttemptRow(Base):
    __tablename__ = "attempts"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    cycle_id: Mapped[str] = mapped_column(ForeignKey("cycles.id", ondelete="CASCADE"), index=True)
    asset_id: Mapped[str] = mapped_column(ForeignKey("assets.id"))
    skill: Mapped[str] = mapped_column(String(20))
    slot: Mapped[int] = mapped_column(Integer)
    question_language: Mapped[str] = mapped_column(String(16), default="en")
    questions: Mapped[list] = mapped_column(J, default=list)
    replay_count: Mapped[int] = mapped_column(Integer, default=0)
    playback_speed: Mapped[float] = mapped_column(Float, default=1.0)
    revision: Mapped[int] = mapped_column(Integer, default=0)
    state: Mapped[str] = mapped_column(String(30), default="active")
    assisted: Mapped[bool] = mapped_column(Boolean, default=False)
    canonical: Mapped[bool] = mapped_column(Boolean, default=False)
    answers: Mapped[list | None] = mapped_column(J, nullable=True)
    numerator: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    __table_args__ = (
        UniqueConstraint("cycle_id", "asset_id"),
        CheckConstraint("slot >= 0 AND slot <= 2"),
        Index(
            "ux_canonical_slot",
            "cycle_id",
            "skill",
            "slot",
            unique=True,
            postgresql_where=text("canonical = true"),
            sqlite_where=text("canonical = 1"),
        ),
    )


class AssessmentRow(Base):
    __tablename__ = "assessments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    cycle_id: Mapped[str] = mapped_column(ForeignKey("cycles.id", ondelete="CASCADE"), index=True)
    skill: Mapped[str] = mapped_column(String(20))
    revision: Mapped[int] = mapped_column(Integer, default=0)
    result: Mapped[dict] = mapped_column(J)
    evidence: Mapped[dict] = mapped_column(J, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    __table_args__ = (UniqueConstraint("cycle_id", "skill", "revision"),)


class ReviewRow(Base):
    __tablename__ = "review_events"
    id: Mapped[str] = mapped_column(String(150), primary_key=True)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    cycle_id: Mapped[str | None] = mapped_column(ForeignKey("cycles.id", ondelete="CASCADE"), nullable=True)
    sense_id: Mapped[str] = mapped_column(ForeignKey("senses.id"))
    skill: Mapped[str] = mapped_column(String(20))
    assessment_id: Mapped[str | None] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"), nullable=True
    )
    observation: Mapped[dict] = mapped_column(J)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class ProgressRow(Base):
    __tablename__ = "progress"
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), primary_key=True)
    sense_id: Mapped[str] = mapped_column(ForeignKey("senses.id"), primary_key=True)
    skill: Mapped[str] = mapped_column(String(20), primary_key=True)
    revision: Mapped[int] = mapped_column(Integer, default=0)
    state: Mapped[dict] = mapped_column(J)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    __table_args__ = (Index("ix_due_learner", "account_id", "due_at"),)


class ExposureRow(Base):
    __tablename__ = "exposures"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    sense_id: Mapped[str] = mapped_column(ForeignKey("senses.id"))
    asset_id: Mapped[str | None] = mapped_column(ForeignKey("assets.id"), nullable=True)
    kind: Mapped[str] = mapped_column(String(30))
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class QueueRow(Base):
    __tablename__ = "vocabulary_queue"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    dedup_key: Mapped[str] = mapped_column(String(300))
    lexeme_id: Mapped[str | None] = mapped_column(ForeignKey("lexemes.id"), nullable=True)
    sense_id: Mapped[str | None] = mapped_column(ForeignKey("senses.id"), nullable=True)
    asset_id: Mapped[str | None] = mapped_column(ForeignKey("assets.id"), nullable=True)
    conversation_id: Mapped[str | None] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE"), nullable=True
    )
    span: Mapped[dict] = mapped_column(J)
    source_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    state: Mapped[str] = mapped_column(String(30), default="queued")
    __table_args__ = (UniqueConstraint("account_id", "dedup_key"),)


class ConversationRow(Base):
    __tablename__ = "conversations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    cycle_id: Mapped[str | None] = mapped_column(ForeignKey("cycles.id", ondelete="CASCADE"), nullable=True)
    state: Mapped[dict] = mapped_column(J)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class OpportunityRow(Base):
    __tablename__ = "opportunities"
    id: Mapped[str] = mapped_column(String(150), primary_key=True)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id", ondelete="CASCADE"))
    evidence: Mapped[dict] = mapped_column(J)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class WritingRow(Base):
    __tablename__ = "writing_submissions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    cycle_id: Mapped[str] = mapped_column(ForeignKey("cycles.id", ondelete="CASCADE"))
    revision_of: Mapped[str | None] = mapped_column(String(36), nullable=True)
    text: Mapped[str | None] = mapped_column(Text, nullable=True)
    state: Mapped[str] = mapped_column(String(30), default="pending")
    assessment: Mapped[dict | None] = mapped_column(J, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class JobRow(Base):
    __tablename__ = "jobs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    submission_id: Mapped[str] = mapped_column(
        ForeignKey("writing_submissions.id", ondelete="CASCADE"), unique=True
    )
    state: Mapped[str] = mapped_column(String(30), default="queued")
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    lease_token: Mapped[str | None] = mapped_column(String(36), nullable=True)
    lease_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    available_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    error_code: Mapped[str | None] = mapped_column(String(100), nullable=True)


class OperationRow(Base):
    __tablename__ = "operations"
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), primary_key=True)
    key: Mapped[str] = mapped_column(String(150), primary_key=True)
    payload_hash: Mapped[str] = mapped_column(String(64))
    response: Mapped[dict] = mapped_column(J)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class OutboxRow(Base):
    __tablename__ = "outbox"
    sequence: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    resource_type: Mapped[str] = mapped_column(String(50))
    resource_id: Mapped[str] = mapped_column(String(150))
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class ReportRow(Base):
    __tablename__ = "reports"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(30))
    resource_id: Mapped[str] = mapped_column(String(150))
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    state: Mapped[str] = mapped_column(String(30), default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class AuditRow(Base):
    __tablename__ = "audit_events"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    actor_id: Mapped[str] = mapped_column(String(100), index=True)
    action: Mapped[str] = mapped_column(String(100))
    resource_id: Mapped[str] = mapped_column(String(150))
    reason: Mapped[str] = mapped_column(Text)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class MediaRow(Base):
    __tablename__ = "media"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    object_key: Mapped[str] = mapped_column(String(500), unique=True)
    mime: Mapped[str] = mapped_column(String(50), default="audio/mp4")
    duration_seconds: Mapped[int] = mapped_column(Integer, default=0)
    checksum: Mapped[str] = mapped_column(String(64), default="")
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    deleted: Mapped[bool] = mapped_column(Boolean, default=False)


def database(url):
    engine = create_engine(url, pool_pre_ping=True)
    return engine, sessionmaker(engine, expire_on_commit=False)


class EditorialReviewRow(Base):
    __tablename__ = "editorial_reviews"
    id: Mapped[str] = mapped_column(String(150), primary_key=True)
    asset_id: Mapped[str] = mapped_column(ForeignKey("assets.id"), index=True)
    reviewer_id: Mapped[str] = mapped_column(String(100))
    payload: Mapped[dict] = mapped_column(J)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class DiagnosticRow(Base):
    __tablename__ = "diagnostics"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    scope: Mapped[list] = mapped_column(J)
    preference_revision: Mapped[int] = mapped_column(Integer)
    state: Mapped[str] = mapped_column(String(30), default="started")
    evidence: Mapped[dict] = mapped_column(J, default=dict)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class ContentGenerationJobRow(Base):
    __tablename__ = "content_generation_jobs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    brief: Mapped[dict] = mapped_column(J)
    actor_id: Mapped[str] = mapped_column(String(100))
    approved_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str] = mapped_column(String(30), default="awaiting_approval")
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    lease_token: Mapped[str | None] = mapped_column(String(36), nullable=True)
    lease_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    next_attempt_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    result_asset_id: Mapped[str | None] = mapped_column(ForeignKey("assets.id"), nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    revision: Mapped[int] = mapped_column(Integer, default=0)


class UsagePatternRow(Base):
    __tablename__ = "usage_patterns"
    id: Mapped[str] = mapped_column(String(150), primary_key=True)
    sense_id: Mapped[str] = mapped_column(ForeignKey("senses.id"), index=True)


class LexicalFormRow(Base):
    __tablename__ = "lexical_forms"
    lexeme_id: Mapped[str] = mapped_column(ForeignKey("lexemes.id"), primary_key=True)
    form: Mapped[str] = mapped_column(String(250), primary_key=True)
    canonical: Mapped[bool] = mapped_column(Boolean)


class PronunciationRow(Base):
    __tablename__ = "pronunciations"
    lexeme_id: Mapped[str] = mapped_column(ForeignKey("lexemes.id"), primary_key=True)
    pronunciation: Mapped[str] = mapped_column(String(250), primary_key=True)


class FrequencyDatasetRow(Base):
    __tablename__ = "frequency_datasets"
    id: Mapped[str] = mapped_column(String(300), primary_key=True)
    name: Mapped[str] = mapped_column(String(150))
    version: Mapped[str] = mapped_column(String(100))
    license: Mapped[str] = mapped_column(Text)
    source: Mapped[str] = mapped_column(Text)
    __table_args__ = (UniqueConstraint("name", "version"),)


class FrequencyEntryRow(Base):
    __tablename__ = "frequency_entries"
    dataset_id: Mapped[str] = mapped_column(ForeignKey("frequency_datasets.id"), primary_key=True)
    lexeme_id: Mapped[str] = mapped_column(ForeignKey("lexemes.id"), primary_key=True)
    rank: Mapped[int] = mapped_column(Integer, index=True)
    __table_args__ = (CheckConstraint("rank > 0"),)


class ClassificationRow(Base):
    __tablename__ = "classification_mappings"
    lexeme_id: Mapped[str] = mapped_column(ForeignKey("lexemes.id"), primary_key=True)
    framework: Mapped[str] = mapped_column(String(100), primary_key=True)
    edition: Mapped[str] = mapped_column(String(100), primary_key=True)
    level: Mapped[str | None] = mapped_column(String(100), nullable=True)
    source: Mapped[str] = mapped_column(Text)


class IntroductionRow(Base):
    __tablename__ = "introductions"
    id: Mapped[str] = mapped_column(String(150), primary_key=True)
    sense_id: Mapped[str] = mapped_column(ForeignKey("senses.id"), index=True)
    version: Mapped[int] = mapped_column(Integer)
    example: Mapped[str] = mapped_column(Text)
    pronunciation_audio_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    checksum: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(30), default="draft")
    demo: Mapped[bool] = mapped_column(Boolean, default=True)
    provenance: Mapped[dict] = mapped_column(J)
    review: Mapped[dict | None] = mapped_column(J, nullable=True)
    revision: Mapped[int] = mapped_column(Integer, default=0)
    __table_args__ = (UniqueConstraint("sense_id", "version"),)


class SourceManifestRow(Base):
    __tablename__ = "source_manifests"
    kind: Mapped[str] = mapped_column(String(30), primary_key=True)
    source_id: Mapped[str] = mapped_column(String(150), primary_key=True)
    version: Mapped[str] = mapped_column(String(100), primary_key=True)
    payload: Mapped[dict] = mapped_column(J)
    reviewed_actor_id: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
