# Data, Provenance, and Model Artifact Plan

Owner: Member 2 (Mahrukh Masroor)  
Status: `AWAITING_USER_VERIFICATION` (Phase 0 plan; live 1,500-card ingestion runs in Phase 2)

## 1. Approved Public Sources & Allowlist

All runtime external HTTP requests pass through **M5 (`services/tools`)** with domain allowlist, HTTPS-only enforcement, bounded redirects with IP revalidation (anti-SSRF), per-host rate limiting, `Retry-After`/backoff, and payload size caps.

| Platform | Allowed Domain | Record Type Mapping | Attribution / License Handling |
|---|---|---|---|
| Hacker News | `hacker-news.firebaseio.com` | `problem` (Ask HN) / `product` (Show HN) | Store item ID, HN URL, author handle (no email), timestamp |
| GitHub REST | `api.github.com` | `repository` / `problem` (selected public issues) | Store repo/issue ID, public URL, SPDX license, owner/repo |
| Stack Exchange | `api.stackexchange.com` | `question` (product/tool pain) | Store question ID, site, CC BY-SA attribution & license link |

- **Target corpus**: `>= 1,500` usable, deduplicated `IdeaCard` records across all 3 platforms (~500 each initial target).
- **Unknown fields**: Never invent `stage` or `funding_usd`; keep `null` when absent. Never label Q&A posts as launched startups.
- **Provenance grouping**: Multiple chunks from the same card share `card_id` and `provenance_group`. Cross-posts or replies to the same thread share `provenance_group` so the 3-source / 2-platform evidence gate cannot be gamed by correlated text.

## 2. Retrieval Evaluation Plan

- **Queries**: `>= 20` human-written queries (`10+` Member 1, `10+` Member 2) stored in [docs/handoffs/retrieval-query-worksheet.csv](../docs/handoffs/retrieval-query-worksheet.csv) with `relevant_card_ids`, `snapshot_version`, and `review_provenance`.
- **Metrics**: `Recall@5` and `nDCG@5` against a frozen snapshot baseline, comparing keyword, dense, and hybrid (RRF + reranker) retrieval.

## 3. Fine-Tuning Dataset & Grouped-Split Plan

- **Target collection**: `420+` candidate `(idea, evidence, dimension)` examples covering all 6 dimensions (`demand_pain`, `competition`, `differentiation`, `feasibility`, `risk`, `learning`) and integer score levels `0–5`.
- **Grouped splitting**: Split strictly by `idea_id` (and near-duplicate cluster) across `train` / `validation` / `test` so all variants of an idea stay in one split.
  - Assert `len(train) >= 300` **after** splitting.
  - Assert `len(held_out_human_checked) >= 60` (`>= 30` hand-checked by Member 1 + `>= 30` hand-checked by Member 2 with reviewer name, original draft, correction, and reason).
- **Verdict calibration isolation**: The `>= 24` verdict calibration ideas (`eval/verdict/`) must never enter scorer training, validation, or test splits.

## 4. Model & Hosted Fallback Manifest Plan

- **Base small model**: `Qwen/Qwen2.5-1.5B-Instruct` (Apache 2.0), trained with QLoRA/PEFT on free Google Colab GPU (`jobs/finetune/train_colab.ipynb`).
- **CPU serving artifact**: Merged + CPU-quantized GGUF exported from our own fine-tuned adapter, stored outside Git (free Hugging Face repo / release asset) and verified via `artifacts/model-manifest.json` (base revision, adapter SHA-256, GGUF SHA-256, license, training run ID).
- **Hosted fallback**: Configured via `HOSTED_MODEL_ID` in `.env` / Kubernetes Secret (free Google AI Studio tier, e.g., `gemini-3.5-flash-lite`), accessed solely through M5 `POST /llm` with token/request/quota accounting (`cost_usd = 0`).
