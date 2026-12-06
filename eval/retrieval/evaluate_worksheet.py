from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from contracts.models import IdeaCard
from eval.retrieval.evaluate import RetrievalQueryCase, evaluate_retrieval
from jobs.ingestion.pipeline import run_ingestion_snapshot
from services.kb.src.retrieval import HybridIndex


def load_sample_cards(cards_path: Path) -> list[IdeaCard]:
    raw = json.loads(cards_path.read_text(encoding="utf-8"))
    now = datetime(2026, 12, 6, tzinfo=UTC)
    cards: list[IdeaCard] = []
    for item in raw.get("cards", []):
        platform = str(item["platform"])
        title = str(item["title"])
        body = str(item.get("text") or "").strip()
        combined = f"{title}. {body}".strip(". ")
        rtype = (
            "repository"
            if platform == "github"
            else ("question" if platform == "stackexchange" else "product")
        )
        cards.append(
            IdeaCard(
                id=str(item["card_id"]),
                name=title[:200],
                summary=title[:500],
                problem=combined[:2000],
                customer=f"{platform} users",
                niche_tags=[platform],
                stage=None,
                funding_usd=None,
                source=platform,
                url=item["url"],
                published_at=datetime.fromisoformat(str(item["published_at"]).replace("Z", "+00:00"))
                if item.get("published_at")
                else None,
                fetched_at=now,
                text=combined[:8000],
                record_type=rtype,
                source_identity=str(item["url"]),
                license=item.get("license"),
                attribution=item.get("attribution"),
                provenance_group=str(item["card_id"]),
            )
        )
    return cards


def load_worksheet_cases(csv_path: Path) -> list[RetrievalQueryCase]:
    cases: list[RetrievalQueryCase] = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            q = (row.get("query_human_written") or "").strip()
            cids = [c.strip() for c in (row.get("relevant_card_ids") or "").split(",") if c.strip()]
            if q and cids:
                cases.append(RetrievalQueryCase(query=q, relevant_card_ids=cids))
    return cases


def evaluate_sample_worksheet(
    *,
    cards_path: Path,
    worksheet_path: Path,
    snapshot_out: Path,
) -> dict[str, Any]:
    cards = load_sample_cards(cards_path)
    snap_info = run_ingestion_snapshot(cards, output_path=snapshot_out)
    index = HybridIndex.from_file(snapshot_out)
    cases = load_worksheet_cases(worksheet_path)
    return {
        "scope": "sample_15_card_worksheet_eval",
        "snapshot": snap_info,
        "query_count": len(cases),
        "keyword": evaluate_retrieval(index, cases, mode="keyword", k=5),
        "dense": evaluate_retrieval(index, cases, mode="dense", k=5),
        "hybrid": evaluate_retrieval(index, cases, mode="hybrid", k=5),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate 20-query worksheet against sample cards")
    parser.add_argument(
        "--cards", type=Path, default=Path("docs/evidence/phase-00-samples/cards.json")
    )
    parser.add_argument(
        "--worksheet", type=Path, default=Path("docs/handoffs/retrieval-query-worksheet.csv")
    )
    parser.add_argument(
        "--snapshot-out", type=Path, default=Path("artifacts/kb-snapshot-sample.json")
    )
    parser.add_argument(
        "--output", type=Path, default=Path("docs/evidence/phase-02-retrieval-sample.json")
    )
    args = parser.parse_args(argv)
    report = evaluate_sample_worksheet(
        cards_path=args.cards,
        worksheet_path=args.worksheet,
        snapshot_out=args.snapshot_out,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
