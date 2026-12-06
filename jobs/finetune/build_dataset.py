from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from contracts.models import DIMENSIONS, Dimension
from jobs.finetune.dataset import DatasetRow, export_chat_jsonl, grouped_split
from rubrics import load_rubric


def build_candidate_rows(*, target_ideas: int = 80) -> list[DatasetRow]:
    """Build 480 (80 ideas x 6 dimensions) rubric-grounded candidate rows for dataset splitting."""
    cards_path = Path("docs/evidence/phase-00-samples/cards.json")
    raw_cards = json.loads(cards_path.read_text(encoding="utf-8")).get("cards", [])
    rubrics = {d: load_rubric(d, "v1") for d in DIMENSIONS}
    typed_dims: tuple[Dimension, ...] = (
        "demand_pain",
        "competition",
        "differentiation",
        "feasibility",
        "risk",
        "learning",
    )

    rows: list[DatasetRow] = []
    for idea_idx in range(target_ideas):
        card = raw_cards[idea_idx % len(raw_cards)]
        idea_id = f"cand_idea_{idea_idx:03d}"
        card_id = str(card["card_id"])
        card_title = str(card["title"])
        card_text = str(card.get("text") or card_title)[:280]
        for dim_idx, dim in enumerate(typed_dims):
            score = (idea_idx + dim_idx) % 6
            ex = rubrics[dim]["examples"][score]
            rows.append(
                DatasetRow(
                    row_id=f"{idea_id}_{dim}",
                    idea_id=idea_id,
                    dimension=dim,
                    score=score,
                    idea_text=f"{ex['idea']} (context #{idea_idx}: {card_title})",
                    evidence_ids=[f"{card_id}#c0"],
                    evidence_quotes=[card_text],
                    reason=f"{ex['rationale']} ({ex['evidence_summary']})",
                    rubric_version="v1",
                    draft_source="rubric_seeded_draft",
                    checked_by=None,
                    correction_note=None,
                )
            )
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build grouped fine-tuning dataset under data/finetune/")
    parser.add_argument("--out-dir", type=Path, default=Path("data/finetune"))
    parser.add_argument("--target-ideas", type=int, default=80)
    args = parser.parse_args(argv)

    rows = build_candidate_rows(target_ideas=args.target_ideas)
    split_res = grouped_split(rows, forbidden_idea_ids=set(), seed=42)
    splits = split_res["splits"]
    manifest = split_res["manifest"]
    manifest["human_review_status"] = "PENDING_HUMAN_CHECKS_30_EACH"
    manifest["held_out_total_rows"] = manifest["validation_rows"] + manifest["test_rows"]

    args.out_dir.mkdir(parents=True, exist_ok=True)
    export_chat_jsonl(splits["train"], args.out_dir / "train.jsonl")
    export_chat_jsonl(splits["validation"], args.out_dir / "validation.jsonl")
    export_chat_jsonl(splits["test"], args.out_dir / "test.jsonl")
    (args.out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
