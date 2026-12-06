from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def validate_manifest(
    manifest_path: Path,
    *,
    enforce_minimums: bool = True,
    allow_pending_checks: bool = False,
) -> dict[str, object]:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    train_rows = int(data.get("train_rows", 0))
    held_out = int(data.get("held_out_human_checked", 0))
    held_out_total = int(data.get("held_out_total_rows", data.get("validation_rows", 0) + data.get("test_rows", 0)))
    if enforce_minimums:
        if train_rows < 300:
            raise ValueError(f"Expected >= 300 train rows, got {train_rows}")
        if allow_pending_checks:
            if held_out_total < 60:
                raise ValueError(f"Expected >= 60 held-out rows, got {held_out_total}")
        elif held_out < 60:
            raise ValueError(f"Expected >= 60 human-checked held-out rows, got {held_out}")
    return {
        "status": "VALID",
        "train_rows": train_rows,
        "held_out_human_checked": held_out,
        "held_out_total_rows": held_out_total,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate fine-tuning dataset manifest")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--allow-small", action="store_true")
    parser.add_argument("--allow-pending-checks", action="store_true")
    args = parser.parse_args(argv)
    try:
        res = validate_manifest(
            args.manifest,
            enforce_minimums=not args.allow_small,
            allow_pending_checks=args.allow_pending_checks,
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "INVALID", "error": str(exc)}))
        return 2
    print(json.dumps(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
