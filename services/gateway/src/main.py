import os

import httpx
from fastapi import HTTPException, Request
from pydantic import ValidationError

from contracts.models import Profile, ThinRequest, ThinResult
from scd_shared.readiness import check_http
from scd_shared.runtime import make_app


def upstreams():
    return {"profile": os.getenv("PROFILE_URL", "http://profile:8000"),
            "verdict": os.getenv("VERDICT_URL", "http://verdict:8000")}


async def ready():
    return await check_http(upstreams())


def client():
    return httpx.AsyncClient(timeout=5, follow_redirects=False, trust_env=False)


app = make_app("gateway", ready)


@app.post("/dev/roundtrip", response_model=ThinResult)
async def roundtrip(payload: ThinRequest, request: Request):
    if os.getenv("SCAFFOLD_MODE", "false").lower() != "true":
        raise HTTPException(404, "Development route disabled")
    urls = upstreams()
    headers = {"x-request-id": request.state.request_id}
    try:
        async with client() as http:
            saved = await http.post(f'{urls["profile"]}/dev/profiles',
                                    json=payload.profile.model_dump(mode="json"), headers=headers)
            saved.raise_for_status()
            profile = Profile.model_validate(saved.json())
            forwarded = payload.model_copy(update={"profile": profile})
            result = await http.post(f'{urls["verdict"]}/dev/verdict',
                                     json=forwarded.model_dump(mode="json"), headers=headers)
            result.raise_for_status()
            return ThinResult.model_validate(result.json())
    except httpx.TimeoutException:
        raise HTTPException(504, "Thin-path dependency timed out") from None
    except (httpx.HTTPError, ValidationError, ValueError):
        raise HTTPException(503, "Thin-path dependency unavailable or invalid") from None
