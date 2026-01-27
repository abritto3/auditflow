from alembic import op

revision = "5a8b5832673b"
down_revision = "fcac76c44154"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS uq_audit_event_daily_counts
        ON audit_event_daily_counts (day, action);
        """
    )


def downgrade():
    op.execute("DROP INDEX IF EXISTS uq_audit_event_daily_counts;")
