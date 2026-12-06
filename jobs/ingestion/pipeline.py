from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from contracts.models import Evidence, IdeaCard
from services.scouts.src.normalizer import canonicalize_url

EMBED_DIM = 64
TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def embed_text(text: str, dim: int = EMBED_DIM) -> list[float]:
    """Deterministic hashed unigram+bigram embedding (offline, zero external calls)."""
    vec = [0.0] * dim
    tokens = tokenize(text)
    if not tokens:
        return vec
    features = tokens + [f"{tokens[i]}_{tokens[i + 1]}" for i in range(len(tokens) - 1)]
    for feat in features:
        digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
        idx = int.from_bytes(digest[:4], "little") % dim
        sign = 1.0 if (digest[4] & 1) == 0 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec))
    if norm > 0:
        vec = [round(v / norm, 6) for v in vec]
    return vec


def chunk_card(
    card: IdeaCard, *, snapshot_version: str, chunk_size: int = 400, overlap: int = 50
) -> list[dict[str, Any]]:
    """Split card text into stable Evidence chunks with character offsets."""
    text = card.text.strip()
    if not text:
        return []
    chunks: list[dict[str, Any]] = []
    start = 0
    idx = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        quote = text[start:end].strip()
        if quote:
            chunk_id = f"c{idx}"
            ev = Evidence(
                evidence_id=f"{card.id}#{chunk_id}",
                card_id=card.id,
                chunk_id=chunk_id,
                quote=quote,
                source=card.source,
                url=card.url,
                retrieved_at=card.fetched_at,
                provenance_group=card.provenance_group,
                snapshot_version=snapshot_version,
            )
            chunks.append(
                {
                    "evidence": ev.model_dump(mode="json"),
                    "offset_start": start,
                    "offset_end": end,
                    "embedding": embed_text(quote),
                }
            )
            idx += 1
        if end >= len(text):
            break
        start = max(start + 1, end - overlap)
    return chunks


def deduplicate_cards(cards: list[IdeaCard]) -> tuple[list[IdeaCard], int]:
    """Deduplicate by canonical URL and source_identity without collapsing distinct sources."""
    seen_urls: set[str] = set()
    seen_identities: set[str] = set()
    unique: list[IdeaCard] = []
    dropped = 0
    for card in cards:
        canon_url = canonicalize_url(str(card.url))
        ident = f"{card.source}:{card.source_identity}"
        if canon_url in seen_urls or ident in seen_identities:
            dropped += 1
            continue
        seen_urls.add(canon_url)
        seen_identities.add(ident)
        unique.append(card)
    return unique, dropped


def run_ingestion_snapshot(
    cards: list[IdeaCard],
    *,
    output_path: Path,
    existing_snapshot_path: Path | None = None,
) -> dict[str, Any]:
    """Idempotently ingest cards into a versioned JSON snapshot with SHA-256 manifest."""
    existing_by_id: dict[str, dict[str, Any]] = {}
    if existing_snapshot_path and existing_snapshot_path.is_file():
        prev = json.loads(existing_snapshot_path.read_text(encoding="utf-8"))
        for item in prev.get("cards", []):
            existing_by_id[item["id"]] = item

    unique_cards, dropped = deduplicate_cards(cards)
    added = 0
    updated = 0
    for card in unique_cards:
        dumped = card.model_dump(mode="json")
        if card.id not in existing_by_id:
            added += 1
        elif existing_by_id[card.id].get("text") != dumped["text"]:
            updated += 1
        existing_by_id[card.id] = dumped

    ordered_cards = [existing_by_id[k] for k in sorted(existing_by_id)]
    canonical_bytes = json.dumps(ordered_cards, sort_keys=True).encode("utf-8")
    snapshot_version = hashlib.sha256(canonical_bytes).hexdigest()

    all_chunks: list[dict[str, Any]] = []
    for raw_card in ordered_cards:
        parsed_card = IdeaCard.model_validate(raw_card)
        all_chunks.extend(chunk_card(parsed_card, snapshot_version=snapshot_version))

    by_source: dict[str, int] = {}
    for raw_card in ordered_cards:
        src = str(raw_card["source"])
        by_source[src] = by_source.get(src, 0) + 1

    counts: dict[str, Any] = {
        "total_cards": len(ordered_cards),
        "total_chunks": len(all_chunks),
        "added": added,
        "updated": updated,
        "dropped_duplicates": dropped,
        "by_source": by_source,
    }
    snapshot_payload = {
        "snapshot_version": snapshot_version,
        "generated_at": datetime.now(tz=UTC).isoformat(),
        "counts": counts,
        "cards": ordered_cards,
        "chunks": all_chunks,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(snapshot_payload, indent=2), encoding="utf-8")
    return {**counts, "snapshot_version": snapshot_version}
