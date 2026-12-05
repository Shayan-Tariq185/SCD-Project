"""Owned application history only. Does not alter partner knowledge schemas."""
import sqlalchemy as sa
from alembic import op

revision = "0002_accounts"
down_revision = "0001_phase1_profiles"
branch_labels = None
depends_on = None
DOCUMENTS = ("profiles", "ideas", "idea_versions", "runs", "approvals", "conversations",
             "verdict_references")


def upgrade():
    op.create_table("users", sa.Column("id", sa.String(64), primary_key=True),
                    sa.Column("username", sa.String(64), unique=True, nullable=False),
                    sa.Column("password_hash", sa.String(300), nullable=False), schema="scd_app")
    op.create_table("sessions", sa.Column("token_hash", sa.String(64), primary_key=True),
                    sa.Column("user_id", sa.String(64), sa.ForeignKey("scd_app.users.id"), nullable=False),
                    sa.Column("csrf", sa.String(100), nullable=False),
                    sa.Column("expires_at", sa.Float(), nullable=False), schema="scd_app")
    op.create_index("ix_scd_app_sessions_user_id", "sessions", ["user_id"], schema="scd_app")
    op.create_table("auth_windows", sa.Column("key", sa.String(64), primary_key=True),
                    sa.Column("attempts", sa.Integer(), nullable=False),
                    sa.Column("expires_at", sa.Float(), nullable=False), schema="scd_app")
    for name in DOCUMENTS:
        op.create_table(name, sa.Column("id", sa.String(64), primary_key=True),
                        sa.Column("owner_id", sa.String(64), nullable=False),
                        sa.Column("version", sa.Integer(), nullable=False),
                        sa.Column("payload", sa.JSON(), nullable=False), schema="scd_app")
        op.create_index(f"ix_scd_app_{name}_owner_id", name, ["owner_id"], schema="scd_app")


def downgrade():
    for name in reversed(DOCUMENTS):
        op.drop_table(name, schema="scd_app")
    op.drop_table("sessions", schema="scd_app")
    op.drop_table("auth_windows", schema="scd_app")
    op.drop_table("users", schema="scd_app")
