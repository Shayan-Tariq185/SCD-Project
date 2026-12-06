from __future__ import annotations

from collections import defaultdict
from typing import Any

from contracts.models import IdeaCard
from contracts.workflows import Gap
from services.kb.src.retrieval import HybridIndex


def classify_trend(monthly_series: list[dict[str, Any]]) -> str:
    """Classify niche trend from actual publication months without fabricating missing months."""
    if len(monthly_series) < 3:
        return "INSUFFICIENT_HISTORY"
    recent = monthly_series[-2:]
    prior = monthly_series[:-2]
    prior_avg = sum(int(m["mentions"]) + int(m["launches"]) for m in prior) / len(prior)
    recent_avg = sum(int(m["mentions"]) + int(m["launches"]) for m in recent) / len(recent)
    total_launches = sum(int(m["launches"]) for m in monthly_series)
    total_mentions = sum(int(m["mentions"]) for m in monthly_series)

    if total_launches >= max(4, total_mentions * 2) and recent_avg <= prior_avg * 1.1:
        return "SATURATED"
    if prior_avg == 0 and recent_avg > 0:
        return "RISING"
    if recent_avg >= prior_avg * 1.25:
        return "RISING"
    return "FLAT"


def compute_niche_stats(cards: list[IdeaCard]) -> dict[str, dict[str, Any]]:
    """Group cards by primary niche tag and compute monthly launches vs mentions."""
    grouped: dict[str, list[IdeaCard]] = defaultdict(list)
    for card in cards:
        niche = card.niche_tags[0].lower() if card.niche_tags else "general"
        grouped[niche].append(card)

    results: dict[str, dict[str, Any]] = {}
    for niche, items in sorted(grouped.items()):
        by_month: dict[str, dict[str, int]] = {}
        unknown_date_count = 0
        for card in items:
            if card.published_at is None:
                unknown_date_count += 1
                continue
            month = card.published_at.strftime("%Y-%m")
            bucket = by_month.setdefault(month, {"launches": 0, "mentions": 0})
            if card.record_type in {"product", "repository"}:
                bucket["launches"] += 1
            else:
                bucket["mentions"] += 1

        series = [
            {"month": month, "launches": vals["launches"], "mentions": vals["mentions"]}
            for month, vals in sorted(by_month.items())
        ]
        results[niche] = {
            "niche_id": niche,
            "card_count": len(items),
            "unknown_date_count": unknown_date_count,
            "monthly_series": series,
            "label": classify_trend(series),
        }
    return results


def extract_gaps(index: HybridIndex, query: str, *, top_k: int = 5) -> list[Gap]:
    """Identify evidence-backed problem gaps citing real chunk evidence IDs."""
    evidence_list = index.search(query, top_k=top_k * 2, mode="hybrid")
    by_card: dict[str, list[str]] = defaultdict(list)
    for ev in evidence_list:
        by_card[ev.card_id].append(ev.evidence_id)

    gaps: list[Gap] = []
    for card_id, ev_ids in list(by_card.items())[:top_k]:
        card = index.cards.get(card_id)
        if card is None:
            continue
        gaps.append(
            Gap(
                id=f"gap_{card_id}",
                problem=card.problem[:1900],
                evidence_ids=ev_ids[:5],
            )
        )
    return gaps
