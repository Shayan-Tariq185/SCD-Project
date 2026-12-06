import asyncio
import json
import os
from contextlib import asynccontextmanager, suppress
from functools import lru_cache

import httpx
from fastapi import Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from contracts.workflows import (
    ReservationCall,
    ReservationCallSettlement,
    ReservationCredential,
    ReservationSettlement,
    WorkflowAnswer,
    WorkflowApproval,
    WorkflowCancel,
    WorkflowRevision,
    WorkflowStart,
)
from scd_shared.runtime import make_app
from scd_shared.workflow_models import WorkflowRow, WorkflowTrace
from services.profile.src.account_routes import accounts
from services.profile.src.account_routes import identity as account_identity
from services.profile.src.repository import database_engine

from .engine import Coordinator
from .providers import json_post, provider
from .store import TERMINAL, Store


@lru_cache
def coordinator():
    async def config():
        async with httpx.AsyncClient(timeout=5, trust_env=False) as client:
            response = await client.get(os.getenv("VERDICT_URL", "http://verdict:8000") + "/config")
            response.raise_for_status()
            return response.json()

    async def verdict(payload):
        return await json_post(
            os.getenv("VERDICT_URL", "http://verdict:8000") + "/verdict",
            payload.model_dump(mode="json"),
        )

    return Coordinator(Store(database_engine()), provider(), verdict, config)


async def ready():
    layer = coordinator()
    with layer.store.engine.connect() as db:
        db.execute(select(WorkflowRow.id).limit(0))
    await layer.config_call()
    async with httpx.AsyncClient(timeout=3, trust_env=False) as client:
        response = await client.get(os.getenv("IDEATION_URL", "http://ideation:8000") + "/ready")
        response.raise_for_status()
    if layer.provider.mode == "live":
        await layer.provider.capabilities()
    return {"workflow_tables": True, "explicit_mode_valid": True}


app = make_app("orchestrator", ready)


async def worker():
    while True:
        try:
            layer = coordinator()
            for run_id in layer.store.pending()[:2]:
                await layer.drive(run_id)
            if layer.provider.mode == "live":
                await deliver_traces(layer.store)
        except Exception:
            pass  # Readiness exposes unavailable schema; never log connection strings.
        await asyncio.sleep(1)


async def deliver_traces(store):
    with Session(store.engine) as db:
        records = [
            (row.id, row.payload)
            for row in db.scalars(
                select(WorkflowTrace).where(WorkflowTrace.delivered.is_(False)).limit(10)
            )
        ]
    for trace_id, payload in records:
        # M13 must deduplicate trace_id; a lost response may cause delivery again.
        result = await json_post(
            os.getenv("AGENTOPS_URL", "http://agentops:8000") + "/workflow/traces",
            {"trace_id": trace_id, "event": payload},
        )
        if result.get("trace_id") != trace_id:
            raise ValueError("Trace acknowledgement mismatch")
        with Session(store.engine) as db, db.begin():
            row = db.get(WorkflowTrace, trace_id)
            if row:
                row.delivered = True


@asynccontextmanager
async def lifespan(_app):
    task = asyncio.create_task(worker())
    yield
    task.cancel()
    with suppress(asyncio.CancelledError):
        await task


app.router.lifespan_context = lifespan


def identity(request: Request):
    if not request.cookies.get("scd_session"):
        raise HTTPException(401, "Please log in again")
    return account_identity(request, accounts())


def key(request):
    return request.headers.get("idempotency-key", "")


@app.post("/runs", status_code=201)
async def start(payload: WorkflowStart, request: Request, account=Depends(identity)):
    return await coordinator().start(account.user_id, key(request), payload)


@app.post("/discover", status_code=201)
async def discover(payload: WorkflowStart, request: Request, account=Depends(identity)):
    return await coordinator().start(account.user_id, key(request), payload, "discover")


@app.get("/runs")
async def runs(account=Depends(identity)):
    return {"items": coordinator().store.list(account.user_id)}


@app.post("/runs/{run_id}/challenge", status_code=201)
@app.post("/runs/{run_id}/whatif", status_code=201)
async def revision(
    run_id: str, payload: WorkflowRevision, request: Request, account=Depends(identity)
):
    layer = coordinator()
    source = layer.store.get(run_id, account.user_id)
    if (
        source["state"] != "COMPLETED"
        or source["version"] != payload.expected_version
        or payload.source_run_id != run_id
        or source["kind"] == "discover"
    ):
        raise HTTPException(409, "Select the current completed validation before revising")
    return await layer.start(
        account.user_id,
        key(request),
        WorkflowStart(
            profile_version=source["profile"]["version"],
            idea_id=source["idea"]["id"],
            idea_version=source["idea"]["version"],
            customer=source["customer"],
            caps=payload.caps,
        ),
        request.url.path.rsplit("/", 1)[-1],
        payload.model_dump(),
    )


@app.get("/runs/{run_id}")
async def run(run_id: str, account=Depends(identity)):
    return coordinator().store.get(run_id, account.user_id)


@app.post("/runs/{run_id}/answer")
async def answer(run_id: str, payload: WorkflowAnswer, request: Request, account=Depends(identity)):
    return coordinator().store.mutate(
        run_id, account.user_id, key(request), payload.model_dump(), "answer"
    )


@app.post("/runs/{run_id}/approval")
async def approve(
    run_id: str, payload: WorkflowApproval, request: Request, account=Depends(identity)
):
    return coordinator().store.mutate(
        run_id, account.user_id, key(request), payload.model_dump(), "approval"
    )


@app.post("/runs/{run_id}/cancel")
async def cancel(run_id: str, payload: WorkflowCancel, request: Request, account=Depends(identity)):
    return coordinator().store.mutate(
        run_id, account.user_id, key(request), payload.model_dump(), "cancel"
    )


@app.get("/runs/{run_id}/events")
async def events(run_id: str, request: Request, account=Depends(identity)):
    cursor = request.headers.get("last-event-id", f"{run_id}:0")
    try:
        prefix, number = cursor.rsplit(":", 1)
        after = int(number)
        if prefix != run_id:
            raise ValueError()
    except ValueError:
        raise HTTPException(409, "Invalid event cursor; reload workflow") from None
    store = coordinator().store
    store.events(run_id, account.user_id, after)

    async def stream():
        nonlocal after
        # Finite stream forces a session recheck on reconnect.
        for _ in range(30):
            if await request.is_disconnected():
                break
            items = store.events(run_id, account.user_id, after)
            for item in items:
                after = item["sequence"]
                yield f"id: {run_id}:{after}\nevent: progress\ndata: {json.dumps(item)}\n\n"
            if store.get(run_id, account.user_id)["state"] in TERMINAL and not items:
                break
            yield ": heartbeat\n\n"
            await asyncio.sleep(1)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )


@app.post("/internal/reservations/claim")
async def claim(payload: ReservationCredential):
    return coordinator().store.receipt(
        {**payload.model_dump(), "token": payload.token.get_secret_value()}
    )


@app.post("/internal/reservations/settle")
async def settle(payload: ReservationSettlement):
    return coordinator().store.receipt(
        {**payload.model_dump(), "token": payload.token.get_secret_value()},
        payload.actual.model_dump(),
    )


@app.post("/internal/reservations/authorize-call")
async def authorize_call(payload: ReservationCall):
    return coordinator().store.spending_call(
        {**payload.model_dump(), "token": payload.token.get_secret_value()},
        payload.call_id,
        allowance=payload.allowance.model_dump(),
    )


@app.post("/internal/reservations/settle-call")
async def settle_call(payload: ReservationCallSettlement):
    return coordinator().store.spending_call(
        {**payload.model_dump(), "token": payload.token.get_secret_value()},
        payload.call_id,
        actual=payload.actual.model_dump(),
    )
