# Member 2 — Joint Demo Cheatsheet & Viva Prep

## 1. 5–8 Minute Joint Demo Sequence
1. **Profile & Discover (Member 1 UI)**: Sign in, show saved student profile (hours/week, team size, goal), run Discover on a niche.
2. **Evidence & Hybrid RAG (Member 2 M4/M5/M6)**: Show retrieved `IdeaCard`s and `Evidence` (`card_id#chunk_id`) with source URLs, `provenance_group`, and `stage=null` when unknown.
3. **Validate & Verdict Card (Member 2 M9/M10/M12 + Member 1 M11)**: Submit an idea, watch 4 parallel validation agents (`demand`, `competition`, `feasibility`, `risk`), show all 6 dimension scores, deterministic gates, sensitivity (`BORDERLINE` if any of the 14 scenarios flips), and `what_would_make_go`.
4. **Challenge & Version 2**: Submit an objection; show M12 critic checking quote support + `objection_id` deduplication, then apply a what-if change to create immutable Version 2.
5. **AgenticOps & NetworkPolicy (Member 2 M13 + M5)**: Show `GET /runs/{id}/trace` (redacted secrets, token counts, `$0` cost), `POST /replay` (`mode="replay"`), `GET /metrics`, and `scd_shared.netcheck` blocked from `orchestrator` vs allowed from `tools` (`E11`).

## 2. 15+ Viva Questions & Short Answers

1. **Why doesn't the LLM decide the final GO/PIVOT/NO-GO verdict?**  
   To keep decisions deterministic, auditable, and testable; the LLM only produces evidence-backed `DimensionScore`s while M11 evaluates fixed gates, weights, and thresholds in Python.
2. **How does the 3-source / 2-platform evidence gate avoid being gamed?**  
   `GateFacts` counts distinct `provenance_group` values and distinct `platforms`, not chunk count. Multiple chunks or cross-posts share one `provenance_group`.
3. **Why did we use RRF + a second-stage reranker instead of vector search alone?**  
   Keyword BM25 catches exact technical terms (e.g., `DXF`), dense vectors catch semantic paraphrases, RRF fuses both without score calibration, and the reranker boosts title overlap and exact phrases.
4. **How do you prevent SSRF and prompt injection in M5 (`tools`)?**  
   M5 enforces HTTPS-only, a 3-domain allowlist, DNS resolution checks blocking private/loopback/metadata IPs (`169.254.169.254`), redirect revalidation, 512 KiB payload caps, and regex-based directive redaction with an audit trail.
5. **What is the difference between `native_json_valid_rate` and `end_to_end_valid_rate`?**  
   Native validity measures raw local model output *before* retry or hosted fallback, so a fallback cannot hide a weak fine-tuned model.
6. **Why do we train QLoRA on Colab GPU but serve GGUF on laptop CPU?**  
   4-bit QLoRA training on `Qwen2.5-1.5B-Instruct` requires ~15 GB GPU VRAM (Colab T4), whereas the merged quantized GGUF runs on CPU inside a 16 GB laptop's Minikube cluster.
7. **Why does M10 serialize CPU inference while M9 runs 4 agents concurrently?**  
   M9's 4 agents are logically concurrent for feature/evidence orchestration, while M10 queues actual llama.cpp calls behind `asyncio.Semaphore(1)` to avoid CPU thrashing and OOM.
8. **How does M12 critic verify claims beyond checking that `evidence_id` exists?**  
   It verifies `quoted_text` matches the retrieved quote, checks content token overlap, and blocks prompt-injection directives.
9. **How is training/test data leakage prevented?**  
   `jobs/finetune/dataset.py` groups all rows by `idea_id` and near-duplicate text prefix before splitting, and explicitly raises `LeakageError` if any verdict calibration idea enters the dataset.
10. **What happens when evidence is missing or both local + fallback models fail?**  
    The system emits an explicit `Abstention(status="ABSTAINED")` record—never `0` or a fabricated citation.
11. **How does M13 handle replay without polluting live observations?**  
    `replay_run_traces` reads the original JSONL trace without modifying it and tags every replayed step with `"mode": "replay"`.
12. **How do you track cost when using free-tier Gemini API?**  
    M13 records `cost_usd=0.0` alongside `tokens_in`, `tokens_out`, and `pricing_version` so free-tier quota consumption is still audited.
13. **Why are `services/profile` and `services/kb` Alembic migrations kept separate?**  
    To enforce clean ownership boundaries (`app` tables vs `knowledge` tables) and prevent two migration histories from racing.
14. **Why does `required-ci-gate` in `.github/workflows/ci.yml` use `if: always()`?**  
    So cancelled or failed upstream jobs explicitly fail the aggregate PR check rather than being skipped and appearing green.
15. **How do we prove Kubernetes NetworkPolicy actually blocks egress?**  
    By running `python -m scd_shared.netcheck --url https://api.github.com` from both `deploy/orchestrator` (expected timeout/block) and `deploy/tools` (expected success).
16. **How is the partner's M11 verdict engine tested?**  
    Deterministically offline against fixed rubrics, ordered gates (evidence -> feasibility -> risk -> duplicate), 14 sensitivity scenarios, and bounded what-if suggestions.
