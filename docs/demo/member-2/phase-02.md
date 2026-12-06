# Member 2 — Phase 2 Demo & Teaching Note

## 1. What this phase adds and why it was needed
Phase 2 turns the Phase 1 scaffolds into a real, verifiable evidence pipeline: M5 (`tools`) enforces allowlisted HTTPS egress and prompt-injection sanitization, M4 (`scouts`) and M6i (`jobs/ingestion`) normalize and deduplicate external records into chunked `Evidence` snapshots, M6 (`kb`) serves hybrid search (keyword + dense + RRF + reranking), and `eval/retrieval` measures `Recall@5` and `nDCG@5` against a regression baseline.

## 2. Chronological walkthrough (API record → Evidence → Retrieval)
1. **Fetch (M5)**: `POST /fetch` validates `https://` scheme, allowlisted domain, non-private DNS resolution, bounded redirects, and 512 KiB size cap, then runs `sanitize_untrusted_text`.
2. **Normalize (M4)**: `normalize_hackernews` / `normalize_github` / `normalize_stackexchange` maps fields into `IdeaCard`, preserving `license`, `attribution`, `provenance_group`, and leaving unknown `stage`/`funding_usd` as `None`.
3. **Dedupe & Chunk (M6i)**: `deduplicate_cards` drops duplicate canonical URLs/source identities while keeping distinct sources; `chunk_card` splits text into 400-char overlapping `Evidence` chunks (`card_id#c0`, etc.) and generates 64-d embeddings.
4. **Hybrid Search (M6)**: `HybridIndex.search` filters by source/niche/date, scores keyword BM25 + dense cosine similarity, fuses via RRF (`1/(60+rank)`), and applies a second-stage deterministic reranker.

## 3. Function walkthroughs
- **`validate_outbound_url` ([services/tools/src/security.py](../../../services/tools/src/security.py))**:
  - *Inputs*: URL string, `allowed_domains`, `resolve_dns`.
  - *Algorithm*: Rejects non-HTTPS, embedded `user:pass@`, hosts outside allowlist, and any resolved IP that is private/loopback/link-local (`169.254.169.254`).
  - *Output/Errors*: Returns validated URL or raises `SecurityPolicyError` (mapped to HTTP `403`).
- **`deduplicate_cards` ([jobs/ingestion/pipeline.py](../../../jobs/ingestion/pipeline.py))**:
  - *Inputs*: `list[IdeaCard]`.
  - *Algorithm*: Tracks seen canonical URLs and `(source, source_identity)` pairs; skips exact duplicates without collapsing independent platforms discussing the same problem.
  - *Output*: `(unique_cards, dropped_count)`.
- **`HybridIndex.search` ([services/kb/src/retrieval.py](../../../services/kb/src/retrieval.py))**:
  - *Inputs*: `query`, `top_k`, `mode`, metadata filters.
  - *Algorithm*: Filters chunks, ranks by `keyword_score` and `cosine_similarity`, merges top-20 lists with `rrf_fuse`, and re-scores with `rerank_score` (coverage + title overlap + exact phrase).
  - *Output*: `list[Evidence]` validated against `contracts.models.Evidence`.

## 4. Concrete example
- Query: `"floor plan svg dxf"` against a 3-card snapshot (`hn_50706368`, `gh_291137`, `se_softwareengineering_263589`).
- `HybridIndex.search` ranks `hn_50706368#c0` first (`Recall@5 = 1.0`, `nDCG@5 = 1.0`).

## 5. Commands, checks, and remaining blockers
- Offline tests: `.\.venv\Scripts\python.exe -m pytest tests/contracts tests/unit -q`
- Lint & types: `.\.venv\Scripts\python.exe -m ruff check .` and `.\.venv\Scripts\python.exe -m mypy`
- Remaining human action: Run live 1,500-card ingestion (`python -m jobs.ingestion --target 1500 ...`) and fill Mahrukh's 10 retrieval queries (`E21`).

## 6. Key concepts & Viva Q&A
- **Keyword vs. Dense vs. Hybrid**: Keyword finds exact terms (like `"DXF"`), dense finds paraphrases, and RRF + reranking combines both without needing score calibration between them.
- **Provenance vs. Deduplication**: Deduplication removes identical URLs/items; `provenance_group` groups correlated posts so one announcement across platforms still counts as 1 independent source.
- **Recall@5 & nDCG@5**: Recall@5 measures whether the relevant card is in the top 5; nDCG@5 rewards placing it at rank 1 over rank 5.

**Viva Q&A**:
1. *Why does M5 revalidate redirects?*  
   An allowlisted URL could redirect (`302`) to `http://169.254.169.254` (SSRF); revalidating every hop prevents redirect bypasses.
2. *Why not drop the whole card if prompt-injection text is found?*  
   We redact the directive (`[REDACTED_DIRECTIVE]`), log the `audit` record, and keep the legitimate evidence text marked `untrusted: true`.
3. *Why is `alembic_version_kb` separate from `services/profile` migrations?*  
   So Member 1's app schema and Member 2's knowledge schema never race or conflict.
4. *How does repeatable ingestion avoid doubling card counts?*  
   `run_ingestion_snapshot` keys cards by stable `id`, tracks `added` vs `updated`, and recomputes a deterministic SHA-256 `snapshot_version`.
5. *What happens if `Recall@5` drops by 0.10 in evaluation?*  
   `check_regression_gate` fails (exceeds `max_drop=0.05`) and blocks the PR.

## 7. Spoken explanation (60–90s)
"In Phase 2, I implemented the full evidence and retrieval pipeline. M5 (`tools`) is our sole external HTTP boundary with an allowlist for Hacker News, GitHub, and Stack Exchange, anti-SSRF IP checks, redirect revalidation, payload size caps, and prompt-injection sanitization. M4 (`scouts`) normalizes raw API records into `IdeaCard`s, and M6i (`jobs/ingestion`) deduplicates them, chunks them into `Evidence` (`card_id#chunk_id`), and builds repeatable SHA-256 snapshots. Finally, M6 (`kb`) implements hybrid retrieval combining keyword scoring, dense cosine similarity, Reciprocal Rank Fusion, and a second-stage reranker, evaluated by `eval/retrieval` with `Recall@5` and `nDCG@5` regression gates."

## 8. Screenshots captured
- Pending live 1,500-card ingestion + retrieval report (`E21`).

## 9. Ownership & AI usage record
- **Member 2 (Mahrukh)**: Owns M4, M5, M6/M6i, knowledge migrations, and retrieval evaluation.
- **AI usage**: Assistant implemented M5 security/sanitizer, M4 normalizers, M6i snapshot pipeline, M6 hybrid retriever, and Phase 2 unit tests.
