from __future__ import annotations

import argparse
import json
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluation and model-import job")
    parser.add_argument(
        "--suite",
        default="retrieval",
        choices=["retrieval", "behavior", "verdict", "model-import"],
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    print(
        json.dumps(
            {
                "job": "evaluation",
                "suite": args.suite,
                "status": "SYNTHETIC_FIXTURE" if args.dry_run else "NOT_IMPLEMENTED_PHASE1",
            }
        )
    )
    return 0 if args.dry_run else 2


if __name__ == "__main__":
    sys.exit(main())
