import os
import re

import httpx
from fastapi import HTTPException, Request
from fastapi.responses import Response, StreamingResponse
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
WORKFLOW_PATH = re.compile(r"^(?:discover|workflows(?:/[a-f0-9]{32}(?:/(?:events|answer|approval|cancel|challenge|whatif))?)?)$")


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
    workflow = WORKFLOW_PATH.fullmatch(path) is not None
    if not workflow and not PUBLIC_PATH.fullmatch(path):
        raise HTTPException(404, "Route not found")
    body = await request.body()
    if len(body) > 32000:
        raise HTTPException(422, "Request is too large")
    headers = {"x-request-id": request.state.request_id}
    for name in ("cookie", "content-type", "x-csrf-token", "x-scd-client", "origin", "sec-fetch-site", "idempotency-key", "last-event-id"):
        if name in request.headers:
            headers[name] = request.headers[name]
    try:
        base = os.getenv("ORCHESTRATOR_URL", "http://orchestrator:8000") if workflow else upstreams()["profile"]
        route = path.replace("workflows", "runs", 1) if workflow else path
        if workflow and path.endswith("/events") and request.method == "GET":
            http = httpx.AsyncClient(timeout=40, trust_env=False, follow_redirects=False)
            try:
                result = await http.send(http.build_request("GET", f'{base}/{route}', headers=headers), stream=True)
            except Exception:
                await http.aclose()
                raise

            async def chunks():
                try:
                    async for chunk in result.aiter_bytes():
                        yield chunk
                finally:
                    await result.aclose()
                    await http.aclose()

            return StreamingResponse(chunks(), status_code=result.status_code,
                media_type=result.headers.get("content-type", "text/event-stream"),
                headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})
        async with client() as http:
            result = await http.request(request.method, f'{base}/{route}',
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
