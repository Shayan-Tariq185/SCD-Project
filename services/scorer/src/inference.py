from __future__ import annotations

import asyncio
import json
import os
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

import httpx

from contracts.models import Abstention, Dimension, DimensionScore, Evidence, Versions
from rubrics import load_rubric
from scd_shared.spending import SpendingError

InferenceFn = Callable[[str], Awaitable[str]]
_CPU_QUEUE_LOCK = asyncio.Semaphore(1)
_CACHED_LLM: Any = None


def _load_local_gguf(model_path: str) -> Any:
    global _CACHED_LLM
    if _CACHED_LLM is not None:
        return _CACHED_LLM
    if not Path(model_path).is_file():
        return None
    try:
        from llama_cpp import Llama  # type: ignore[import-not-found]
    except ImportError:
        return None
    _CACHED_LLM = Llama(model_path=model_path, n_ctx=1024, n_threads=4, verbose=False)
    return _CACHED_LLM


async def run_local_model(prompt: str) -> str:
    model_path = os.getenv("SCORER_MODEL_PATH", "/models/scorer.gguf")
    llm = _load_local_gguf(model_path)
    if llm is None:
        raise RuntimeError("Fine-tuned GGUF model not loaded")
    async with _CPU_QUEUE_LOCK:
        result = await asyncio.to_thread(
            llm.create_chat_completion,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=256,
            temperature=0.0,
        )
    return str(result["choices"][0]["message"]["content"])


async def call_m5_fallback(prompt: str, *, model_id: str | None = None) -> str:
    tools_url = os.getenv("TOOLS_URL", "http://tools:8000").rstrip("/")
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=False, trust_env=False) as client:
        resp = await client.post(
            f"{tools_url}/llm",
            json={"task": "score_fallback", "prompt": prompt, "model_id": model_id, "max_tokens": 300},
        )
        resp.raise_for_status()
        data = resp.json()
    output = data.get("output", {})
    if isinstance(output, str):
        return output
    candidates = output.get("candidates") if isinstance(output, dict) else None
    if isinstance(candidates, list) and candidates:
        parts = candidates[0].get("content", {}).get("parts", [])
        if parts:
            return str(parts[0].get("text", ""))
    return json.dumps(output)


def parse_and_validate_score(
    raw_text: str,
    *,
    dimension: Dimension,
    valid_evidence_ids: set[str],
    rubric_version: str,
    model_id: str,
    prompt_version: str,
) -> DimensionScore:
    payload = json.loads(raw_text)
    if not isinstance(payload, dict):
        raise ValueError("Scorer output must be a JSON object")
    payload.setdefault("dimension", dimension)
    payload.setdefault("rubric_version", rubric_version)
    payload.setdefault("model", model_id)
    payload.setdefault("prompt_version", prompt_version)
    payload.setdefault("features", {})
    score = DimensionScore.model_validate(payload)
    if score.dimension != dimension:
        raise ValueError(f"Expected dimension {dimension}, got {score.dimension}")
    if (score.model, score.rubric_version, score.prompt_version) != (
        model_id, rubric_version, prompt_version
    ):
        raise ValueError("Model output cannot override actual model/rubric/prompt provenance")
    unknown = [eid for eid in score.evidence_ids if eid not in valid_evidence_ids]
    if unknown:
        raise ValueError(f"Cited unknown evidence_ids: {', '.join(unknown)}")
    return score


async def score_with_retry_and_fallback(
    *,
    dimension: Dimension,
    idea_text: str,
    evidence: list[Evidence],
    rubric_version: str,
    prompt_version: str,
    model_id: str,
    local_infer: InferenceFn = run_local_model,
    hosted_infer: InferenceFn = call_m5_fallback,
) -> dict[str, Any]:
    """Score one dimension: try local model -> retry once on invalid JSON -> M5 fallback -> abstain."""
    valid_ids = {ev.evidence_id for ev in evidence}
    if not valid_ids:
        abstention = Abstention(
            dimension=dimension,
            status="ABSTAINED",
            reason="No retrieved evidence available for scoring",
            missing=["evidence"],
            evidence_ids=[],
            versions=Versions(
                engine="m10-scorer",
                rubric=rubric_version,
                prompt=prompt_version,
                config="v1",
                profile="v1",
                idea="v1",
                model=model_id,
                evidence_snapshot="none",
            ),
        )
        return {
            "result": abstention.model_dump(mode="json"),
            "native_valid": False,
            "retried": False,
            "fallback_used": False,
            "model": model_id,
        }

    rubric = load_rubric(dimension, rubric_version)
    prompt = json.dumps(
        {
            "dimension": dimension,
            "anchors": rubric["anchors"],
            "idea": idea_text,
            "evidence": [{"evidence_id": e.evidence_id, "quote": e.quote} for e in evidence],
        }
    )

    native_valid = False
    retried = False
    fallback_used = False

    for attempt in range(2):
        try:
            raw = await local_infer(
                prompt if attempt == 0 else f"Return ONLY valid JSON matching DimensionScore.\n{prompt}"
            )
            parsed = parse_and_validate_score(
                raw,
                dimension=dimension,
                valid_evidence_ids=valid_ids,
                rubric_version=rubric_version,
                model_id=model_id,
                prompt_version=prompt_version,
            )
            native_valid = attempt == 0
            retried = attempt == 1
            return {
                "result": parsed.model_dump(mode="json"),
                "native_valid": native_valid,
                "retried": retried,
                "fallback_used": False,
                "model": model_id,
            }
        except SpendingError:
            # A request may already have spent resources. Never retry/refund an unknown outcome.
            raise
        except Exception:
            if attempt == 0:
                retried = True

    # Hosted fallback via M5
    try:
        fallback_used = True
        hosted_model = os.getenv("HOSTED_MODEL_ID", "gemini-3.5-flash-lite")
        raw_fb = await hosted_infer(prompt)
        parsed_fb = parse_and_validate_score(
            raw_fb,
            dimension=dimension,
            valid_evidence_ids=valid_ids,
            rubric_version=rubric_version,
            model_id=hosted_model,
            prompt_version=prompt_version,
        )
        return {
            "result": parsed_fb.model_dump(mode="json"),
            "native_valid": False,
            "retried": retried,
            "fallback_used": True,
            "model": hosted_model,
        }
    except SpendingError:
        raise
    except Exception:
        abstention = Abstention(
            dimension=dimension,
            status="ABSTAINED",
            reason="Local scorer and hosted fallback failed schema/evidence validation",
            missing=["valid_model_output"],
            evidence_ids=sorted(valid_ids),
            versions=Versions(
                engine="m10-scorer",
                rubric=rubric_version,
                prompt=prompt_version,
                config="v1",
                profile="v1",
                idea="v1",
                model=model_id,
                evidence_snapshot=evidence[0].snapshot_version,
            ),
        )
        return {
            "result": abstention.model_dump(mode="json"),
            "native_valid": False,
            "retried": retried,
            "fallback_used": fallback_used,
            "model": model_id,
        }
