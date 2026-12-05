from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from contracts.models import IdeaCard
from jobs.ingestion.pipeline import run_ingestion_snapshot


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="M6i KB ingestion job")
    parser.add_argument("--target", type=int, default=1500)
    parser.add_argument(
        "--sources",
        nargs="+",
        default=["hackernews", "github", "stackexchange"],
        choices=["hackernews", "github", "stackexchange"],
    )
    parser.add_argument("--input-cards", type=Path, default=None)
    parser.add_argument("--output-snapshot", type=Path, default=Path("artifacts/kb-snapshot.json"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    if args.dry_run:
        print(
            json.dumps(
                {
                    "job": "ingestion",
                    "status": "SYNTHETIC_FIXTURE",
                    "target": args.target,
                    "sources": args.sources,
                }
            )
        )
        return 0

    if args.input_cards is None or not args.input_cards.is_file():
        print(
            json.dumps(
                {
                    "job": "ingestion",
                    "status": "MISSING_INPUT_CARDS",
                    "detail": "Pass --input-cards <path> or --dry-run",
                }
            )
        )
        return 2

    raw = json.loads(args.input_cards.read_text(encoding="utf-8"))
    items = raw.get("cards", raw) if isinstance(raw, dict) else raw
    cards = [IdeaCard.model_validate(item) for item in items]
    existing = args.output_snapshot if args.output_snapshot.is_file() else None
    summary = run_ingestion_snapshot(
        cards, output_path=args.output_snapshot, existing_snapshot_path=existing
    )
    print(json.dumps({"job": "ingestion", "status": "OK", **summary}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
