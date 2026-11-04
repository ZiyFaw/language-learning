"""Immutable corpus and framework rights manifests bound to importing actor."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "source_manifests",
        sa.Column("kind", sa.String(30), primary_key=True),
        sa.Column("source_id", sa.String(150), primary_key=True),
        sa.Column("version", sa.String(100), primary_key=True),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.Column("reviewed_actor_id", sa.String(100), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )


def downgrade():
    op.drop_table("source_manifests")
