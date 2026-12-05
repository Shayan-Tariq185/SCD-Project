import os
import re

import httpx
from fastapi import HTTPException, Request
from fastapi.responses import Response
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

PUBLIC_PATH = re.compile(
    r"^(?:auth/(?:register|login|logout|session)|me/profile|ideas(?:/[a-zA-Z0-9_-]{1,64}"
    r"(?:/versions)?)?|runs(?:/[a-zA-Z0-9_-]{1,64}(?:/conversation)?)?|"
    r"approvals(?:/[a-zA-Z0-9_-]{1,64}/decision)?|verdict-references)$")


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


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT"])
async def account_proxy(path: str, request: Request):
    if not PUBLIC_PATH.fullmatch(path):
        raise HTTPException(404, "Route not found")
    body = await request.body()
    if len(body) > 32000:
        raise HTTPException(422, "Request is too large")
    headers = {"x-request-id": request.state.request_id}
    for name in ("cookie", "content-type", "x-csrf-token", "x-scd-client", "origin", "sec-fetch-site"):
        if name in request.headers:
            headers[name] = request.headers[name]
    try:
        async with client() as http:
            result = await http.request(request.method, f'{upstreams()["profile"]}/{path}',
                                        content=body, headers=headers)
        response = Response(result.content, status_code=result.status_code,
                            media_type="application/json", headers={"Cache-Control": "no-store"})
        for cookie in result.headers.get_list("set-cookie"):
            response.headers.append("set-cookie", cookie)
        return response
    except httpx.TimeoutException:
        raise HTTPException(504, "Account service timed out") from None
    except httpx.HTTPError:
        raise HTTPException(503, "Account service unavailable") from None
