# Member 2 Report Sections (Measured Results & Honest Status)

Owner: Mahrukh Masroor (`member-2`).

## A. Knowledge Base, Sources, and Hybrid Retrieval
- **Approved Public Sources**: Hacker News Firebase API (`hacker-news.firebaseio.com`), GitHub REST (`api.github.com`), and Stack Exchange public API (`api.stackexchange.com`). All runtime external calls route exclusively through M5 (`services/tools`) with HTTPS-only enforcement, DNS/private-IP/metadata anti-SSRF checks, redirect revalidation, 512 KiB payload caps, and prompt-injection sanitization.
- **Normalization & Provenance**: M4 (`services/scouts`) normalizes records into `IdeaCard`s preserving `record_type` (`product`, `problem`, `repository`, `question`), `license`, `attribution`, and `provenance_group`, keeping unknown `stage`/`funding_usd` as `null`. M6i (`jobs/ingestion`) deduplicates canonical URLs/identities, chunks text into `Evidence` (`card_id#chunk_id`), and writes idempotent SHA-256 snapshots.
- **Measured 20-Query Worksheet Retrieval (`docs/evidence/phase-02-retrieval-sample.json`, `docs/evidence/e21.png`)**:
  - Snapshot (`158be44db886`): 11 deduplicated cards (5 GitHub, 5 Stack Exchange, 1 Hacker News; 4 duplicates dropped), 30 chunks, 20 queries (`Member 1: 1..10`, `Mahrukh: 1..10`).
  - **Keyword**: `Recall@5 = 0.80`, `nDCG@5 = 0.7815`
  - **Dense (64-d hashed n-gram)**: `Recall@5 = 0.75`, `nDCG@5 = 0.5948`
  - **Hybrid (RRF + deterministic reranker)**: `Recall@5 = 0.75`, `nDCG@5 = 0.7500`
  - *Note*: Live 1,500-card full-corpus ingestion & baseline update remain `PENDING_LIVE_RUN`.

## B. Fine-Tuning, Serving, and Model Comparison
- **Dataset & Leakage Controls (`data/finetune/manifest.json`)**:
  - Total rows: **480** across **80** unique ideas (`80` per dimension across all 6 dimensions), split strictly by `idea_id` (`seed=42`): **356 train rows**, **59 validation rows**, **65 test rows** (**124 held-out rows**).
  - `jobs/finetune/dataset.py` blocks any verdict calibration IDs via `LeakageError`.
  - Human hand-check status (`>=30` each): `PENDING_HUMAN_CHECKS_30_EACH`.
- **Colab T4 QLoRA Training & GGUF Export (`artifacts/model-manifest.json`, `docs/evidence/training_evidence(colab).png`)**:
  - Base model: `Qwen/Qwen2.5-1.5B-Instruct` (`Apache-2.0`), 4-bit QLoRA (`r=16`, `alpha=32`, `dropout=0.05`, `seq_len=1024`, `lr=2e-4`, `epochs=2`, `micro_batch_size=1`, `grad_accum=8`, `float16` compute on Tesla T4).
  - Smoke run (`--smoke`, 2 steps): `train_loss = 3.0856` (`3.176 -> 2.995` in `12.66s`).
  - Full training + adapter merge + `llama.cpp` export: `artifacts/scorer-q4_k_m.gguf` (`1.64 GiB`, `338` tensors), SHA-256 `ddf87f150e3f4f9cb1582719f5c1ee15fc9c7529a7fbfb4de6e9ecda3de38686`.
- **M10 CPU Serving & Model Comparison**:
  - M10 (`services/scorer`) serializes CPU inference (`asyncio.Semaphore(1)`), validates `DimensionScore` + `evidence_ids`, retries once on invalid JSON, falls back to M5 `POST /llm` if needed, and abstains on double failure.
  - Live `base` vs `fine_tuned` vs `hosted` held-out comparison table (`eval/models/compare.py`): `PENDING_LIVE_RUN`.

## C. Critic Guardrails, AgenticOps, and CI Gates
- **M12 Critic & M9 Validators**: M9 runs 4 parallel agents (`demand`, `competition`, `feasibility`, `risk`) mapped to all 6 dimensions. M12 verifies `evidence_id` existence, quote/content support, prompt-injection safety, and `objection_id` deduplication.
- **M13 AgenticOps**: Persists secret-redacted JSONL traces per `run_id`, supports non-destructive `mode="replay"` replay, aggregates `$0`-aware token/latency/fallback/injection metrics, and computes post-ingestion drift against baselines.
- **CI/CD Gates (`docs/evidence/e4.png`, `docs/evidence/allcheckspassed.png`)**: `.github/workflows/ci.yml` runs Python lint/types, pytest, UI tests/build, Kubernetes manifest validation, a 17-image Docker + Trivy scan matrix, and `behavior-and-retrieval-gate` under `required-ci-gate`.

## D. Honest Limitations & Next Steps
- **CPU Inference Latency**: Serializing 1.5B GGUF inference on a 16 GB laptop CPU keeps memory safe but increases per-run latency when 4 M9 agents queue behind M10.
- **Free-Tier Quotas & Dataset Scope**: Unauthenticated GitHub/Stack Exchange and free-tier Gemini limits constrain batch throughput; 1,500-card live ingestion, 60 human hand-checks, and live `base` vs `fine_tuned` vs `hosted` comparison remain open operational steps.
