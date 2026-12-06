import os
from pathlib import Path

from contracts.verdict import VerdictSettings


def load_settings() -> VerdictSettings:
    path = Path(
        os.getenv("VERDICT_CONFIG_PATH", str(Path(__file__).parents[1] / "config/verdict.json"))
    )
    return VerdictSettings.model_validate_json(path.read_text(encoding="utf-8-sig"))
