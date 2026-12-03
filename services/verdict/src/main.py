import os

from fastapi import HTTPException, Request

from contracts.models import ThinRequest, ThinResult
from scd_shared.runtime import make_app

from .thin import transport_fixture


async def ready():
    return {"pure_fixture": True}


app = make_app("verdict", ready)


@app.post("/dev/verdict", response_model=ThinResult)
async def verdict(payload: ThinRequest, request: Request):
    if os.getenv("SCAFFOLD_MODE", "false").lower() != "true":
        raise HTTPException(404, "Development route disabled")
    return transport_fixture(payload, request.state.request_id)
