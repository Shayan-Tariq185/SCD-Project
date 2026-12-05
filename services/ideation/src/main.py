import os

import httpx
from fastapi import HTTPException, Request

from scd_shared.runtime import make_app


async def ready():
    mode = os.getenv("WORKFLOW_MODE", "live")
    if mode == "replay":
        return {"bounded_debate": True, "explicit_replay": True}
    async with httpx.AsyncClient(timeout=3, trust_env=False) as client:
        response = await client.get(os.getenv("TOOLS_URL", "http://tools:8000") + "/ready")
        return {"bounded_debate": True, "tools_ready": response.status_code == 200}


app = make_app("ideation", ready)


@app.post("/workflow/{role}")
async def generate(role: str, request: Request):
    if role not in {"ideator", "gap_analyst", "skeptic"}:
        raise HTTPException(404, "Unknown debate role")
    raw = await request.body()
    if len(raw) > 262144:
        raise HTTPException(422, "Debate context too large")
    body = await request.json()
    if os.getenv("WORKFLOW_MODE", "live") == "replay":
        context = body.get("context", body)
        source = context["input"]
        # Synthetic role replay; a cited source does not make this a real observation.
        output: dict[str, object] = {"objections": []}
        if role == "ideator":
            output = {
                "items": [
                    {
                        "id": "replay-proposal",
                        "title": "Synthetic deadline planner",
                        "description": "SYNTHETIC proposal: manual deadlines and completion tracking only.",
                        "gap_id": source["gaps"][0]["id"],
                        "evidence_ids": source["gaps"][0]["evidence_ids"],
                    }
                ]
            }
        return {
            "output": output,
            "actual": {"requests": 1, "tokens": 0, "pages": 0, "steps": 1, "cost_usd": 0},
        }
    # The M5 protocol must enforce claim-before-spend. Never call hosted providers directly here.
    async with httpx.AsyncClient(timeout=25, trust_env=False, follow_redirects=False) as client:
        response = await client.post(
            os.getenv("TOOLS_URL", "http://tools:8000") + "/workflow/" + role, json=body
        )
        response.raise_for_status()
        if len(response.content) > 262144:
            raise HTTPException(503, "Debate response too large")
        return response.json()
