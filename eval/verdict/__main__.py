"""Human-run CLI. All inputs local; no network, database or model calls."""

import argparse
import json
from pathlib import Path

from contracts.verdict import VerdictSettings
from services.verdict.src.configuration import load_settings

from .calibration import evaluate_cases, holdout, propose, tune
from .dataset import load_cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["propose", "validate", "evaluate", "tune", "holdout"])
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--split", choices=["tuning", "holdout"], default="tuning")
    parser.add_argument("--settings", type=Path)
    parser.add_argument("--grid", type=Path)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--fixture-only", action="store_true")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output exists; use a new run filename to preserve evidence")
    try:
        settings = (
            VerdictSettings.model_validate_json(args.settings.read_text())
            if args.settings
            else load_settings()
        )
        result: dict[str, object]
        if args.command == "propose":
            result = {
                "notice": "PROPOSED GRID ONLY; not tuned settings",
                "candidates": propose(settings),
            }
        else:
            if args.cases is None:
                raise ValueError("--cases is required")
            split = (
                "holdout"
                if args.command == "holdout"
                else ("tuning" if args.command == "tune" else args.split)
            )
            cases, digest = load_cases(args.cases, split, fixture_only=args.fixture_only)
            if args.command == "validate":
                result = {
                    "status": "VALIDATED_DECLARATIONS_ONLY",
                    "sample_size": len(cases),
                    "sha256": digest,
                }
            elif args.command == "evaluate":
                if split == "holdout":
                    raise ValueError(
                        "Use holdout command with frozen --selection for held-out evaluation"
                    )
                result = {
                    "result_kind": "SYNTHETIC_TOOLING_TEST"
                    if args.fixture_only
                    else "HUMAN_LABELLED_ENGINE_BASELINE",
                    "dataset_sha256": digest,
                    "metrics": evaluate_cases(cases, settings),
                }
            elif args.command == "tune":
                grid = (
                    json.loads(args.grid.read_text())["candidates"]
                    if args.grid
                    else propose(settings)
                )
                result = tune(cases, grid, digest, fixture_only=args.fixture_only)
            else:
                if not args.selection:
                    raise ValueError("holdout requires frozen --selection")
                selection = json.loads(args.selection.read_text())
                result = holdout(cases, selection, fixture_only=args.fixture_only)
                result["holdout_dataset_sha256"] = digest
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8", newline="\n") as output:
            output.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
        print(
            json.dumps({"status": "WRITTEN", "output": str(args.output), "command": args.command})
        )
    except (ValueError, KeyError, OSError) as failure:
        parser.error(str(failure))


if __name__ == "__main__":
    main()
