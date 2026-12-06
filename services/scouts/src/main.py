from __future__ import annotations

import json
import os
from datetime import UTC, datetime
from typing import Literal

import httpx
from fastapi import HTTPException
from pydantic import Field

from contracts.models import Nonempty, WireModel
from scd_shared.readiness import check_http
from scd_shared.runtime import make_app
from services.scouts.src.normalizer import (
    normalize_github,
    normalize_hackernews,
    normalize_stackexchange,
)


class ScoutRequest(WireModel):
    sources: list[Literal["hackernews", "github", "stackexchange"]] = Field(min_length=1)
    query: Nonempty
    limit: int = Field(default=10, ge=1, le=100, strict=True)


async def ready() -> dict[str, bool]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {"fixture_mode": True}
    return await check_http({"tools": os.getenv("TOOLS_URL", "http://tools:8000")})


app = make_app("scouts", ready)


async def _fetch_via_m5(source: str, url: str) -> dict[str, object]:
    tools_url = os.getenv("TOOLS_URL", "http://tools:8000").rstrip("/")
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=False, trust_env=False) as client:
        resp = await client.post(f"{tools_url}/fetch", json={"source": source, "url": url})
        resp.raise_for_status()
        return dict(resp.json())


@app.post("/scout")
async def run_scout(payload: ScoutRequest) -> dict[str, object]:
    if os.getenv("FIXTURE_MODE", "false").lower() == "true":
        return {
            "fixture": True,
            "status": "SYNTHETIC_FIXTURE",
            "sources": payload.sources,
            "query": payload.query,
            "collected": 0,
            "cards": [],
        }

    now = datetime.now(tz=UTC)
    cards = []
    for source in payload.sources:
        if source == "github":
            url = f"https://api.github.com/search/repositories?q={payload.query}&per_page={min(payload.limit, 20)}"
            res = await _fetch_via_m5("github", url)
            raw_data = json.loads(str(res.get("payload_text") or "{}"))
            for item in raw_data.get("items", []):
                card = normalize_github(item, fetched_at=now)
                if card:
                    cards.append(card.model_dump(mode="json"))
        elif source == "stackexchange":
            url = (
                "https://api.stackexchange.com/2.3/search/advanced"
                f"?order=desc&sort=votes&q={payload.query}&site=softwareengineering&pagesize={min(payload.limit, 20)}"
            )
            res = await _fetch_via_m5("stackexchange", url)
            raw_data = json.loads(str(res.get("payload_text") or "{}"))
            for item in raw_data.get("items", []):
                card = normalize_stackexchange(item, fetched_at=now)
                if card:
                    cards.append(card.model_dump(mode="json"))
        elif source == "hackernews":
            url = "https://hacker-news.firebaseio.com/v0/showstories.json"
            res = await _fetch_via_m5("hackernews", url)
            ids = json.loads(str(res.get("payload_text") or "[]"))[: min(payload.limit, 10)]
            for item_id in ids:
                item_res = await _fetch_via_m5(
                    "hackernews", f"https://hacker-news.firebaseio.com/v0/item/{item_id}.json"
                )
                item_data = json.loads(str(item_res.get("payload_text") or "{}"))
                card = normalize_hackernews(item_data, fetched_at=now)
                if card:
                    cards.append(card.model_dump(mode="json"))
        else:
            raise HTTPException(422, f"Unsupported source: {source}")

    return {
        "fixture": False,
        "status": "OK",
        "sources": payload.sources,
        "query": payload.query,
        "collected": len(cards),
        "cards": cards,
    }
