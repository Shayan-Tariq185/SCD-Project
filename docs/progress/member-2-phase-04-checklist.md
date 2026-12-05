# Member 2 — Phase 4 Checklist

Phase: **4 — Real GPU fine-tuning, CPU artifact and comparison**  
Overall Status: `AWAITING_USER_VERIFICATION`

| Requirement | Owning File(s) | Verification Method | Actual Result / Evidence Path | Status |
|---|---|---|---|---|
| QLoRA config, CLI (`validate_data`, `train`, `merge`, `export`) & Colab notebook | `jobs/finetune/configs/qlora.yaml`, `jobs/finetune/*.py`, `jobs/finetune/train_colab.ipynb` | Offline `validate_data` + human Colab GPU run | Code & notebook ready; awaiting human Colab GPU run (`E23`) | `AWAITING_USER_VERIFICATION` |
| M10 CPU scorer with startup load, queue, JSON retry, M5 fallback & abstention | `services/scorer/src/inference.py`, `services/scorer/src/main.py` | `pytest tests/unit/test_member2_phase4_scorer_compare.py` | Enforces `503` when missing, retries once, falls back via M5, abstains on double fail | `AWAITING_USER_VERIFICATION` |
| Windows model SHA-256 verification & import script | `scripts/import-model.ps1` | Human runs after Colab GGUF export | Verifies `gguf_sha256` against `artifacts/model-manifest.json` | `AWAITING_USER_VERIFICATION` |
| Model comparison harness (`base` vs `fine_tuned` vs `hosted`) | `eval/models/compare.py` | `pytest` comparison metrics & negative case | Computes MAE, within-1, native JSON validity, evidence share, latency/cost (`E22`) | `AWAITING_USER_VERIFICATION` |
| Phase 4 demo & teaching note | `docs/demo/member-2/phase-04.md` | File inspection | Created with QLoRA, quantization, queue, and viva Q&As | `VERIFIED_AWAITING_APPROVAL` |
