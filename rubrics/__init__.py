from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from contracts.models import DIMENSIONS

RUBRICS_DIR = Path(__file__).resolve().parent


def load_rubric(dimension: str, version: str = "v1") -> dict[str, Any]:
    if dimension not in DIMENSIONS:
        raise ValueError(f"Unknown dimension: {dimension}")
    path = RUBRICS_DIR / version / f"{dimension}.json"
    return dict(json.loads(path.read_text(encoding="utf-8")))


def load_all_rubrics(version: str = "v1") -> dict[str, dict[str, Any]]:
    return {dim: load_rubric(dim, version=version) for dim in DIMENSIONS}
