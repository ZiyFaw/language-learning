"""Retain collection quotes no longer than their originating conversation turn."""

from alembic import op
import sqlalchemy as sa

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("vocabulary_queue", sa.Column("source_at", sa.DateTime(timezone=True), nullable=True))
    op.execute(
        "UPDATE vocabulary_queue SET source_at=conversations.created_at FROM conversations WHERE vocabulary_queue.conversation_id=conversations.id"
    )


def downgrade():
    op.drop_column("vocabulary_queue", "source_at")
