from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from jobs.finetune.train import load_yaml_config


def merge_adapter(config_path: Path) -> dict[str, str]:
    cfg = load_yaml_config(config_path)
    from peft import PeftModel  # type: ignore[import-not-found]
    from transformers import AutoModelForCausalLM, AutoTokenizer  # type: ignore[import-not-found]

    base = AutoModelForCausalLM.from_pretrained(cfg["base_model"], revision=cfg["base_revision"])
    tokenizer = AutoTokenizer.from_pretrained(cfg["base_model"], revision=cfg["base_revision"])
    merged = PeftModel.from_pretrained(base, cfg["output_dir"]).merge_and_unload()
    merged_dir = Path(cfg["merged_dir"])
    merged_dir.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(merged_dir))
    tokenizer.save_pretrained(str(merged_dir))
    return {"status": "MERGED", "merged_dir": str(merged_dir)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Merge LoRA adapter into base model")
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args(argv)
    print(json.dumps(merge_adapter(args.config)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
