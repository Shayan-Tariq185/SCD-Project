from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from services.kb.src.retrieval import HybridIndex, RetrievalMode


@dataclass(frozen=True)
class RetrievalQueryCase:
    query: str
    relevant_card_ids: list[str]


def recall_at_k(retrieved_card_ids: list[str], relevant: set[str], k: int = 5) -> float:
    if not relevant:
        return 0.0
    hits = len(set(retrieved_card_ids[:k]) & relevant)
    return hits / len(relevant)


def ndcg_at_k(retrieved_card_ids: list[str], relevant: set[str], k: int = 5) -> float:
    if not relevant:
        return 0.0
    dcg = 0.0
    seen: set[str] = set()
    for rank, cid in enumerate(retrieved_card_ids[:k], start=1):
        if cid in relevant and cid not in seen:
            seen.add(cid)
            dcg += 1.0 / math.log2(rank + 1)
    ideal_hits = min(len(relevant), k)
    idcg = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_hits + 1))
    return dcg / idcg if idcg > 0 else 0.0


def evaluate_retrieval(
    index: HybridIndex,
    cases: list[RetrievalQueryCase],
    *,
    mode: RetrievalMode = "hybrid",
    k: int = 5,
) -> dict[str, Any]:
    if not cases:
        return {"mode": mode, "k": k, "query_count": 0, "recall_at_k": 0.0, "ndcg_at_k": 0.0}
    recalls: list[float] = []
    ndcgs: list[float] = []
    for case in cases:
        ev_list = index.search(case.query, top_k=k * 2, mode=mode)
        # Deduplicate to card_id order for card-level relevance evaluation.
        card_order: list[str] = []
        for ev in ev_list:
            if ev.card_id not in card_order:
                card_order.append(ev.card_id)
        rel = set(case.relevant_card_ids)
        recalls.append(recall_at_k(card_order, rel, k=k))
        ndcgs.append(ndcg_at_k(card_order, rel, k=k))
    return {
        "mode": mode,
        "k": k,
        "query_count": len(cases),
        "recall_at_k": round(sum(recalls) / len(recalls), 4),
        "ndcg_at_k": round(sum(ndcgs) / len(ndcgs), 4),
    }


def check_regression_gate(
    current: dict[str, Any],
    baseline: dict[str, Any],
    *,
    max_drop: float = 0.05,
) -> tuple[bool, str]:
    cur_r = float(current["recall_at_k"])
    base_r = float(baseline["recall_at_k"])
    cur_n = float(current["ndcg_at_k"])
    base_n = float(baseline["ndcg_at_k"])
    if cur_r + max_drop < base_r:
        return False, f"Recall@5 dropped from {base_r} to {cur_r} (max_drop={max_drop})"
    if cur_n + max_drop < base_n:
        return False, f"nDCG@5 dropped from {base_n} to {cur_n} (max_drop={max_drop})"
    return True, "PASS"
