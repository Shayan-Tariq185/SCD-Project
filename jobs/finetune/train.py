from __future__ import annotations

import argparse
import inspect
import json
import sys
from pathlib import Path
from typing import Any


def load_yaml_config(path: Path) -> dict[str, Any]:
    import yaml  # type: ignore[import-untyped]

    return dict(yaml.safe_load(path.read_text(encoding="utf-8")))


def run_training(config_path: Path, *, smoke: bool = False) -> dict[str, Any]:
    """Run QLoRA fine-tuning on GPU (Colab); requires torch/transformers/peft/trl."""
    cfg = load_yaml_config(config_path)
    import torch  # type: ignore[import-not-found]
    from datasets import load_dataset  # type: ignore[import-not-found]
    from peft import LoraConfig, prepare_model_for_kbit_training  # type: ignore[import-not-found]
    from transformers import (  # type: ignore[import-not-found]
        AutoModelForCausalLM,
        AutoTokenizer,
        BitsAndBytesConfig,
    )
    from trl import SFTConfig, SFTTrainer  # type: ignore[import-not-found]

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is required for QLoRA training (use Colab T4)")

    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.float16)
    tokenizer = AutoTokenizer.from_pretrained(cfg["base_model"], revision=cfg["base_revision"])
    model = AutoModelForCausalLM.from_pretrained(
        cfg["base_model"],
        revision=cfg["base_revision"],
        quantization_config=bnb,
        torch_dtype=torch.float16,
        device_map="auto",
    )
    model = prepare_model_for_kbit_training(model)
    lora = LoraConfig(
        r=int(cfg["lora_r"]),
        lora_alpha=int(cfg["lora_alpha"]),
        lora_dropout=float(cfg["lora_dropout"]),
        target_modules=list(cfg["target_modules"]),
        task_type="CAUSAL_LM",
    )
    dataset = load_dataset("json", data_files={"train": cfg["train_jsonl"]})["train"]
    if smoke:
        dataset = dataset.select(range(min(8, len(dataset))))

    out_dir = Path(cfg["output_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    sft_kwargs: dict[str, Any] = {
        "output_dir": str(out_dir),
        "per_device_train_batch_size": int(cfg["micro_batch_size"]),
        "gradient_accumulation_steps": int(cfg["gradient_accumulation_steps"]),
        "num_train_epochs": 1 if smoke else int(cfg["epochs"]),
        "max_steps": 2 if smoke else -1,
        "learning_rate": float(cfg["learning_rate"]),
        "seed": int(cfg["seed"]),
        "logging_steps": 1 if smoke else 10,
        "save_strategy": "epoch",
        "fp16": False,
        "bf16": False,
    }
    sft_params = inspect.signature(SFTConfig.__init__).parameters
    if "max_length" in sft_params:
        sft_kwargs["max_length"] = int(cfg["seq_len"])
    elif "max_seq_length" in sft_params:
        sft_kwargs["max_seq_length"] = int(cfg["seq_len"])

    trainer = SFTTrainer(
        model=model,
        processing_class=tokenizer,
        train_dataset=dataset,
        peft_config=lora,
        args=SFTConfig(**sft_kwargs),
    )
    result = trainer.train()
    trainer.save_model(str(out_dir))
    return {"status": "TRAINED", "smoke": smoke, "train_loss": result.training_loss, "output_dir": str(out_dir)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="M10t QLoRA trainer")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args(argv)
    summary = run_training(args.config, smoke=args.smoke)
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
