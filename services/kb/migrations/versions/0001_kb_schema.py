"""Knowledge base initial schema (cards, provenance, chunks, niches, stats, ingestion runs).

Revision ID: 0001_kb_schema
Revises:
Create Date: 2026-12-06
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0001_kb_schema"
down_revision = None
branch_labels = ("kb",)
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table(
        "source_provenance",
        sa.Column("provenance_group", sa.Text(), primary_key=True),
        sa.Column("primary_source", sa.Text(), nullable=False),
        sa.Column("license", sa.Text(), nullable=True),
        sa.Column("attribution", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "cards",
        sa.Column("id", sa.Text(), primary_key=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("problem", sa.Text(), nullable=False),
        sa.Column("customer", sa.Text(), nullable=False),
        sa.Column("niche_tags", sa.JSON(), nullable=False),
        sa.Column("stage", sa.Text(), nullable=True),
        sa.Column("funding_usd", sa.Float(), nullable=True),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("record_type", sa.Text(), nullable=False),
        sa.Column("source_identity", sa.Text(), nullable=False),
        sa.Column("provenance_group", sa.Text(), sa.ForeignKey("source_provenance.provenance_group"), nullable=False),
        sa.UniqueConstraint("source", "source_identity", name="uq_cards_source_identity"),
    )
    op.create_table(
        "chunks",
        sa.Column("evidence_id", sa.Text(), primary_key=True),
        sa.Column("card_id", sa.Text(), sa.ForeignKey("cards.id", ondelete="CASCADE"), nullable=False),
        sa.Column("chunk_id", sa.Text(), nullable=False),
        sa.Column("quote", sa.Text(), nullable=False),
        sa.Column("offset_start", sa.Integer(), nullable=False),
        sa.Column("offset_end", sa.Integer(), nullable=False),
        sa.Column("snapshot_version", sa.Text(), nullable=False),
        sa.Column("embedding", sa.JSON(), nullable=False),
    )
    op.create_table(
        "niches",
        sa.Column("id", sa.Text(), primary_key=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("keywords", sa.JSON(), nullable=False),
    )
    op.create_table(
        "niche_stats",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("niche_id", sa.Text(), sa.ForeignKey("niches.id", ondelete="CASCADE"), nullable=False),
        sa.Column("month", sa.Text(), nullable=False),
        sa.Column("launches", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("mentions", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("trend_label", sa.Text(), nullable=False),
    )
    op.create_table(
        "ingestion_runs",
        sa.Column("run_id", sa.Text(), primary_key=True),
        sa.Column("snapshot_version", sa.Text(), nullable=False),
        sa.Column("added", sa.Integer(), nullable=False),
        sa.Column("updated", sa.Integer(), nullable=False),
        sa.Column("dropped_duplicates", sa.Integer(), nullable=False),
        sa.Column("ran_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("ingestion_runs")
    op.drop_table("niche_stats")
    op.drop_table("niches")
    op.drop_table("chunks")
    op.drop_table("cards")
    op.drop_table("source_provenance")
