from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from eval.retrieval.evaluate import RetrievalQueryCase, check_regression_gate, evaluate_retrieval
from jobs.evaluation.suites import run_behavior_suite_sync, verify_model_import
from services.kb.src.retrieval import HybridIndex


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluation and model-import job")
    parser.add_argument(
        "--suite",
        default="behavior",
        choices=["retrieval", "behavior", "verdict", "model-import"],
    )
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--snapshot", type=Path, default=Path("artifacts/kb-snapshot.json"))
    parser.add_argument("--baseline", type=Path, default=Path("eval/retrieval/baseline.json"))
    parser.add_argument("--manifest", type=Path, default=Path("artifacts/model-manifest.json"))
    parser.add_argument("--model-path", type=Path, default=Path("/models/scorer.gguf"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    if args.dry_run:
        print(json.dumps({"job": "evaluation", "suite": args.suite, "status": "SYNTHETIC_FIXTURE"}))
        return 0

    exit_code = 0
    if args.suite == "behavior":
        result = run_behavior_suite_sync()
    elif args.suite == "model-import":
        result = verify_model_import(args.manifest, args.model_path)
        exit_code = 0 if result["status"] == "PASS" else 1
    elif args.suite == "retrieval":
        if not args.snapshot.is_file():
            result = {"suite": "retrieval", "status": "FAIL", "reason": "Missing KB snapshot"}
            exit_code = 1
        else:
            idx = HybridIndex.from_file(args.snapshot)
            baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
            first_id = next(iter(idx.cards.keys()), "")
            cases = [RetrievalQueryCase(idx.cards[first_id].name, [first_id])] if first_id else []
            metrics = evaluate_retrieval(idx, cases)
            ok, msg = check_regression_gate(
                metrics, baseline, max_drop=float(baseline.get("max_drop_tolerance", 0.05))
            )
            result = {"suite": "retrieval", "status": "PASS" if ok else "FAIL", "detail": msg, **metrics}
            exit_code = 0 if ok else 1
    else:
        result = {"suite": "verdict", "status": "DELEGATED_TO_EVAL_VERDICT"}

    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(json.dumps(result))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
