"""Versioned dedicated introductions and conversation collection sources."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "introductions",
        sa.Column("id", sa.String(150), primary_key=True),
        sa.Column("sense_id", sa.String(150), sa.ForeignKey("senses.id"), nullable=False, index=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("example", sa.Text(), nullable=False),
        sa.Column("pronunciation_audio_key", sa.String(500), nullable=True),
        sa.Column("checksum", sa.String(64), nullable=False),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("demo", sa.Boolean(), nullable=False),
        sa.Column("provenance", postgresql.JSONB(), nullable=False),
        sa.Column("review", postgresql.JSONB(), nullable=True),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.UniqueConstraint("sense_id", "version"),
    )
    op.add_column("cycles", sa.Column("introduction_id", sa.String(150), nullable=True))
    op.create_foreign_key("fk_cycle_introduction", "cycles", "introductions", ["introduction_id"], ["id"])
    op.alter_column("vocabulary_queue", "asset_id", existing_type=sa.String(150), nullable=True)
    op.add_column("vocabulary_queue", sa.Column("conversation_id", sa.String(36), nullable=True))
    op.create_foreign_key(
        "fk_queue_conversation",
        "vocabulary_queue",
        "conversations",
        ["conversation_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade():
    op.drop_constraint("fk_queue_conversation", "vocabulary_queue", type_="foreignkey")
    op.drop_column("vocabulary_queue", "conversation_id")
    # Forward-only if source-less conversation collections exist; never silently delete learner work.
    op.alter_column("vocabulary_queue", "asset_id", existing_type=sa.String(150), nullable=False)
    op.drop_constraint("fk_cycle_introduction", "cycles", type_="foreignkey")
    op.drop_column("cycles", "introduction_id")
    op.drop_table("introductions")
