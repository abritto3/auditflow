from alembic import op

revision = 'fcac76c44154'
down_revision = 'd8a8e14bc6ea'
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        """
        CREATE MATERIALIZED VIEW IF NOT EXISTS audit_event_daily_counts AS
        SELECT
          date_trunc('day', created_at) AS day,
          action,
          count(*)::bigint AS event_count
        FROM audit_events
        GROUP BY 1, 2;
        """
    )

    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_audit_event_daily_counts_day
        ON audit_event_daily_counts (day);
        """
    )


def downgrade():
    op.execute("DROP MATERIALIZED VIEW IF EXISTS audit_event_daily_counts;")
