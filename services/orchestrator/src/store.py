"""Durable workflow transactions. Never hold a database transaction over network I/O."""

import copy
import hashlib
import json
import secrets
import time
from contextlib import contextmanager
from threading import RLock
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified

from contracts.models import Usage
from contracts.workflows import Caps
from scd_shared.workflow_models import (
    WorkflowEvent,
    WorkflowMutation,
    WorkflowReservation,
    WorkflowRow,
    WorkflowTrace,
)

RESOURCES = ("requests", "tokens", "pages", "steps", "cost_usd")
TERMINAL = {"COMPLETED", "FAILED", "CANCELLED"}
TRANSITIONS = {
    "CREATED": {"CLARIFYING", "RETRIEVING"},
    "CLARIFYING": {"RETRIEVING"},
    "RETRIEVING": {"SCORING"},
    "SCORING": {"CRITIQUING"},
    "CRITIQUING": {"DECIDING"},
    "DECIDING": {"COMPLETED"},
}


def digest(value) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def zero():
    return dict.fromkeys(RESOURCES, 0)


def operation_output(reservation):
    value = reservation.output
    if value is not None and "_spending_calls" in value:
        return value.get("_operation_output")
    return value


class Store:
    # SQLite tests need serialization; PostgreSQL also locks the run row across processes.
    _lock = RLock()

    def __init__(self, engine: Engine):
        self.engine = engine

    @contextmanager
    def transaction(self, run_id: str, owner: str | None = None):
        with self._lock, Session(self.engine) as db, db.begin():
            row = db.scalar(select(WorkflowRow).where(WorkflowRow.id == run_id).with_for_update())
            if row is None or (owner is not None and row.owner_id != owner):
                raise HTTPException(404, "Workflow not found")
            row.payload = copy.deepcopy(row.payload)
            yield db, row
            flag_modified(row, "payload")

    @staticmethod
    def view(row):
        return {
            "id": row.id,
            "version": row.version,
            "state": row.state,
            "created_at": row.created_at,
            **copy.deepcopy(row.payload),
        }

    def note(self, run_id, kind, summary):
        with self.transaction(run_id) as (db, row):
            self.event(db, row, kind, summary)

    @staticmethod
    def event(db, row, kind: str, summary: str):
        row.version += 1
        seq = row.payload.get("last_sequence", 0) + 1
        row.payload["last_sequence"] = seq
        event = {
            "sequence": seq,
            "kind": kind,
            "summary": summary,
            "state": row.state,
            "run_id": row.id,
            "version": row.version,
            "mode": row.payload["mode"],
            "usage": {
                "spent": copy.deepcopy(row.payload["spent"]),
                "reserved": copy.deepcopy(row.payload["reserved"]),
            },
        }
        db.add(WorkflowEvent(run_id=row.id, sequence=seq, payload=event))
        db.add(WorkflowTrace(id=f"{row.id}:{seq}", run_id=row.id, payload=event, delivered=False))

    def create(self, owner: str, key: str, data: dict):
        if not 8 <= len(key) <= 128:
            raise HTTPException(422, "Use an idempotency key of 8 to 128 characters")
        fingerprint = digest(data)
        try:
            with self._lock, Session(self.engine) as db, db.begin():
                old = db.scalar(
                    select(WorkflowRow).where(
                        WorkflowRow.owner_id == owner, WorkflowRow.idempotency_key == key
                    )
                )
                if old:
                    if old.input_digest != fingerprint:
                        raise HTTPException(409, "Idempotency key already used for different input")
                    return self.view(old)
                run_id = uuid4().hex
                saved = copy.deepcopy(data)
                if saved["idea"]["id"] == "new":
                    saved["idea"]["id"] = run_id
                row = WorkflowRow(
                    id=run_id,
                    owner_id=owner,
                    version=0,
                    state="CREATED",
                    idempotency_key=key,
                    input_digest=fingerprint,
                    payload={
                        **saved,
                        "spent": zero(),
                        "reserved": zero(),
                        "artifacts": {},
                        "last_sequence": 0,
                    },
                    lease_owner=None,
                    lease_until=0,
                    created_at=time.time(),
                )
                db.add(row)
                self.event(db, row, "state", "Workflow created")
                db.flush()
                return self.view(row)
        except IntegrityError:
            # A concurrent identical POST won the unique owner/key race.
            with Session(self.engine) as db:
                old = db.scalar(
                    select(WorkflowRow).where(
                        WorkflowRow.owner_id == owner, WorkflowRow.idempotency_key == key
                    )
                )
                if old and old.input_digest == fingerprint:
                    return self.view(old)
            raise HTTPException(
                409, "Concurrent creation conflict; reload before retrying"
            ) from None

    def get(self, run_id, owner=None):
        with self.transaction(run_id, owner) as (_, row):
            return self.view(row)

    def list(self, owner):
        with Session(self.engine) as db:
            return [
                self.view(row)
                for row in db.scalars(
                    select(WorkflowRow)
                    .where(WorkflowRow.owner_id == owner)
                    .order_by(WorkflowRow.created_at.desc())
                    .limit(100)
                )
            ]

    def pending(self):
        with Session(self.engine) as db:
            return list(
                db.scalars(
                    select(WorkflowRow.id)
                    .where(WorkflowRow.state.in_([s for s in TRANSITIONS if s != "CLARIFYING"]))
                    .order_by(WorkflowRow.created_at)
                    .limit(20)
                )
            )

    def lease(self, run_id, worker):
        with self.transaction(run_id) as (_, row):
            if row.lease_until > time.time() and row.lease_owner != worker:
                return False
            row.lease_owner, row.lease_until = worker, time.time() + 600
            return True

    def release_lease(self, run_id, worker):
        with self.transaction(run_id) as (_, row):
            if row.lease_owner == worker:
                row.lease_owner, row.lease_until = None, 0

    def checkpoint(self, run_id, worker, state, artifacts=None):
        with self.transaction(run_id) as (db, row):
            if row.lease_owner != worker or row.lease_until <= time.time():
                raise HTTPException(409, "Worker lease expired")
            if row.state in TERMINAL or row.state == "WAITING_APPROVAL":
                raise HTTPException(409, "Workflow cannot advance")
            if (
                state != row.state
                and state not in TRANSITIONS.get(row.state, set())
                and state != "FAILED"
            ):
                raise HTTPException(409, "Illegal workflow transition")
            row.state = state
            row.lease_until = time.time() + 600
            row.payload["artifacts"].update(artifacts or {})
            self.event(db, row, "state", f"Entered {state}")
            return self.view(row)

    def clarify(self, run_id, worker):
        result = self.checkpoint(run_id, worker, "CLARIFYING")
        with self.transaction(run_id) as (db, row):
            row.payload["question"] = {"id": "customer", "text": "Who will use this idea first?"}
            self.event(db, row, "clarification", "A target customer is needed before retrieval")
        return result

    def mutate(self, run_id, owner, key, body, action):
        if not 8 <= len(key) <= 128:
            raise HTTPException(422, "A bounded idempotency key is required")
        with self.transaction(run_id, owner) as (db, row):
            prior = db.get(WorkflowMutation, (run_id, key))
            fingerprint = digest(body)
            if prior:
                if prior.digest != fingerprint:
                    raise HTTPException(409, "Mutation key reused with different input")
                return prior.response
            if row.version != body["expected_version"]:
                raise HTTPException(409, "Workflow changed; reload before deciding")
            if row.state in TERMINAL:
                raise HTTPException(409, "Workflow is already terminal")
            if action == "cancel":
                row.state = "CANCELLED"
            elif action == "answer":
                if row.state != "CLARIFYING" or body["question_id"] != "customer":
                    raise HTTPException(409, "Question is no longer pending")
                row.payload["customer"] = body["answer"]
                row.payload.pop("question", None)
                row.state = "RETRIEVING"
            elif action == "approval":
                approval = row.payload.get("approval", {})
                if row.state != "WAITING_APPROVAL" or approval.get("id") != body["approval_id"]:
                    raise HTTPException(409, "Approval is no longer pending")
                if approval["expires_at"] <= time.time():
                    raise HTTPException(409, "Approval expired; cancel this run and start again")
                if body["decision"] == "declined":
                    row.state = "CANCELLED"
                else:
                    row.payload["caps"] = Caps.model_validate(
                        approval["proposed_caps"]
                    ).model_dump()
                    row.state = approval["resume_state"]
                row.payload.pop("approval", None)
            else:
                raise HTTPException(422, "Unknown action")
            self.event(db, row, action, f"Recorded {action}")
            result = self.view(row)
            db.add(WorkflowMutation(run_id=run_id, key=key, digest=fingerprint, response=result))
            return result

    def reserve(self, run_id, operations: dict[str, dict]):
        """All-or-nothing batch. Returned capabilities are never stored in public run payloads."""
        with self.transaction(run_id) as (db, row):
            if row.state in TERMINAL or row.state in {"CLARIFYING", "WAITING_APPROVAL"}:
                raise HTTPException(409, "Run cannot dispatch")
            existing = {
                r.operation_id: r
                for r in db.scalars(
                    select(WorkflowReservation).where(WorkflowReservation.run_id == run_id)
                )
            }
            needed = zero()
            for op, allowance in operations.items():
                if op not in existing:
                    for r in RESOURCES:
                        needed[r] += allowance[r]
            required = {
                r: row.payload["spent"][r] + row.payload["reserved"][r] + needed[r]
                for r in RESOURCES
            }
            if any(required[r] > row.payload["caps"][r] for r in RESOURCES):
                proposed = {r: max(required[r], row.payload["caps"][r]) for r in RESOURCES}
                try:
                    Caps.model_validate(proposed)
                except ValueError:
                    row.state = "FAILED"
                    self.event(db, row, "budget", "Hard free-tier ceiling reached; dispatch denied")
                    return None
                row.payload["approval"] = {
                    "id": uuid4().hex,
                    "proposed_caps": proposed,
                    "expires_at": time.time() + 900,
                    "resume_state": row.state,
                }
                row.state = "WAITING_APPROVAL"
                self.event(db, row, "approval", "Extra resources require approval before dispatch")
                return None
            grants = {}
            for op, allowance in operations.items():
                reservation = existing.get(op)
                if reservation and reservation.state != "RESERVED":
                    grants[op] = {"state": reservation.state, "output": operation_output(reservation)}
                    continue
                token = secrets.token_urlsafe(32)
                if reservation is None:
                    reservation = WorkflowReservation(
                        id=uuid4().hex,
                        run_id=run_id,
                        operation_id=op,
                        owner_id=row.owner_id,
                        state="RESERVED",
                        allowance=allowance,
                        actual=None,
                        output=None,
                        token_hash="",
                        expires_at=time.time() + 300,
                    )
                    db.add(reservation)
                    for r in RESOURCES:
                        row.payload["reserved"][r] += allowance[r]
                reservation.token_hash = digest(token)
                reservation.expires_at = time.time() + 300
                grants[op] = {
                    "state": "RESERVED",
                    "run_id": run_id,
                    "owner_id": row.owner_id,
                    "operation_id": op,
                    "reservation_id": reservation.id,
                    "token": token,
                }
            self.event(db, row, "budget", "Operation allowances reserved atomically")
            return grants

    @staticmethod
    def capability(db, row, grant):
        reservation = db.get(WorkflowReservation, grant["reservation_id"])
        if (
            reservation is None
            or reservation.run_id != row.id
            or reservation.owner_id != grant["owner_id"]
            or reservation.operation_id != grant["operation_id"]
            or not secrets.compare_digest(reservation.token_hash, digest(grant["token"]))
        ):
            raise HTTPException(403, "Invalid operation capability")
        return reservation

    def spending_call(self, grant, call_id, *, allowance=None, actual=None):
        """Authorize each attempt atomically inside a claimed operation's allowance.

        A repeated authorization never permits a second dispatch. An attempt with
        an uncertain outcome keeps its full allowance held until a real receipt
        arrives. The ledger is private reservation data, not public run output.
        """
        if (allowance is None) == (actual is None):
            raise HTTPException(422, "Supply either an allowance or actual usage")
        amount = Usage.model_validate(allowance if allowance is not None else actual).model_dump()
        with self.transaction(grant["run_id"]) as (db, row):
            reservation = self.capability(db, row, grant)
            if reservation.state not in {"CLAIMED", "RECONCILING"}:
                raise HTTPException(409, "Claim operation before authorizing calls")
            ledger = copy.deepcopy(reservation.output or {"_spending_calls": {}})
            calls = ledger["_spending_calls"]
            entry = calls.get(call_id)
            if allowance is not None:
                if amount["requests"] < 1:
                    raise HTTPException(422, "Each spending call must reserve a request")
                if entry is not None:
                    return {"authorized": False, "state": entry["state"]}
                if row.state in TERMINAL or reservation.expires_at <= time.time():
                    raise HTTPException(409, "Operation expired or run ended")
                # One step belongs to the containing operation itself.
                required = zero()
                required["steps"] = 1
                for previous in calls.values():
                    held = previous["actual"] if previous["state"] == "SETTLED" else previous["allowance"]
                    for resource in RESOURCES:
                        required[resource] += held[resource]
                if any(required[r] + amount[r] > reservation.allowance[r] for r in RESOURCES):
                    raise HTTPException(409, "Call exceeds remaining operation allowance")
                calls[call_id] = {"state": "HELD", "allowance": amount, "actual": None}
                reservation.output = ledger
                return {"authorized": True, "allowance": amount}
            if entry is None:
                raise HTTPException(409, "Authorize call before settlement")
            if entry["state"] == "SETTLED":
                if entry["actual"] != amount:
                    raise HTTPException(409, "Conflicting call receipt")
                return {"state": "SETTLED"}
            entry.update(state="SETTLED", actual=amount)
            reservation.output = ledger
            if any(amount[r] > entry["allowance"][r] for r in RESOURCES):
                row.state = "FAILED"
                self.event(db, row, "error", "Call exceeded allowance; actual usage retained")
            return {"state": "SETTLED"}

    def receipt(self, grant, actual=None, output=None, release=False):
        if actual is not None:
            actual = Usage.model_validate(actual).model_dump()
        with self.transaction(grant["run_id"]) as (db, row):
            reservation = self.capability(db, row, grant)
            if actual is None and not release:
                if reservation.state != "RESERVED":
                    return {"authorized": False, "state": reservation.state}
                if reservation.expires_at <= time.time() or row.state in TERMINAL:
                    raise HTTPException(409, "Operation expired or run ended")
                reservation.state = "CLAIMED"
                return {"authorized": True, "allowance": reservation.allowance}
            if reservation.state == "SETTLED":
                if actual != reservation.actual:
                    raise HTTPException(409, "Conflicting receipt")
                return {"state": "SETTLED"}
            if release and reservation.state != "RESERVED":
                raise HTTPException(409, "A claimed operation cannot be refunded without a receipt")
            if not release and reservation.state not in {"CLAIMED", "RECONCILING"}:
                raise HTTPException(409, "Claim before settlement")
            calls = (reservation.output or {}).get("_spending_calls")
            if calls is not None and not release:
                total = zero()
                total["steps"] = 1
                for call in calls.values():
                    if call["state"] != "SETTLED":
                        raise HTTPException(409, "Uncertain call must be reconciled before settlement")
                    for resource in RESOURCES:
                        total[resource] += call["actual"][resource]
                if total != actual:
                    raise HTTPException(409, "Operation receipt must match authoritative call usage")
            for r in RESOURCES:
                row.payload["reserved"][r] -= reservation.allowance[r]
                row.payload["spent"][r] += 0 if release else actual[r]
            reservation.actual = zero() if release else actual
            reservation.output = (
                {"_spending_calls": calls, "_operation_output": output}
                if calls is not None else output
            )
            reservation.state = "RELEASED" if release else "SETTLED"
            if actual and any(actual[r] > reservation.allowance[r] for r in RESOURCES):
                row.state = "FAILED"
                self.event(db, row, "error", "Provider exceeded allowance; actual usage retained")
            self.event(
                db, row, "usage", "Receipt settled" if not release else "Unused allowance released"
            )
            return {"state": reservation.state}

    def operation(self, run_id, operation_id):
        with Session(self.engine) as db:
            row = db.scalar(
                select(WorkflowReservation).where(
                    WorkflowReservation.run_id == run_id,
                    WorkflowReservation.operation_id == operation_id,
                )
            )
            return {"state": row.state, "output": operation_output(row)} if row else None

    def save_output(self, run_id, operation_id, output):
        with self.transaction(run_id) as (db, run):
            row = db.scalar(
                select(WorkflowReservation).where(
                    WorkflowReservation.run_id == run.id,
                    WorkflowReservation.operation_id == operation_id,
                )
            )
            if row is None or row.state != "SETTLED":
                raise HTTPException(409, "An authoritative usage receipt is required")
            calls = (row.output or {}).get("_spending_calls")
            row.output = (
                {"_spending_calls": calls, "_operation_output": output}
                if calls is not None else output
            )
            self.event(db, run, "operation", f"Completed {operation_id}")
            trace = {
                "run_id": run.id,
                "operation_id": operation_id,
                "mode": run.payload["mode"],
                "actual": row.actual,
                "retry": operation_id.startswith("retry:"),
                "profile_version": run.payload["profile"]["version"],
                "idea_version": run.payload["idea"]["version"],
                "versions": run.payload["artifacts"].get("capabilities", {}),
                "model_ids": sorted(
                    {s["model"] for s in output.get("scores", []) if "model" in s}
                    | ({output["model_id"]} if isinstance(output.get("model_id"), str) else set())
                ),
            }
            db.add(
                WorkflowTrace(
                    id=f"{run.id}:op:{row.id}", run_id=run.id, payload=trace, delivered=False
                )
            )

    def uncertain(self, run_id, operation_id):
        with self.transaction(run_id) as (db, row):
            reservation = db.scalar(
                select(WorkflowReservation).where(
                    WorkflowReservation.run_id == run_id,
                    WorkflowReservation.operation_id == operation_id,
                )
            )
            if reservation and reservation.state == "CLAIMED":
                reservation.state = "RECONCILING"
            row.state = "FAILED"
            self.event(
                db, row, "error", "Dispatch outcome uncertain; allowance held for reconciliation"
            )

    def events(self, run_id, owner, after=0):
        current = self.get(run_id, owner)
        if after < 0 or after > current["last_sequence"]:
            raise HTTPException(409, "Invalid event cursor; reload workflow")
        with Session(self.engine) as db:
            return [
                e.payload
                for e in db.scalars(
                    select(WorkflowEvent)
                    .where(WorkflowEvent.run_id == run_id, WorkflowEvent.sequence > after)
                    .order_by(WorkflowEvent.sequence)
                    .limit(100)
                )
            ]
