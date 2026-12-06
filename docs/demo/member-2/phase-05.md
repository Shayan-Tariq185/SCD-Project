# Member 2 — Phase 5 Demo & Teaching Note

## 1. What this phase adds and why it was needed
Phase 5 implements the 4 parallel validation agents in M9 (`services/validators`), persistent AgenticOps observability in M13 (`services/agentops`), and the executable evaluation job suites (`jobs/evaluation`). This connects scoring, trace correlation, replay, metrics, and post-ingestion drift into one auditable loop.

## 2. Chronological walkthrough (Validation run → Traces → Metrics)
1. **M9 Parallel Validation**: `run_parallel_validation` launches 4 async tasks (`demand`, `competition`, `feasibility`, `risk`) via `asyncio.gather`, returning all 6 mapped `DimensionScore`s (or `Abstention` on timeout/missing evidence), plus `estimated_effort_hours` and `risk_blocker`.
2. **M13 Trace & Replay**: `POST /trace` redacts sensitive keys (`api_key`, `authorization`, etc.) and appends JSONL under `TRACE_DIR/<run_id>.jsonl`. `POST /replay` replays recorded steps with `mode="replay"` without altering the original trace.
3. **M13 Metrics & Drift**: `GET /metrics` computes `cost_per_verdict_usd` (supporting `$0.0` with `total_tokens`), `avg_latency_by_agent_ms`, `cache_hit_rate`, `fallback_count`, and `blocked_injections`. `POST /drift` compares batch freshness and verdict distributions against a baseline.
4. **Evaluation Job**: `python -m jobs.evaluation --suite behavior` verifies retry/fallback, empty-source abstention, and poisoned-page sanitization offline.

## 3. Key files
- [services/validators/src/agents.py](../../../services/validators/src/agents.py)
- [services/agentops/src/store.py](../../../services/agentops/src/store.py)
- [jobs/evaluation/suites.py](../../../jobs/evaluation/suites.py)

## 4. Concrete example
- A validation run `run-123` records a `llm_fallback` trace with `api_key="SECRET_KEY_123"`, `tokens_in=120`, `tokens_out=45`, `cost_usd=0.0`. `GET /runs/run-123/trace` returns `[REDACTED]`, `GET /metrics` reports `total_tokens=165`, `cost_per_verdict_usd=0.0`, `fallback_count=1`, and `POST /replay` returns `mode="replay"`.

## 5. Commands, checks, and remaining blockers
- `.\.venv\Scripts\python.exe -m pytest tests/contracts tests/unit -q`
- `.\.venv\Scripts\python.exe -m ruff check .`
- `.\.venv\Scripts\python.exe -m mypy`
- **Remaining**: Run live integrated stack with Member 1's orchestrator/verdict/UI and capture `E18–E20`.

## 6. Key concepts & Viva Q&A
1. *Why do M9 agents run concurrently while M10 serializes CPU inference?*  
   M9 agents are logically independent (`demand`, `competition`, `feasibility`, `risk`) and can compute features/network calls concurrently, while M10 queues actual CPU llama.cpp calls with `asyncio.Semaphore(1)` to avoid CPU thrashing/OOM.
2. *How does M13 keep replay honest?*  
   `replay_run_traces` reads the original `<run_id>.jsonl` without modifying it and tags every returned step with `"mode": "replay"`.
3. *Why does M13 track tokens when `cost_usd == 0.0`?*  
   Free-tier APIs still have strict RPM/TPM/RPD quotas; tracking tokens prevents silent quota exhaustion.
4. *What is the difference between M13 audit and M3/M5 budget enforcement?*  
   M3/M5 enforce caps before/during execution (claim-before-spend); M13 records and aggregates what actually happened.
5. *What does `compute_drift_report` return when no prior baseline exists?*  
   `status: "NO_BASELINE_YET"` rather than inventing synthetic baseline deltas.

## 7. Spoken explanation (60–90s)
"In Phase 5, I built M9's four parallel validation agents and M13's AgenticOps service. M9 dispatches `demand`, `competition`, `feasibility`, and `risk` concurrently to produce all six dimension scores, profile-based effort estimates, and safety blocker checks, abstaining cleanly on timeouts. M13 persists sanitized JSONL traces per run ID, supports non-destructive replay tagged `mode=replay`, aggregates token/latency/fallback/injection metrics even at zero dollar cost, and computes post-ingestion drift against baselines. Finally, `jobs/evaluation` packages these behavior and retrieval checks as a runnable Kubernetes evaluation job."

## 8. Screenshots captured
- Pending live integrated run (`E18–E20`).

## 9. Ownership & AI usage record
- **Member 2 (Mahrukh)**: Owns M9, M13, and `jobs/evaluation`.
- **AI usage**: Assistant implemented M9 parallel agents, M13 trace store/replay/metrics/drift, evaluation suites, and Phase 5 tests.
