"""Budgeted service inference; offline evaluators may inject their own fake callbacks."""

import asyncio
import json
import os

import httpx

from contracts.models import Usage
from contracts.workflows import ReservationCredential, usage
from scd_shared.spending import SpendingError, SpendingSession, add_usage, credential_body
from services.scorer.src.inference import _CPU_QUEUE_LOCK, _load_local_gguf


class ReservedInference(SpendingSession):
    def __init__(self, credential: ReservationCredential):
        super().__init__(credential)

    async def local(self, prompt: str) -> str:
        async with _CPU_QUEUE_LOCK:
            llm = await asyncio.to_thread(
                _load_local_gguf, os.getenv("SCORER_MODEL_PATH", "/models/scorer.gguf")
            )
            if llm is None:
                # No attempt dispatched and no resource claim: hosted fallback is still possible.
                raise RuntimeError("Fine-tuned GGUF model not loaded")
            # llama.cpp enforces n_ctx=1024, bounding prompt + generated tokens.
            call_id = await self.authorize(usage(requests=1, tokens=1024))
            try:
                result = await asyncio.to_thread(
                    llm.create_chat_completion,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=256, temperature=0.0,
                )
                counts = result["usage"]
                actual = usage(requests=1, tokens=counts["total_tokens"])
                if actual.tokens != counts["prompt_tokens"] + counts["completion_tokens"]:
                    raise ValueError("Inconsistent model usage counters")
            except Exception as exc:
                raise SpendingError("Native model attempt unresolved; allowance remains held") from exc
            await self.settle(call_id, actual)
            return str(result["choices"][0]["message"]["content"])

    async def hosted(self, prompt: str) -> str:
        try:
            async with httpx.AsyncClient(timeout=60, trust_env=False, follow_redirects=False) as client:
                response = await client.post(
                    os.getenv("TOOLS_URL", "http://tools:8000") + "/llm",
                    json={"task": "score_fallback", "prompt": prompt, "max_tokens": 300,
                          "reservation": credential_body(self.credential)},
                )
                response.raise_for_status()
                result = response.json()
                if result.get("fixture") is not False:
                    raise ValueError("Hosted response must be a real, settled attempt")
                actual = Usage.model_validate(result["usage"])
                # M5 already settled this call against the same operation credential.
                self.actual = add_usage(self.actual, actual)
        except Exception as exc:
            raise SpendingError("Hosted attempt unresolved; inspect authoritative receipts") from exc
        candidates = result["output"].get("candidates", [])
        if candidates:
            parts = candidates[0].get("content", {}).get("parts", [])
            return "".join(part.get("text", "") for part in parts)
        # A settled safety block is an invalid score, not an unknown spending outcome.
        return json.dumps(result["output"])
