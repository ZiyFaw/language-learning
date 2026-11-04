"""Keep acknowledged preference revisions for offline item activation."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "preference_snapshots",
        sa.Column(
            "account_id", sa.String(100), sa.ForeignKey("accounts.id", ondelete="CASCADE"), primary_key=True
        ),
        sa.Column("language", sa.String(30), primary_key=True),
        sa.Column("revision", sa.Integer(), primary_key=True),
        sa.Column("preferences", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.execute(
        "INSERT INTO preference_snapshots (account_id, language, revision, preferences) SELECT account_id, language, revision, preferences FROM profiles"
    )


def downgrade():
    op.drop_table("preference_snapshots")
