"""Only M5 contacts the hosted provider; every external request needs a budget grant."""

import json
import os
import re

import httpx
from fastapi import HTTPException

from contracts.workflows import ReservationCredential, usage
from scd_shared.spending import SpendingError, SpendingSession
from services.tools.src.security import MAX_PAYLOAD_BYTES


async def provider_post(model: str, method: str, contents: dict, api_key: str) -> dict:
    # model and method are selected by this service, not arbitrary caller URLs.
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:{method}"
    async with httpx.AsyncClient(
        timeout=httpx.Timeout(connect=5, read=25, write=5, pool=5),
        trust_env=False, follow_redirects=False,
    ) as client:
        async with client.stream(
            "POST", endpoint, headers={"x-goog-api-key": api_key}, json=contents
        ) as response:
            response.raise_for_status()
            data = bytearray()
            async for chunk in response.aiter_bytes():
                data.extend(chunk)
                if len(data) > MAX_PAYLOAD_BYTES:
                    raise ValueError("Hosted response exceeds 512 KiB")
            result = json.loads(data)
            if not isinstance(result, dict):
                raise ValueError("Hosted response must be an object")
            return result


async def generate_budgeted(
    prompt: str, model_id: str | None, max_tokens: int, reservation: ReservationCredential
) -> dict:
    configured = os.getenv("HOSTED_MODEL_ID", "gemini-3.5-flash-lite")
    if model_id is not None and model_id != configured:
        raise HTTPException(403, "Only the configured hosted model is permitted")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", configured):
        raise HTTPException(503, "Invalid configured model identifier")
    if os.getenv("HOSTED_FREE_TIER_CONFIRMED", "false").lower() != "true":
        raise HTTPException(503, "Human free-quota and billing-disabled confirmation required")
    api_key = os.getenv("HOSTED_API_KEY", "")
    if not api_key:
        raise HTTPException(503, "HOSTED_API_KEY not configured in M5")

    session = SpendingSession(reservation)
    contents = {"contents": [{"parts": [{"text": prompt}]}]}
    # Counting is an external request too. It consumes one request but generates no tokens.
    count_id = await session.authorize(usage(requests=1))
    try:
        counted = await provider_post(configured, "countTokens", contents, api_key)
        input_tokens = usage(tokens=counted["totalTokens"]).tokens
    except Exception as exc:
        raise SpendingError("Token-count request unresolved; allowance remains held") from exc
    await session.settle(count_id, usage(requests=1))
    if input_tokens + max_tokens > 8192:
        raise SpendingError("Hosted request exceeds the bounded 8192-token attempt limit")
    # Bounded against the operation allowance; no model dispatch if denied.
    generation_id = await session.authorize(usage(requests=1, tokens=input_tokens + max_tokens))
    try:
        output = await provider_post(configured, "generateContent", {
            **contents,
            "generationConfig": {"maxOutputTokens": max_tokens, "candidateCount": 1,
                                 "responseMimeType": "application/json"},
        }, api_key)
        # Never default missing token usage to zero. It would permit false refunds.
        actual = usage(requests=1, tokens=output["usageMetadata"]["totalTokenCount"])
    except Exception as exc:
        raise SpendingError("Hosted generation unresolved; allowance remains held") from exc
    await session.settle(generation_id, actual)
    return {"fixture": False, "status": "OK", "model_id": configured,
            "output": output, "usage": session.actual.model_dump(mode="json")}
