"""add full text search index for audit events

Revision ID: a1a9848f2e71
Revises: 5a8b5832673b
Create Date: 2026-01-30 13:38:30.244713

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a1a9848f2e71"
down_revision: str | None = "5a8b5832673b"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade():
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_audit_events_fts
        ON audit_events
        USING GIN (
          to_tsvector(
            'english',
            coalesce(actor_id,'') || ' ' ||
            coalesce(action,'') || ' ' ||
            coalesce(entity_type,'') || ' ' ||
            coalesce(entity_id,'') || ' ' ||
            coalesce(payload::text,'')
          )
        );
        """
    )


def downgrade():
    op.execute("DROP INDEX IF EXISTS idx_audit_events_fts;")
