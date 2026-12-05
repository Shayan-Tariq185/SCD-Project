from __future__ import annotations

import argparse
import json
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="M6i KB ingestion job")
    parser.add_argument("--target", type=int, default=1500)
    parser.add_argument(
        "--sources",
        nargs="+",
        default=["hackernews", "github", "stackexchange"],
        choices=["hackernews", "github", "stackexchange"],
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    print(
        json.dumps(
            {
                "job": "ingestion",
                "status": "SYNTHETIC_FIXTURE" if args.dry_run else "NOT_IMPLEMENTED_PHASE1",
                "target": args.target,
                "sources": args.sources,
            }
        )
    )
    return 0 if args.dry_run else 2


if __name__ == "__main__":
    sys.exit(main())
