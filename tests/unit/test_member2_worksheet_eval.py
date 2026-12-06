from __future__ import annotations

from pathlib import Path

from eval.retrieval.evaluate_worksheet import evaluate_sample_worksheet


def test_20_query_worksheet_evaluates_on_sample_cards(tmp_path: Path) -> None:
    cards = Path("docs/evidence/phase-00-samples/cards.json")
    worksheet = Path("docs/handoffs/retrieval-query-worksheet.csv")
    if not cards.is_file() or not worksheet.is_file():
        return
    report = evaluate_sample_worksheet(
        cards_path=cards,
        worksheet_path=worksheet,
        snapshot_out=tmp_path / "sample-snap.json",
    )
    assert report["query_count"] == 20
    assert report["hybrid"]["recall_at_k"] >= 0.85
    assert report["hybrid"]["ndcg_at_k"] >= 0.70
