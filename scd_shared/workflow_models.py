"""Member1 application-owned tables; isolated from partner knowledge migrations."""

from sqlalchemy import JSON, Boolean, Float, Integer, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class WorkflowBase(DeclarativeBase):
    pass


class WorkflowRow(WorkflowBase):
    __tablename__ = "wf_runs"
    __table_args__ = (
        UniqueConstraint("owner_id", "idempotency_key", name="uq_wf_owner_key"),
        {"schema": "scd_app"},
    )
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    owner_id: Mapped[str] = mapped_column(String(64), index=True)
    version: Mapped[int] = mapped_column(Integer)
    state: Mapped[str] = mapped_column(String(32), index=True)
    idempotency_key: Mapped[str] = mapped_column(String(128))
    input_digest: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict] = mapped_column(JSON)
    lease_owner: Mapped[str | None] = mapped_column(String(64), nullable=True)
    lease_until: Mapped[float] = mapped_column(Float, default=0)
    created_at: Mapped[float] = mapped_column(Float)


class WorkflowEvent(WorkflowBase):
    __tablename__ = "wf_events"
    __table_args__ = {"schema": "scd_app"}
    run_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    sequence: Mapped[int] = mapped_column(Integer, primary_key=True)
    payload: Mapped[dict] = mapped_column(JSON)


class WorkflowReservation(WorkflowBase):
    __tablename__ = "wf_reservations"
    __table_args__ = (
        UniqueConstraint("run_id", "operation_id", name="uq_wf_operation"),
        {"schema": "scd_app"},
    )
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    run_id: Mapped[str] = mapped_column(String(64), index=True)
    operation_id: Mapped[str] = mapped_column(String(200))
    owner_id: Mapped[str] = mapped_column(String(64))
    token_hash: Mapped[str] = mapped_column(String(64))
    state: Mapped[str] = mapped_column(String(32))
    allowance: Mapped[dict] = mapped_column(JSON)
    actual: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    expires_at: Mapped[float] = mapped_column(Float)
    output: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class WorkflowMutation(WorkflowBase):
    __tablename__ = "wf_mutations"
    __table_args__ = {"schema": "scd_app"}
    run_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    key: Mapped[str] = mapped_column(String(128), primary_key=True)
    digest: Mapped[str] = mapped_column(String(64))
    response: Mapped[dict] = mapped_column(JSON)


class WorkflowTrace(WorkflowBase):
    __tablename__ = "wf_trace_outbox"
    __table_args__ = {"schema": "scd_app"}
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    run_id: Mapped[str] = mapped_column(String(64), index=True)
    payload: Mapped[dict] = mapped_column(JSON)
    delivered: Mapped[bool] = mapped_column(Boolean, default=False)
