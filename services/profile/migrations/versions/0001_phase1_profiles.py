"""Only the thin development profile table; accounts and real runs are Phase2."""
import sqlalchemy as sa
from alembic import op

revision = "0001_phase1_profiles"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("phase1_profiles", sa.Column("user_id", sa.String(200), primary_key=True),
                    sa.Column("version", sa.Integer(), nullable=False),
                    sa.Column("payload", sa.JSON(), nullable=False), schema="scd_app")


def downgrade():
    op.drop_table("phase1_profiles", schema="scd_app")
