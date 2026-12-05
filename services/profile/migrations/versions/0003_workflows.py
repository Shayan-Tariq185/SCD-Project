"""Durable M3 application state. No partner knowledge/trace-index schema changes."""

import sqlalchemy as sa
from alembic import op

revision = "0003_workflows"
down_revision = "0002_accounts"
branch_labels = None
depends_on = None


def upgrade():
    # Frozen revision: does not import evolving runtime ORM metadata.
    op.create_table(
        "wf_runs",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("owner_id", sa.String(64), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("state", sa.String(32), nullable=False),
        sa.Column("idempotency_key", sa.String(128), nullable=False),
        sa.Column("input_digest", sa.String(64), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("lease_owner", sa.String(64)),
        sa.Column("lease_until", sa.Float(), nullable=False),
        sa.Column("created_at", sa.Float(), nullable=False),
        sa.UniqueConstraint("owner_id", "idempotency_key", name="uq_wf_owner_key"),
        schema="scd_app",
    )
    for field in ("owner_id", "state"):
        op.create_index("ix_scd_app_wf_runs_" + field, "wf_runs", [field], schema="scd_app")
    op.create_table(
        "wf_events",
        sa.Column("run_id", sa.String(64), primary_key=True),
        sa.Column("sequence", sa.Integer(), primary_key=True),
        sa.Column("payload", sa.JSON(), nullable=False),
        schema="scd_app",
    )
    op.create_table(
        "wf_reservations",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("run_id", sa.String(64), nullable=False),
        sa.Column("operation_id", sa.String(200), nullable=False),
        sa.Column("owner_id", sa.String(64), nullable=False),
        sa.Column("token_hash", sa.String(64), nullable=False),
        sa.Column("state", sa.String(32), nullable=False),
        sa.Column("allowance", sa.JSON(), nullable=False),
        sa.Column("actual", sa.JSON()),
        sa.Column("output", sa.JSON()),
        sa.Column("expires_at", sa.Float(), nullable=False),
        sa.UniqueConstraint("run_id", "operation_id", name="uq_wf_operation"),
        schema="scd_app",
    )
    op.create_index(
        "ix_scd_app_wf_reservations_run_id", "wf_reservations", ["run_id"], schema="scd_app"
    )
    op.create_table(
        "wf_mutations",
        sa.Column("run_id", sa.String(64), primary_key=True),
        sa.Column("key", sa.String(128), primary_key=True),
        sa.Column("digest", sa.String(64), nullable=False),
        sa.Column("response", sa.JSON(), nullable=False),
        schema="scd_app",
    )
    op.create_table(
        "wf_trace_outbox",
        sa.Column("id", sa.String(100), primary_key=True),
        sa.Column("run_id", sa.String(64), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("delivered", sa.Boolean(), nullable=False),
        schema="scd_app",
    )
    op.create_index(
        "ix_scd_app_wf_trace_outbox_run_id", "wf_trace_outbox", ["run_id"], schema="scd_app"
    )


def downgrade():
    for name in ("wf_trace_outbox", "wf_mutations", "wf_reservations", "wf_events", "wf_runs"):
        op.drop_table(name, schema="scd_app")
