# Evidence-Based Student Project Idea Generator and Validator — Final Report

**Course**: CS4032 Software Construction and Development, FAST-NUCES  
**Repository**: `https://github.com/Shayan-Tariq185/SCD-Project`  
**Team**: Member 1 (Shayan Tariq — Product, Workflows, Verdict, Platform) & Member 2 (Mahrukh Masroor — Evidence, RAG, Fine-Tuning, Critic, AgenticOps, CI)

---

## 1. Executive Summary & Architectural Reconciliations
We built an evidence-based project idea generator and validator for students using Python 3.12 + FastAPI/Pydantic, React/Vite + TypeScript, PostgreSQL (`pgvector`), Redis, Docker Compose, Kubernetes (Minikube with Calico), GitHub Actions, and Jenkins. Rather than letting an LLM decide outcomes directly, LLMs produce evidence-cited `DimensionScore`s while a deterministic Python engine (M11) computes ordered gates, weighted totals, confidence, sensitivity, and bounded what-if scenarios.

**Key Design Reconciliations (ADRs 001–006)**:
- **Sensitivity Tie-Break (ADR 001)**: Followed Description §5.3 prose ("least-confident score") over Figure 4 ("weakest score") across 14 sensitivity scenarios (12 weight ±20% + 2 least-confident ±1).
- **Floor Precedence (ADR 001)**: Scores `< 50` map to `NO-GO` before applying the `1.5` dimension floor on the first 5 dimensions (`learning` excluded).
- **One Module Per Container**: Exceeded the 6-image floor with 17 distinct custom Dockerfiles (`ui`, `gateway`, `profile`, `orchestrator`, `ideation`, `verdict`, `scouts`, `tools`, `kb`, `analyst`, `validators`, `scorer`, `critic`, `agentops`, `ingest`, `finetune`, `evaluate`).
- **Branch Protection (ADR 004)**: Persistent `member-1` and `member-2` branches merge into `dev` via reviewed merge commits; `main` stays protected for final release. *(User decision on 2026-12-03 left `dev` unprotected in GitHub settings while keeping PR/review discipline.)*

---

## 2. System Architecture & Module Inventory
- **Member 1 Modules**: `services/ui` (React/Vite + Nginx `/api` proxy), `services/gateway` (auth, ownership, routing, HPA), `services/profile` (app Alembic schema, accounts, profiles, cache), `services/orchestrator` (M3 durable state machine, SSE, claim-before-spend budget reservations), `services/ideation` (M8 bounded Ideator/Gap Analyst/Skeptic debate), `services/verdict` (M11 pure deterministic engine, what-if, sensitivity).
- **Member 2 Modules**: `services/tools` (M5 sole external HTTP egress, allowlist, anti-SSRF, sanitizer), `services/scouts` (M4 normalizers), `jobs/ingestion` (M6i dedupe/chunk/embed/snapshot), `services/kb` (M6 hybrid RAG + reranker, separate `kb` Alembic schema), `services/analyst` (M7 monthly `published_at` trends & cited `Gap`s), `services/validators` (M9 4 parallel agents -> 6 dimensions), `services/scorer` (M10 CPU GGUF + retry + M5 fallback), `jobs/finetune` (M10t QLoRA + dataset split/leakage guard), `services/critic` (M12 quote/ID/poison verification), `services/agentops` (M13 JSONL traces, replay, metrics, drift), and `jobs/evaluation`.

---

## 3. Deterministic Verdict Engine, Rubrics & Worked Example
- **Ordered Hard Gates**: (1) Evidence `>= 3` independent `provenance_group`s across `>= 2` platforms else `INSUFFICIENT_EVIDENCE`; (2) Feasibility `estimated_effort_hours <= hours_per_week * weeks_available * team_size` else `NO-GO`; (3) Risk `risk_blocker is None` else `NO-GO`; (4) Duplicate same-user product fails unless `differentiation >= 3`.
- **Six Versioned Rubrics (`rubrics/v1/*.json`)**: Anchors for every integer score `0–5` plus `36` worked examples (`6` per dimension), keeping "higher is always better" across `demand_pain`, `competition`, `differentiation`, `feasibility`, `risk`, and `learning`.
- **Worked Portfolio Example**: Scores `(3.5, 2, 3, 4, 3.5, 4.5)` → weighted total `70.5` (`GO`), but lowering feasibility weight `25 -> 20` shifts score to `~69.87` (`PIVOT`), so `stability = BORDERLINE`. Verified in `eval/verdict` and `tests/unit/test_verdict_calibration.py`.

---

## 4. Knowledge Base, Sources & Hybrid Retrieval
- **Sources & Security**: Official APIs for Hacker News (`hacker-news.firebaseio.com`), GitHub (`api.github.com`), and Stack Exchange (`api.stackexchange.com`) routed through M5 with HTTPS-only, DNS/private-IP/metadata blocking, redirect revalidation, 512 KiB caps, and directive redaction.
- **Measured 20-Query Worksheet Evaluation (`docs/evidence/phase-02-retrieval-sample.json`)**:
  - Indexed sample (`158be44db886`): 11 deduplicated cards (5 GitHub, 5 Stack Exchange, 1 Hacker News; 4 duplicates dropped), 30 chunks.
  - **Keyword**: `Recall@5 = 0.80`, `nDCG@5 = 0.7815` | **Dense**: `Recall@5 = 0.75`, `nDCG@5 = 0.5948` | **Hybrid (RRF + reranker)**: `Recall@5 = 0.75`, `nDCG@5 = 0.7500`.
  - *Note*: Live 1,500-card ingestion & live 20-query baseline remain `PENDING_LIVE_RUN`.

---

## 5. Fine-Tuning, CPU Export & Model Serving
- **Grouped Dataset (`data/finetune/manifest.json`)**: 480 rows across 80 unique ideas (`80` per dimension), split by `idea_id` (`seed=42`) into **356 train**, **59 validation**, and **65 test** (**124 held-out**), with calibration-ID leakage blocked (`LeakageError`). Human 30+30 hand-checks remain `PENDING_HUMAN_CHECKS_30_EACH`.
- **Colab T4 QLoRA Training & GGUF Export (`artifacts/model-manifest.json`)**:
  - `Qwen/Qwen2.5-1.5B-Instruct` (`Apache-2.0`), 4-bit QLoRA (`r=16`, `alpha=32`, `seq_len=1024`, `lr=2e-4`, `epochs=2`, `float16` on Tesla T4).
  - Smoke run (`--smoke`): `train_loss = 3.0856` (`3.176 -> 2.995` in `12.66s`).
  - Merged & exported to `artifacts/scorer-q4_k_m.gguf` (`1.64 GiB`, `338` tensors, SHA-256 `ddf87f150e3f4f9cb1582719f5c1ee15fc9c7529a7fbfb4de6e9ecda3de38686`).
- **M10 Serving**: Serializes CPU inference (`asyncio.Semaphore(1)`), validates `DimensionScore` + `evidence_ids`, retries once, falls back via M5 `/llm`, and abstains if both fail. Live `base` vs `fine_tuned` vs `hosted` comparison (`eval/models/compare.py`) remains `PENDING_LIVE_RUN`.

---

## 6. Critic Guardrails & AgenticOps
- **M12 Critic**: Verifies `evidence_id` existence, `quoted_text` substring match, token overlap, prompt-injection blocking, and `objection_id` deduplication.
- **M13 AgenticOps**: Stores secret-redacted JSONL traces per `run_id`, supports non-destructive `mode="replay"` replay, computes `$0`-aware token/latency/fallback/injection metrics, and tracks post-ingestion drift (`NO_BASELINE_YET` when no baseline exists).

---

## 7. Platform, CI/CD, Kubernetes & Measured Resources
- **GitHub Actions (`.github/workflows/ci.yml`)**: All PRs to `dev`/`main` run Python lint/types, pytest, UI tests/build (`jsdom` + Vite), Kubernetes Kustomize validation, 17-image Docker + Trivy build matrix, and `behavior-and-retrieval-gate` under `required-ci-gate` (`docs/evidence/allcheckspassed.png`, `docs/evidence/e4.png`).
- **Jenkins & Kubernetes**: Member 1 verified Compose & Minikube deployments for owned services (`e38a4b0e9e06`), Postgres PVC (`2Gi`), and Jenkins controller/agent (`phase-05-resources-cicd-summary.json`: Jenkins peak `692.5 MiB` RAM / `14.2m` CPU; build agent peak `519.3 MiB` RAM / `22.6m` CPU). Joint 17-pod Kubernetes rollout, Calico `E11` egress proof, and `E03` conflict PR remain final integration steps.

---

## 8. Known Limits & Next Steps
- **Hardware & Quotas**: 16 GB laptop RAM requires serialized M10 CPU inference and prevents running Compose, full Minikube, and Jenkins simultaneously at peak load.
- **Remaining Operational Sign-Off**: Complete 1,500-card live ingestion, 60 human dataset hand-checks, live `base`/`fine_tuned`/`hosted` comparison, joint Minikube `E11`/`E18–E20`, `E03` conflict PR, human signatures in `docs/contributions.md`, and final `dev -> main` release (`E02`).
