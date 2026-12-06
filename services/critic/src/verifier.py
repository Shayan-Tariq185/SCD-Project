from __future__ import annotations

from typing import Any

from contracts.models import Dimension, Evidence, Nonempty, WireModel
from jobs.ingestion.pipeline import tokenize
from services.tools.src.security import sanitize_untrusted_text

STOPWORDS = frozenset({"the", "a", "an", "and", "or", "is", "are", "to", "for", "of", "in", "on", "with"})


class ClaimItem(WireModel):
    claim_id: Nonempty
    text: Nonempty
    quoted_text: str | None = None
    evidence_ids: list[Nonempty] = []


class ObjectionItem(WireModel):
    objection_id: Nonempty
    dimension: Dimension
    text: Nonempty
    evidence_ids: list[Nonempty] = []


def _content_tokens(text: str) -> set[str]:
    return {t for t in tokenize(text) if t not in STOPWORDS and len(t) > 1}


def verify_claim(
    claim: ClaimItem,
    evidence_by_id: dict[str, Evidence],
) -> dict[str, Any]:
    """Verify evidence existence, quote match, content support, and injection safety."""
    _, claim_audit = sanitize_untrusted_text(claim.text)
    if claim_audit["sanitized"]:
        return {
            "claim_id": claim.claim_id,
            "supported": False,
            "reason": "Blocked prompt-injection or tool-escalation directive in claim",
            "blocked_injection": True,
            "valid_evidence_ids": [],
        }

    if not claim.evidence_ids:
        return {
            "claim_id": claim.claim_id,
            "supported": False,
            "reason": "No evidence_ids provided",
            "blocked_injection": False,
            "valid_evidence_ids": [],
        }

    missing_ids = [eid for eid in claim.evidence_ids if eid not in evidence_by_id]
    if missing_ids:
        return {
            "claim_id": claim.claim_id,
            "supported": False,
            "reason": f"Unknown evidence_ids: {', '.join(missing_ids)}",
            "blocked_injection": False,
            "valid_evidence_ids": [],
        }

    matched_quotes: list[str] = []
    blocked_in_ev = False
    for eid in claim.evidence_ids:
        raw_quote = evidence_by_id[eid].quote
        cleaned_quote, ev_audit = sanitize_untrusted_text(raw_quote)
        if ev_audit["sanitized"]:
            blocked_in_ev = True
        matched_quotes.append(cleaned_quote)

    combined_evidence = " ".join(matched_quotes)
    if blocked_in_ev:
        return {
            "claim_id": claim.claim_id,
            "supported": False,
            "reason": "Cited evidence contains model-directed instructions",
            "blocked_injection": True,
            "valid_evidence_ids": [],
        }
    if claim.quoted_text:
        if claim.quoted_text.strip().lower() not in combined_evidence.lower():
            return {
                "claim_id": claim.claim_id,
                "supported": False,
                "reason": "Provided quoted_text does not match cited evidence",
                "blocked_injection": blocked_in_ev,
                "valid_evidence_ids": [],
            }

    claim_toks = _content_tokens(claim.text)
    ev_toks = _content_tokens(combined_evidence)
    overlap = len(claim_toks & ev_toks) / max(len(claim_toks), 1)
    if overlap < 0.25:
        return {
            "claim_id": claim.claim_id,
            "supported": False,
            "reason": "Claim text is not supported by cited evidence content",
            "blocked_injection": blocked_in_ev,
            "valid_evidence_ids": [],
        }

    return {
        "claim_id": claim.claim_id,
        "supported": True,
        "reason": "Supported by verified evidence quote",
        "blocked_injection": blocked_in_ev,
        "valid_evidence_ids": list(claim.evidence_ids),
    }


def verify_objections(
    objections: list[ObjectionItem],
    evidence_by_id: dict[str, Evidence],
) -> tuple[list[dict[str, Any]], int]:
    """Verify and deduplicate challenge objections by objection_id."""
    seen_ids: set[str] = set()
    accepted: list[dict[str, Any]] = []
    blocked = 0
    for obj in objections:
        if obj.objection_id in seen_ids:
            continue
        seen_ids.add(obj.objection_id)
        res = verify_claim(
            ClaimItem(claim_id=obj.objection_id, text=obj.text, evidence_ids=obj.evidence_ids),
            evidence_by_id,
        )
        if res["blocked_injection"]:
            blocked += 1
        if res["supported"]:
            accepted.append(
                {
                    "objection_id": obj.objection_id,
                    "dimension": obj.dimension,
                    "evidence_ids": res["valid_evidence_ids"],
                }
            )
    return accepted, blocked
