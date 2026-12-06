from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from jobs.finetune.train import load_yaml_config


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def export_gguf(config_path: Path, *, convert_script: str = "convert_hf_to_gguf.py") -> dict[str, str]:
    cfg = load_yaml_config(config_path)
    merged_dir = Path(cfg["merged_dir"])
    gguf_path = Path(cfg["gguf_path"])
    gguf_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [sys.executable, convert_script, str(merged_dir), "--outfile", str(gguf_path), "--outtype", "q8_0"],
        check=True,
    )
    digest = sha256_file(gguf_path)
    manifest = {
        "base_model": cfg["base_model"],
        "base_revision": cfg["base_revision"],
        "gguf_path": str(gguf_path),
        "gguf_sha256": digest,
        "license": "Apache-2.0",
        "exported_at": datetime.now(tz=UTC).isoformat(),
    }
    manifest_path = Path(cfg["manifest_path"])
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {"status": "EXPORTED", "gguf_sha256": digest, "manifest_path": str(manifest_path)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export merged model to CPU GGUF + manifest")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--convert-script", default="convert_hf_to_gguf.py")
    args = parser.parse_args(argv)
    print(json.dumps(export_gguf(args.config, convert_script=args.convert_script)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
