from __future__ import annotations

import json
from pathlib import Path

from scd_shared.netcheck import check_url


def test_netcheck_handles_unreachable_url_cleanly() -> None:
    res = check_url("https://127.0.0.1:1", timeout=0.2)
    assert res["ok"] is False
    assert "error" in res


def test_retrieval_baseline_json_valid() -> None:
    baseline = Path("eval/retrieval/baseline.json")
    data = json.loads(baseline.read_text(encoding="utf-8"))
    assert 0.0 <= float(data["recall_at_k"]) <= 1.0
    assert 0.0 <= float(data["ndcg_at_k"]) <= 1.0
