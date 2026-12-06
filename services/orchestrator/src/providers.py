"""Explicit replay adapter and fail-closed internal live protocol (partner acceptance pending)."""

import asyncio
import os

import httpx

from contracts.models import Usage
from contracts.workflows import PartnerCapabilities
from services.verdict.src.examples import example_request

LIVE_DISPATCH_SECONDS = 240


async def json_post(url, body, timeout=30):
    # Fixed configured internal destinations; no caller-provided URLs or redirect following.
    async with httpx.AsyncClient(timeout=timeout, trust_env=False, follow_redirects=False) as http:
        async with http.stream("POST", url, json=body) as response:
            response.raise_for_status()
            data = bytearray()
            async for chunk in response.aiter_bytes():
                data.extend(chunk)
                if len(data) > 262144:
                    raise ValueError("Dependency response exceeded limit")
            import json

            return json.loads(data)


class ReplayProvider:
    mode = "replay"

    async def capabilities(self):
        return PartnerCapabilities(
            protocol="m1-workflow-v1",
            mode="replay",
            snapshot="synthetic-example-v1",
            rubric="example-rubric-v1",
            prompt="example-prompt-v1",
            model="synthetic-no-model",
            fine_tuned=False,
            artifact_sha256=None,
            hosted_model=None,
            reservation_protocol="claim-before-spend-v1",
        )

    async def dispatch(self, operation, context, grant):
        await asyncio.sleep(0)  # Allows the four independent agents to overlap in offline tests.
        if operation in {"ideator", "gap_analyst", "skeptic"} and os.getenv("IDEATION_URL"):
            return await json_post(
                os.environ["IDEATION_URL"] + "/workflow/" + operation, {"context": context}
            )
        example = example_request()
        output: dict[str, object]
        if operation == "search":
            output = {
                "snapshot": "synthetic-example-v1",
                "evidence": [e.model_dump(mode="json") for e in example.evidence],
            }
        elif operation == "gaps":
            output = {
                "items": [
                    {
                        "id": "replay-gap",
                        "problem": "SYNTHETIC deadline tracking gap",
                        "evidence_ids": [e.evidence_id for e in example.evidence],
                    }
                ]
            }
        elif operation in {"demand", "competition", "feasibility", "risk"}:
            mapping = {
                "demand": {"demand_pain"},
                "competition": {"competition", "differentiation"},
                "feasibility": {"feasibility", "learning"},
                "risk": {"risk"},
            }
            output = {
                "agent": operation,
                "scores": [
                    s.model_dump(mode="json")
                    for s in example.scores
                    if s.dimension in mapping[operation]
                ],
                "estimated_effort_hours": 60 if operation == "feasibility" else None,
            }
        elif operation == "critic":
            output = {"assessment_id": context["assessment_id"], "objections": []}
        elif operation == "ideator":
            output = {
                "items": [
                    {
                        "id": "replay-proposal",
                        "title": "Synthetic deadline planner",
                        "description": "SYNTHETIC proposal: manual deadlines and completion tracking only.",
                        "gap_id": "replay-gap",
                        "evidence_ids": [e.evidence_id for e in example.evidence],
                    }
                ]
            }
        else:
            output = {"objections": []}
        return {
            "output": output,
            "actual": Usage(requests=1, tokens=0, pages=0, steps=1, cost_usd=0).model_dump(),
        }


class LiveProvider:
    mode = "live"

    async def capabilities(self):
        result = await json_post(
            os.getenv("VALIDATORS_URL", "http://validators:8000") + "/capabilities", {}
        )
        caps = PartnerCapabilities.model_validate(result)
        if caps.mode != "live" or not caps.fine_tuned or not caps.artifact_sha256:
            raise ValueError("Fine-tuned model/artifact capability is required for live workflows")
        return caps

    async def dispatch(self, operation, context, grant):
        service = {
            "search": "KB",
            "gaps": "ANALYST",
            "critic": "CRITIC",
            "ideator": "IDEATION",
            "gap_analyst": "IDEATION",
            "skeptic": "IDEATION",
        }.get(operation, "VALIDATORS")
        url = os.getenv(f"{service}_URL", f"http://{service.lower()}:8000")
        return await json_post(
            url + "/workflow/" + operation,
            {
                "context": context,
                "reservation": grant,
                "settlement_base": "http://orchestrator:8000/internal/reservations",
            },
            timeout=LIVE_DISPATCH_SECONDS - 5,
        )


def provider():
    mode = os.getenv("WORKFLOW_MODE", "live")
    if mode == "replay":
        return ReplayProvider()
    if mode == "live":
        return LiveProvider()
    raise ValueError("WORKFLOW_MODE must be live or replay")
