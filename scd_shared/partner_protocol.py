"""Internal workflow bridge: scoped reservation claim, execution and settlement.

No external provider calls occur here. An operation that fails after claim remains
unsettled for reconciliation; an uncertain operation is never refunded silently.
"""

from collections.abc import Awaitable, Callable
from typing import Any

import httpx
from fastapi import HTTPException

from contracts.models import Usage, WireModel
from contracts.workflows import ReservationCredential, usage

SETTLEMENT_BASE = "http://orchestrator:8000/internal/reservations"


class WorkflowDispatch(WireModel):
    context: dict[str, Any]
    reservation: ReservationCredential
    settlement_base: str = SETTLEMENT_BASE


async def receipt(action: str, body: dict) -> dict:
    async with httpx.AsyncClient(timeout=10, trust_env=False, follow_redirects=False) as client:
        response = await client.post(SETTLEMENT_BASE + "/" + action, json=body)
        response.raise_for_status()
        return dict(response.json())


async def execute_reserved(
    payload: WorkflowDispatch,
    operation: str,
    execute: Callable[[], Awaitable[dict]],
) -> dict:
    credential = payload.reservation.model_dump(mode="json")
    credential["token"] = payload.reservation.token.get_secret_value()
    context = payload.context
    if (
        payload.settlement_base != SETTLEMENT_BASE
        or payload.reservation.operation_id.rsplit(":", 1)[-1] != operation
        or context.get("run_id") != payload.reservation.run_id
        or context.get("profile", {}).get("user_id") != payload.reservation.owner_id
    ):
        raise HTTPException(403, "Workflow capability scope mismatch")
    claimed = await receipt("claim", credential)
    if claimed.get("authorized") is not True:
        raise HTTPException(409, "Operation already claimed or unavailable")
    allowance = Usage.model_validate(claimed["allowance"])
    actual = usage(steps=1)
    if actual.steps > allowance.steps:
        raise HTTPException(409, "No step allowance for operation")
    output = await execute()
    settled = await receipt("settle", {**credential, "actual": actual.model_dump(mode="json")})
    if settled.get("state") != "SETTLED":
        raise HTTPException(503, "Authoritative usage settlement not acknowledged")
    return {"output": output, "actual": actual.model_dump(mode="json")}
