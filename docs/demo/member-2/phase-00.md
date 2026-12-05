# Member 2 — Phase 0 Demo & Teaching Note

## 1. What this phase adds and why it was needed
Phase 0 freezes the shared contracts, service boundaries, data/provenance rules, and free-tier model/GPU plan for Member 2 before any service code or data collection begins. Without freezing `card_id`, `evidence_id`, `provenance_group`, and abstention semantics first, Member 1's orchestrator/verdict engine and Member 2's retrieval/scoring services would drift into incompatible JSON payloads.

## 2. Chronological walkthrough (Start → Steps → Final behavior)
1. **Starting situation**: `origin/dev` (`af4bb73`) contained Member 1's Phases 0–4 work and shared `contracts/`, while `config/images.json` listed Member 2's 11 units under `partner_pending`.
2. **Branch & environment setup**: Created `member-2` from `origin/dev` and installed Python 3.12 `.venv` dependencies from `requirements-dev.lock`.
3. **Contract & design freeze**: Reviewed `contracts/models.py`, `contracts/workflows.py`, and `docs/handoffs/member-1-contracts.md`; documented Member 2's service ports, Dockerfiles, egress rules, and DB schema ownership in `docs/handoffs/member-2-services.md`.
4. **Data & model plan**: Documented the 3-source allowlist (Hacker News, GitHub, Stack Exchange), `>= 1,500`-card deduplication/provenance plan, grouped dataset split (`>= 300` train, `>= 60` human-checked held-out), and `Qwen/Qwen2.5-1.5B-Instruct` QLoRA plan in `data/README.md`.
5. **Final behavior**: Phase 0 documentation and progress tracking are ready for human preflight verification (hosted API + Colab GPU + 10 retrieval queries) and commit to `member-2`.

## 3. Key files and concepts
- [contracts/models.py](../../../contracts/models.py): Defines `IdeaCard`, `Evidence` (`evidence_id == f"{card_id}#{chunk_id}"`), `DimensionScore`, `Abstention`, and `GateFacts`.
- [contracts/workflows.py](../../../contracts/workflows.py): Defines `AgentReply` enforcing the 4-agent → 6-dimension mapping (`demand`, `competition`, `feasibility`, `risk`).
- [docs/handoffs/member-2-services.md](../../handoffs/member-2-services.md): Specifies ports (`8000`), non-root containers, M5-only external egress, and separate `kb` Alembic history.
- [data/README.md](../../../data/README.md): Defines source allowlist, provenance grouping, and train/held-out/calibration isolation.

## 4. Concrete example: How data becomes evidence
1. **Raw API record**: Hacker News item `50706368` ("Ask HN: Floor plan as code...").
2. **Normalized `IdeaCard`**: `id="hn_50706368"`, `record_type="problem"`, `provenance_group="hn_50706368"`, `source="hackernews"`.
3. **Chunked `Evidence`**: `evidence_id="hn_50706368#c0"`, `quote="Need a CLI tool to export floor plans to SVG/DXF/PDF"`.
4. **Scoring & Gate**: M9 validator cites `hn_50706368#c0` in `DimensionScore.evidence_ids`. M11 verdict engine counts unique `provenance_group` values across platforms (`>= 3` sources, `>= 2` platforms) before allowing `GO`/`PIVOT`.

## 5. Commands, checks, and remaining blockers
- **Offline test command**: `.\.venv\Scripts\python.exe -m pytest tests/contracts tests/unit -q`
- **Lint & typecheck**: `.\.venv\Scripts\python.exe -m ruff check .` and `.\.venv\Scripts\python.exe -m mypy`
- **Remaining human checks**: Verify Member 2's Google AI Studio free-tier key, Colab free GPU access, and fill rows `Mahrukh,1..10` in `docs/handoffs/retrieval-query-worksheet.csv`.

## 6. Key concepts & Viva Q&A

**Vocabulary**:
- **RAG (Retrieval-Augmented Generation)**: Searching real indexed cards/chunks in Postgres (`pgvector` + FTS) before scoring so every claim has a real `evidence_id` and quote.
- **Fine-tuning (QLoRA)**: Updating a small model's weights (`Qwen2.5-1.5B-Instruct`) on our rubric dataset on a GPU, rather than just changing prompts.
- **Hosted fallback**: Calling a free-tier cloud LLM (via M5) only when our local CPU model outputs invalid JSON after a retry or is unavailable, plus comparing it against our fine-tuned model.
- **CPU vs GPU separation**: Training requires a GPU (free Colab T4), whereas our 16 GB laptop runs the quantized merged model on CPU inside Kubernetes.

**Viva Q&A**:
1. *Why do we need both RAG and fine-tuning?*  
   RAG supplies up-to-date, verifiable external evidence (`card_id#chunk_id`), while fine-tuning teaches our small 1.5B model to follow our exact 6-dimension rubric and JSON schema reliably.
2. *Why is a hosted free fallback still needed if we fine-tune our own model?*  
   A small 1.5B CPU model can occasionally produce invalid JSON or miss edge cases; M5 provides a controlled, budgeted fallback and gives us a strong baseline for the required base vs. fine-tuned vs. hosted comparison.
3. *Why do we train on Colab GPU but serve on laptop CPU?*  
   Backpropagation/QLoRA training needs ~15 GB VRAM (T4 GPU), which our 16 GB RAM laptops lack; once trained and quantized (GGUF), inference fits on CPU.
4. *How do we prevent an idea from passing the evidence gate with 3 chunks from the same post?*  
   `GateFacts` counts distinct `provenance_group` values and distinct `platforms`, not raw chunk count.
5. *Why does M5 (`tools`) own all external internet access?*  
   Centralizing egress in M5 lets Kubernetes `NetworkPolicy` block all other pods from external internet access and enforces domain allowlists, anti-SSRF IP checks, rate limits, and token/request budgets in one place.

## 7. Spoken explanation (60–90s) & live demo sequence
"In Phase 0, I reviewed Member 1's shared Pydantic contracts and froze the design for Member 2's evidence, AI, and operations pipeline. Every external record from Hacker News, GitHub, or Stack Exchange becomes a normalized `IdeaCard` with a stable ID and `provenance_group`, and is split into `Evidence` chunks (`card_id#chunk_id`). This prevents duplicate posts or multiple chunks from gaming the 3-source evidence gate. We also separated our architecture so only `tools` (M5) can reach the internet, `kb` (M6) handles hybrid RAG on Postgres/pgvector, `scorer` (M10) serves our Colab-trained 1.5B model on CPU with a budgeted hosted fallback, and `agentops` (M13) records traces and drift. Finally, we locked our dataset split rules so verdict calibration ideas never leak into model training."

## 8. Screenshots captured
- None yet in Phase 0 for Member 2 (`E04`/`E05` start in Phase 1).

## 9. Ownership & AI usage record
- **Member 2 (Mahrukh)**: Owns M4, M5, M6/M6i, M7, M9, M10/M10t, M12, M13, and GitHub Actions; responsible for reviewing contracts, running preflight checks, and authoring 10 retrieval queries + 30+ label checks.
- **AI usage**: Assistant drafted `docs/handoffs/member-2-services.md`, `data/README.md`, `docs/progress/member-2.md`, and `docs/demo/member-2/phase-00.md` from `SCD_Member_2_Master_Guide.md` and `origin/dev` contracts; human review and verification pending.
