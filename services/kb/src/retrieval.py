from __future__ import annotations

import json
import math
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

from contracts.models import Evidence, IdeaCard
from jobs.ingestion.pipeline import embed_text, tokenize

RetrievalMode = Literal["keyword", "dense", "hybrid"]


def keyword_score(query_tokens: list[str], doc_tokens: list[str]) -> float:
    if not query_tokens or not doc_tokens:
        return 0.0
    doc_freq: dict[str, int] = {}
    for tok in doc_tokens:
        doc_freq[tok] = doc_freq.get(tok, 0) + 1
    doc_len = len(doc_tokens)
    score = 0.0
    k1 = 1.5
    for q in set(query_tokens):
        tf = doc_freq.get(q, 0)
        if tf > 0:
            score += (tf * (k1 + 1.0)) / (tf + k1 * (0.5 + 0.5 * (doc_len / 50.0)))
    return score


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if len(a) != len(b) or not a:
        return 0.0
    return sum(x * y for x, y in zip(a, b, strict=True))


def rrf_fuse(
    keyword_order: list[str],
    dense_order: list[str],
    *,
    k: int = 60,
) -> dict[str, float]:
    scores: dict[str, float] = {}
    for rank, ev_id in enumerate(keyword_order, start=1):
        scores[ev_id] = scores.get(ev_id, 0.0) + 1.0 / (k + rank)
    for rank, ev_id in enumerate(dense_order, start=1):
        scores[ev_id] = scores.get(ev_id, 0.0) + 1.0 / (k + rank)
    return scores


def rerank_score(
    query: str,
    query_tokens: list[str],
    *,
    quote: str,
    card_name: str,
    base_rrf: float,
) -> float:
    """Second-stage deterministic reranker combining RRF, coverage, title match, and exact phrase."""
    q_lower = query.strip().lower()
    quote_lower = quote.lower()
    name_lower = card_name.lower()
    quote_tokens = set(tokenize(quote))
    name_tokens = set(tokenize(card_name))
    q_set = set(query_tokens)

    coverage = len(q_set & quote_tokens) / max(len(q_set), 1)
    title_overlap = len(q_set & name_tokens) / max(len(q_set), 1)
    exact_phrase = 1.0 if (len(q_lower) >= 4 and (q_lower in quote_lower or q_lower in name_lower)) else 0.0
    return base_rrf * 10.0 + 0.55 * coverage + 0.30 * title_overlap + 0.35 * exact_phrase


class HybridIndex:
    """In-memory hybrid index backed by a versioned JSON snapshot (and Postgres in runtime)."""

    def __init__(self, snapshot_data: dict[str, Any]) -> None:
        self.snapshot_version: str = str(snapshot_data.get("snapshot_version") or "empty-v0")
        self.cards: dict[str, IdeaCard] = {
            c["id"]: IdeaCard.model_validate(c) for c in snapshot_data.get("cards", [])
        }
        self.chunks: list[dict[str, Any]] = list(snapshot_data.get("chunks", []))

    @classmethod
    def from_file(cls, path: Path) -> HybridIndex:
        return cls(json.loads(path.read_text(encoding="utf-8")))

    def search(
        self,
        query: str,
        *,
        top_k: int = 5,
        mode: RetrievalMode = "hybrid",
        sources: list[str] | None = None,
        niche: str | None = None,
        date_from: datetime | None = None,
    ) -> list[Evidence]:
        q_tokens = tokenize(query)
        if not q_tokens:
            return []
        q_vec = embed_text(query)

        filtered: list[dict[str, Any]] = []
        allowed_sources = set(sources) if sources else None
        for chunk in self.chunks:
            ev_raw = chunk["evidence"]
            card = self.cards.get(ev_raw["card_id"])
            if card is None:
                continue
            if allowed_sources and card.source not in allowed_sources:
                continue
            if niche and niche.lower() not in [t.lower() for t in card.niche_tags]:
                continue
            if date_from and card.published_at and card.published_at < date_from:
                continue
            filtered.append(chunk)

        if not filtered:
            return []

        kw_scored: list[tuple[str, float]] = []
        dense_scored: list[tuple[str, float]] = []
        by_id: dict[str, dict[str, Any]] = {}

        for chunk in filtered:
            ev_raw = chunk["evidence"]
            ev_id = str(ev_raw["evidence_id"])
            by_id[ev_id] = chunk
            card = self.cards[ev_raw["card_id"]]
            full_text = f"{card.name} {ev_raw['quote']}"
            kw = keyword_score(q_tokens, tokenize(full_text))
            den = cosine_similarity(q_vec, chunk.get("embedding", []))
            kw_scored.append((ev_id, kw))
            dense_scored.append((ev_id, den))

        kw_scored.sort(key=lambda item: (-item[1], item[0]))
        dense_scored.sort(key=lambda item: (-item[1], item[0]))

        if mode == "keyword":
            ranked_ids = [ev_id for ev_id, score in kw_scored if score > 0][:top_k]
        elif mode == "dense":
            ranked_ids = [ev_id for ev_id, score in dense_scored if score > 0][:top_k]
        else:
            fused = rrf_fuse([x[0] for x in kw_scored[:20]], [x[0] for x in dense_scored[:20]])
            reranked: list[tuple[str, float]] = []
            for ev_id, base_rrf in fused.items():
                chunk = by_id[ev_id]
                ev_raw = chunk["evidence"]
                card = self.cards[ev_raw["card_id"]]
                score = rerank_score(
                    query,
                    q_tokens,
                    quote=ev_raw["quote"],
                    card_name=card.name,
                    base_rrf=base_rrf,
                )
                # Require at least minimal lexical or semantic signal.
                if math.isfinite(score) and score > 0.05:
                    reranked.append((ev_id, score))
            reranked.sort(key=lambda item: (-item[1], item[0]))
            ranked_ids = [ev_id for ev_id, _ in reranked[:top_k]]

        return [Evidence.model_validate(by_id[ev_id]["evidence"]) for ev_id in ranked_ids]
