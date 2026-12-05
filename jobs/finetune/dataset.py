from __future__ import annotations

import json
import random
from collections import defaultdict
from pathlib import Path
from typing import Any

from pydantic import Field

from contracts.models import DIMENSIONS, Dimension, Nonempty, WireModel
from rubrics import load_rubric


class DatasetRow(WireModel):
    row_id: Nonempty
    idea_id: Nonempty
    dimension: Dimension
    score: int = Field(ge=0, le=5, strict=True)
    idea_text: Nonempty
    evidence_ids: list[Nonempty] = Field(min_length=1)
    evidence_quotes: list[Nonempty] = Field(min_length=1)
    reason: Nonempty
    rubric_version: Nonempty = "v1"
    draft_source: Nonempty = "hosted_draft"
    checked_by: str | None = None
    correction_note: str | None = None


class LeakageError(ValueError):
    """Raised when verdict calibration ideas or near-duplicates leak into training."""


def _idea_cluster_key(row: DatasetRow) -> str:
    norm = " ".join(row.idea_text.lower().split())[:60]
    return f"{row.idea_id}:{norm}"


def grouped_split(
    rows: list[DatasetRow],
    *,
    forbidden_idea_ids: set[str] | None = None,
    seed: int = 42,
    train_ratio: float = 0.75,
    val_ratio: float = 0.125,
    enforce_minimums: bool = False,
) -> dict[str, Any]:
    """Group rows by idea_id, block calibration leakage, and split into train/val/test."""
    forbidden = forbidden_idea_ids or set()
    for row in rows:
        if row.idea_id in forbidden:
            raise LeakageError(f"Calibration/holdout idea '{row.idea_id}' leaked into scorer dataset")

    by_idea: dict[str, list[DatasetRow]] = defaultdict(list)
    seen_prefix_to_idea: dict[str, str] = {}
    for row in rows:
        prefix = " ".join(row.idea_text.lower().split())[:60]
        if prefix in seen_prefix_to_idea and seen_prefix_to_idea[prefix] != row.idea_id:
            # Merge near-duplicate idea texts into the same group so they never straddle splits.
            group_id = seen_prefix_to_idea[prefix]
        else:
            seen_prefix_to_idea[prefix] = row.idea_id
            group_id = row.idea_id
        by_idea[group_id].append(row)

    idea_ids = sorted(by_idea.keys())
    rng = random.Random(seed)
    rng.shuffle(idea_ids)

    n = len(idea_ids)
    n_train = max(1, int(n * train_ratio)) if n >= 3 else max(1, n - 1)
    n_val = max(1, int(n * val_ratio)) if n >= 3 else 0
    if n_train + n_val >= n and n >= 3:
        n_val = 1
        n_train = n - 2

    train_ids = set(idea_ids[:n_train])
    val_ids = set(idea_ids[n_train : n_train + n_val])
    test_ids = set(idea_ids[n_train + n_val :])

    splits: dict[str, list[DatasetRow]] = {"train": [], "validation": [], "test": []}
    for gid, group_rows in by_idea.items():
        if gid in train_ids:
            splits["train"].extend(group_rows)
        elif gid in val_ids:
            splits["validation"].extend(group_rows)
        else:
            splits["test"].extend(group_rows)

    held_out_checked = [
        r for r in (splits["validation"] + splits["test"]) if r.checked_by and r.checked_by.strip()
    ]

    if enforce_minimums:
        if len(splits["train"]) < 300:
            raise ValueError(f"Expected >= 300 train rows after split, got {len(splits['train'])}")
        if len(held_out_checked) < 60:
            raise ValueError(
                f"Expected >= 60 human-checked held-out rows, got {len(held_out_checked)}"
            )

    dim_counts = {d: sum(1 for r in rows if r.dimension == d) for d in DIMENSIONS}
    return {
        "splits": splits,
        "manifest": {
            "seed": seed,
            "total_rows": len(rows),
            "train_rows": len(splits["train"]),
            "validation_rows": len(splits["validation"]),
            "test_rows": len(splits["test"]),
            "held_out_human_checked": len(held_out_checked),
            "unique_ideas": len(by_idea),
            "dimension_counts": dim_counts,
        },
    }


def to_chat_message(row: DatasetRow) -> dict[str, Any]:
    rubric = load_rubric(row.dimension, row.rubric_version)
    system_msg = (
        f"You are an evidence-based evaluator for dimension '{row.dimension}' "
        f"(rubric {row.rubric_version}). Return JSON with score (0-5), confidence (0-1), "
        f"evidence_ids, and reason."
    )
    user_msg = json.dumps(
        {
            "dimension": row.dimension,
            "anchors": rubric["anchors"],
            "idea": row.idea_text,
            "evidence": [
                {"evidence_id": eid, "quote": q}
                for eid, q in zip(row.evidence_ids, row.evidence_quotes, strict=True)
            ],
        }
    )
    assistant_msg = json.dumps(
        {
            "dimension": row.dimension,
            "score": row.score,
            "confidence": 0.85,
            "evidence_ids": row.evidence_ids,
            "reason": row.reason,
        }
    )
    return {
        "messages": [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg},
            {"role": "assistant", "content": assistant_msg},
        ]
    }


def export_chat_jsonl(rows: list[DatasetRow], output_path: Path) -> int:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(to_chat_message(r)) for r in rows]
    output_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return len(lines)
