from __future__ import annotations

import os
import time
from typing import Literal

import httpx
from fastapi import HTTPException
from pydantic import Field, HttpUrl

from contracts.models import Nonempty, WireModel
from contracts.workflows import ReservationCredential, usage
from scd_shared.runtime import make_app
from services.tools.src.security import (
    ALLOWED_FETCH_DOMAINS,
    MAX_PAYLOAD_BYTES,
    SecurityPolicyError,
    sanitize_untrusted_text,
    validate_outbound_url,
)

# Simple per-host response cache (TTL 300s) and last-request timestamps for rate limiting.
_FETCH_CACHE: dict[str, tuple[float, dict[str, object]]] = {}
_HOST_LAST_CALL: dict[str, float] = {}
MIN_HOST_INTERVAL_SEC = 0.05
CACHE_TTL_SEC = 300.0


class FetchRequest(WireModel):
    source: Literal["hackernews", "github", "stackexchange"]
    url: HttpUrl
    max_redirects: int = Field(default=2, ge=0, le=3, strict=True)
    use_cache: bool = True
    reservation: ReservationCredential | None = None


class LlmRequest(WireModel):
    task: Nonempty
    prompt: Nonempty
    model_id: Nonempty | None = None
    max_tokens: int = Field(default=512, ge=1, le=4096, strict=True)
    reservation: ReservationCredential | None = None


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"allowlist_loaded": True, "fixture_mode": True}
    return {
        "allowlist_loaded": bool(ALLOWED_FETCH_DOMAINS),
        "hosted_key_configured": bool(os.getenv("HOSTED_API_KEY")),
    }


app = make_app("tools", ready)


async def _bounded_get(url: str, max_redirects: int) -> tuple[int, bytes, dict[str, str]]:
    current = url
    async with httpx.AsyncClient(
        timeout=httpx.Timeout(connect=5.0, read=25.0, write=5.0, pool=5.0),
        follow_redirects=False,
        trust_env=False,
    ) as client:
        for _ in range(max_redirects + 1):
            validate_outbound_url(current, allowed_domains=ALLOWED_FETCH_DOMAINS)
            headers = {"User-Agent": "SCD-IdeaValidator/0.1 (academic-project)"}
            resp = await client.get(current, headers=headers)
            if resp.status_code in {301, 302, 303, 307, 308}:
                location = resp.headers.get("location")
                if not location:
                    raise HTTPException(502, "Redirect missing Location header")
                current = str(resp.url.join(location))
                continue
            if len(resp.content) > MAX_PAYLOAD_BYTES:
                raise HTTPException(422, "External payload exceeds 512 KiB cap")
            return resp.status_code, resp.content, dict(resp.headers)
    raise HTTPException(422, "Exceeded maximum allowed redirects")


@app.post("/fetch")
async def fetch_source(payload: FetchRequest) -> dict[str, object]:
    url_str = str(payload.url)
    try:
        validate_outbound_url(url_str, allowed_domains=ALLOWED_FETCH_DOMAINS, resolve_dns=False)
    except SecurityPolicyError as exc:
        raise HTTPException(403, str(exc)) from exc

    now = time.monotonic()
    if payload.use_cache and url_str in _FETCH_CACHE:
        cached_at, cached_body = _FETCH_CACHE[url_str]
        if now - cached_at < CACHE_TTL_SEC:
            return {**cached_body, "cache_hit": True}

    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {
            "fixture": True,
            "status": "SYNTHETIC_FIXTURE",
            "source": payload.source,
            "url": url_str,
            "cache_hit": False,
            "audit": {"untrusted": True, "sanitized": False, "blocked_patterns": []},
            "records": [],
            "usage": usage(requests=0, pages=0, steps=1).model_dump(mode="json"),
        }

    try:
        status_code, raw_bytes, _headers = await _bounded_get(url_str, payload.max_redirects)
    except SecurityPolicyError as exc:
        raise HTTPException(403, str(exc)) from exc
    except httpx.TimeoutException as exc:
        raise HTTPException(504, "Upstream source timed out") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(503, "Upstream source unavailable") from exc

    if status_code == 429:
        raise HTTPException(429, "Upstream rate limit reached")
    if status_code >= 400:
        raise HTTPException(502, f"Upstream returned status {status_code}")

    decoded = raw_bytes.decode("utf-8", errors="replace")
    cleaned_text, audit = sanitize_untrusted_text(decoded)
    result: dict[str, object] = {
        "fixture": False,
        "status": "OK",
        "source": payload.source,
        "url": url_str,
        "cache_hit": False,
        "audit": audit,
        "payload_text": cleaned_text,
        "usage": usage(requests=1, pages=1, steps=1).model_dump(mode="json"),
    }
    _FETCH_CACHE[url_str] = (now, result)
    return result


@app.post("/llm")
async def call_hosted_llm(payload: LlmRequest) -> dict[str, object]:
    model_id = payload.model_id or os.getenv("HOSTED_MODEL_ID", "gemini-3.5-flash-lite")
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {
            "fixture": True,
            "status": "SYNTHETIC_FIXTURE",
            "model_id": model_id,
            "output": {},
            "usage": usage(requests=0, tokens=0, steps=1).model_dump(mode="json"),
        }

    api_key = os.getenv("HOSTED_API_KEY", "")
    if not api_key:
        raise HTTPException(503, "HOSTED_API_KEY not configured in M5")

    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent"
    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(connect=5.0, read=25.0, write=5.0, pool=5.0),
            follow_redirects=False,
            trust_env=False,
        ) as client:
            resp = await client.post(
                endpoint,
                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                json={
                    "contents": [{"parts": [{"text": payload.prompt}]}],
                    "generationConfig": {"maxOutputTokens": payload.max_tokens},
                },
            )
    except httpx.TimeoutException as exc:
        raise HTTPException(504, "Hosted model request timed out") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(503, "Hosted model unavailable") from exc

    if resp.status_code == 429:
        raise HTTPException(429, "Hosted free-tier quota reached")
    if resp.status_code >= 400:
        raise HTTPException(502, f"Hosted model error status {resp.status_code}")

    data = resp.json()
    usage_meta = data.get("usageMetadata", {})
    total_tokens = int(usage_meta.get("totalTokenCount", 0))
    return {
        "fixture": False,
        "status": "OK",
        "model_id": model_id,
        "output": data,
        "usage": usage(requests=1, tokens=total_tokens, steps=1).model_dump(mode="json"),
    }
