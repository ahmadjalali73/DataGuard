"""Create persistent results for manually triggered checks."""

import sqlalchemy as sa
from alembic import op

revision = "0001_check_runs"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "check_runs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("check_id", sa.String(80), nullable=False),
        sa.Column("dataset", sa.String(128), nullable=False),
        sa.Column("partition_column", sa.String(64), nullable=False),
        sa.Column("partition_date", sa.Date(), nullable=False),
        sa.Column("minimum", sa.BigInteger(), nullable=False),
        sa.Column("observed_count", sa.BigInteger(), nullable=True),
        sa.Column("outcome", sa.String(12), nullable=False),
        sa.Column("error_code", sa.String(40), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "(outcome IN ('passed', 'failed') AND observed_count IS NOT NULL "
            "AND observed_count >= 0 AND error_code IS NULL) OR "
            "(outcome = 'error' AND observed_count IS NULL AND error_code IS NOT NULL)",
            name="check_runs_valid_outcome",
        ),
    )


def downgrade() -> None:
    op.drop_table("check_runs")
