"""Persist item question language and playback observations without score penalties."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "attempts", sa.Column("question_language", sa.String(16), nullable=False, server_default="en")
    )
    op.add_column("attempts", sa.Column("questions", postgresql.JSONB(), nullable=False, server_default="[]"))
    op.add_column("attempts", sa.Column("replay_count", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("attempts", sa.Column("playback_speed", sa.Float(), nullable=False, server_default="1"))
    op.execute(
        "UPDATE attempts SET questions=assets.payload->'questions' FROM assets WHERE attempts.asset_id=assets.id"
    )


def downgrade():
    op.drop_column("attempts", "playback_speed")
    op.drop_column("attempts", "replay_count")
    op.drop_column("attempts", "questions")
    op.drop_column("attempts", "question_language")
