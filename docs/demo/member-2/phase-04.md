# Member 2 — Phase 4 Demo & Teaching Note

## 1. What this phase adds and why it was needed
Phase 4 implements the real QLoRA fine-tuning pipeline (`jobs/finetune/` + `train_colab.ipynb`), the M10 CPU scorer (`services/scorer/`) with serialized inference, one-retry JSON repair, M5 hosted fallback, and explicit abstention, plus the `eval/models/compare.py` harness for comparing `base`, `fine_tuned`, and `hosted` models on identical held-out rows.

## 2. Chronological walkthrough
1. **Training CLI & Notebook**: `validate_data.py` checks `>=300` train and `>=60` human-checked held-out rows; `train.py` runs 4-bit QLoRA (`Qwen/Qwen2.5-1.5B-Instruct`, `r=16`, `alpha=32`, `seq_len=1024`); `merge.py` merges the LoRA adapter; `export.py` converts to CPU GGUF and writes SHA-256 to `artifacts/model-manifest.json`.
2. **M10 Serving**: `/ready` returns `503` if `SCORER_MODEL_PATH` is absent. `/score` serializes CPU calls behind `asyncio.Semaphore(1)`, validates `DimensionScore` + `evidence_ids`, retries once on invalid JSON, falls back to M5 `POST /llm` if still invalid, and returns `Abstention` if both fail.
3. **Comparison**: `eval/models/compare.py` records `native_json_valid_rate` (before retry/fallback) separately from `end_to_end_valid_rate`, plus MAE, within-1 share, evidence-ID share, latency, cost, and negative diagnostic cases.

## 3. Key files
- [jobs/finetune/configs/qlora.yaml](../../../jobs/finetune/configs/qlora.yaml) & [jobs/finetune/train_colab.ipynb](../../../jobs/finetune/train_colab.ipynb)
- [services/scorer/src/inference.py](../../../services/scorer/src/inference.py)
- [eval/models/compare.py](../../../eval/models/compare.py)
- [scripts/import-model.ps1](../../../scripts/import-model.ps1)

## 4. Concrete example
- Local scorer outputs `"not-json-output"` on attempt 0 and attempt 1 (`native_valid=False`, `retried=True`), then calls M5 `/llm` (`fallback_used=True`) which returns valid JSON `{"score": 3.5, "evidence_ids": ["hn_1#c0"], ...}`. If M5 also cites an unknown ID `fake_999#c0`, M10 returns `Abstention(status="ABSTAINED")`.

## 5. Commands, checks, and remaining blockers
- `.\.venv\Scripts\python.exe -m pytest tests/contracts tests/unit -q`
- `.\.venv\Scripts\python.exe -m ruff check .`
- `.\.venv\Scripts\python.exe -m mypy`
- **Remaining**: Human runs `jobs/finetune/train_colab.ipynb` on Colab T4 GPU, exports GGUF + manifest, imports with `scripts/import-model.ps1`, and captures `E22` and `E23`.

## 6. Key concepts & Viva Q&A
1. *What is the difference between a LoRA adapter and a merged model?*  
   A LoRA adapter stores only small low-rank weight deltas (~tens of MB); merging adds those deltas back into the base weights so the model can be exported to standalone GGUF for CPU inference.
2. *Why do we report `native_json_valid_rate` separately from `end_to_end_valid_rate`?*  
   So hosted fallback cannot hide a poorly trained local model's formatting failures.
3. *Why does M10 serialize CPU inference with `asyncio.Semaphore(1)`?*  
   The 4 validation agents in M9 run logically concurrently, but a 16 GB laptop CPU runs llama.cpp fastest and avoids OOM when requests are queued one at a time.
4. *What happens if `SCORER_MODEL_PATH` is missing at runtime?*  
   `/ready` returns HTTP `503` so Kubernetes never routes traffic to a broken or untrained base scorer.
5. *Why is `eval/models/compare.py` looking for a negative case?*  
   Honest evaluation reports where fine-tuning did *not* help (e.g., calibration drift on an edge case) rather than claiming universal improvement.

## 7. Spoken explanation (60–90s)
"In Phase 4, I built the end-to-end fine-tuning and CPU serving pipeline. On Colab T4, `jobs/finetune` validates our grouped dataset manifest, trains a QLoRA adapter on `Qwen2.5-1.5B-Instruct`, merges the weights, and exports a SHA-256-verified CPU GGUF artifact. In M10 (`scorer`), requests are queued on CPU, strictly validated against `DimensionScore` and retrieved `evidence_ids`, retried once on bad JSON, routed to M5's hosted fallback if needed, and explicitly abstained if neither succeeds. Finally, `eval/models/compare.py` compares base, fine-tuned, and hosted models on identical held-out examples."

## 8. Screenshots captured
- Pending Colab GPU training (`E23`) and model comparison (`E22`).

## 9. Ownership & AI usage record
- **Member 2 (Mahrukh)**: Owns M10/M10t, Colab training execution, artifact manifest, and model comparison.
- **AI usage**: Assistant wrote the QLoRA CLI/notebook, M10 retry/fallback scorer, comparison harness, and unit tests.
