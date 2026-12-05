# Member 2 Report Sections (Draft for Final <=10-Page PDF Integration)

Owner: Mahrukh Masroor (`member-2`).  
Note: Only include measured numbers from actual live runs once executed; any placeholder below is explicitly marked `PENDING_LIVE_RUN`.

## A. Knowledge Base, Sources, and Hybrid Retrieval
- **Approved Public Sources**: Hacker News Firebase API (`hacker-news.firebaseio.com`), GitHub REST (`api.github.com`), and Stack Exchange public API (`api.stackexchange.com`). All runtime external calls route exclusively through M5 (`services/tools`) with HTTPS-only enforcement, DNS/private-IP/metadata anti-SSRF checks, redirect revalidation, 512 KiB payload caps, and prompt-injection sanitization.
- **Normalization & Provenance**: M4 (`services/scouts`) normalizes records into `IdeaCard`s preserving `record_type` (`product`, `problem`, `repository`, `question`), `license`, `attribution`, and `provenance_group`, keeping unknown `stage`/`funding_usd` as `null`. M6i (`jobs/ingestion`) deduplicates canonical URLs/identities, chunks text into `Evidence` (`card_id#chunk_id`), and writes idempotent SHA-256 snapshots.
- **Hybrid Search & Evaluation**: M6 (`services/kb`) combines BM25-style keyword scoring, 64-d dense cosine similarity, Reciprocal Rank Fusion (`1/(60+rank)`), and a second-stage deterministic reranker (coverage, title overlap, exact phrase). `eval/retrieval` measures `Recall@5` and `nDCG@5` against `eval/retrieval/baseline.json`. *(Live 1,500-card counts & 20-query human retrieval table: `PENDING_LIVE_RUN`.)*

## B. Fine-Tuning, Serving, and Model Comparison
- **Dataset & Leakage Controls**: `jobs/finetune/dataset.py` groups all `(idea, evidence, dimension)` rows by `idea_id` and near-duplicate text prefix, blocks any verdict calibration IDs via `LeakageError`, and exports Qwen2.5 chat-format JSONL (`>=300` train rows, `>=60` human-checked held-out rows).
- **Training & CPU Serving**: `Qwen/Qwen2.5-1.5B-Instruct` is fine-tuned with 4-bit QLoRA (`r=16`, `alpha=32`, `seq_len=1024`, `lr=2e-4`) on free Colab T4 GPU (`jobs/finetune/train_colab.ipynb`), merged, and exported to CPU GGUF with SHA-256 verification (`artifacts/model-manifest.json`). M10 (`services/scorer`) serializes CPU inference (`asyncio.Semaphore(1)`), retries once on invalid JSON, falls back to M5 `POST /llm` if needed, and abstains on double failure.
- **Model Comparison**: `eval/models/compare.py` evaluates `base`, `fine_tuned`, and `hosted` on identical held-out rows, reporting `native_json_valid_rate` separately from `end_to_end_valid_rate`, MAE, within-1 share, valid evidence-ID share, latency, cost, and negative diagnostic cases. *(Live comparison table: `PENDING_LIVE_RUN`.)*

## C. Critic Guardrails, AgenticOps, and CI Gates
- **M12 Critic & M9 Validators**: M9 runs 4 parallel agents (`demand`, `competition`, `feasibility`, `risk`) mapped to all 6 dimensions. M12 verifies `evidence_id` existence, quote/content support, prompt-injection safety, and `objection_id` deduplication.
- **M13 AgenticOps**: Persists secret-redacted JSONL traces per `run_id`, supports non-destructive `mode="replay"` replay, aggregates `$0`-aware token/latency/fallback/injection metrics, and computes post-ingestion drift against baselines.
- **CI/CD Gates**: `.github/workflows/ci.yml` enforces Python lint/types, pytest, UI tests/build, Kubernetes manifest validation, a 17-image Docker + Trivy scan matrix, and `behavior-and-retrieval-gate` under `required-ci-gate`.

## D. Honest Limitations & Next Steps
- **CPU Inference Latency**: Serializing 1.5B GGUF inference on a 16 GB laptop CPU keeps memory safe but increases per-run latency when 4 M9 agents queue behind M10.
- **Free-Tier Quotas & Historical Window**: Unauthenticated GitHub/Stack Exchange and free-tier Gemini limits constrain batch throughput; monthly niche trends cover only available `published_at` history without fabricating missing months.
