from __future__ import annotations

import os
from typing import Literal

from pydantic import Field, HttpUrl

from contracts.models import Nonempty, WireModel
from contracts.workflows import ReservationCredential, usage
from scd_shared.runtime import make_app

ALLOWED_DOMAINS = frozenset(
    {
        "hacker-news.firebaseio.com",
        "api.github.com",
        "api.stackexchange.com",
    }
)


class FetchRequest(WireModel):
    source: Literal["hackernews", "github", "stackexchange"]
    url: HttpUrl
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
        "allowlist_loaded": bool(ALLOWED_DOMAINS),
        "hosted_key_configured": bool(os.getenv("HOSTED_API_KEY")),
    }


app = make_app("tools", ready)


@app.post("/fetch")
async def fetch_source(payload: FetchRequest) -> dict[str, object]:
    """Phase 1 development fixture stub; live allowlisted HTTP arrives in Phase 2."""
    return {
        "fixture": True,
        "status": "SYNTHETIC_FIXTURE",
        "source": payload.source,
        "url": str(payload.url),
        "records": [],
        "usage": usage(requests=0, pages=0, steps=1).model_dump(mode="json"),
    }


@app.post("/llm")
async def call_hosted_llm(payload: LlmRequest) -> dict[str, object]:
    """Phase 1 development fixture stub; live hosted Gemini calls arrive in Phase 2."""
    return {
        "fixture": True,
        "status": "SYNTHETIC_FIXTURE",
        "model_id": payload.model_id or os.getenv("HOSTED_MODEL_ID", "unconfigured"),
        "output": {},
        "usage": usage(requests=0, tokens=0, steps=1).model_dump(mode="json"),
    }
