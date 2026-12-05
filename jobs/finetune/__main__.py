from __future__ import annotations

import argparse
import json
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="M10t fine-tuning CLI scaffold")
    parser.add_argument(
        "command",
        nargs="?",
        default="status",
        choices=["status", "validate_data", "train", "merge", "export"],
    )
    args = parser.parse_args(argv)
    print(
        json.dumps(
            {
                "job": "finetune",
                "command": args.command,
                "status": "PHASE1_SCAFFOLD_TRAINING_IN_PHASE4",
            }
        )
    )
    return 0 if args.command == "status" else 2


if __name__ == "__main__":
    sys.exit(main())
