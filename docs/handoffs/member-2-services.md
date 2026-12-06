# Member 2 Service & Job Handoff

Owner: Member 2 (Mahrukh Masroor)  
Status: `AWAITING_USER_VERIFICATION` (Phase 0 design freeze; no Member 2 services built yet)  
Contract reference: [member-1-contracts.md](member-1-contracts.md), [contracts/models.py](../../contracts/models.py), [contracts/workflows.py](../../contracts/workflows.py), [module-inventory.md](../module-inventory.md)

## 1. Contract Review & Frozen Semantics

Reviewed `contracts/models.py`, `contracts/workflows.py`, `contracts/schema.json`, and `docs/handoffs/member-1-contracts.md` (`0.1.0-draft`):

- **Card & Evidence IDs**:
  - Stable `card_id` format by platform: `hn_<item_id>`, `gh_<repo_id>`, `se_<site>_<question_id>`.
  - `evidence_id` format: `f"{card_id}#{chunk_id}"` (enforced by `Evidence.consistent_identity`).
- **Independent Provenance Groups**:
  - `provenance_group` identifies the underlying source/announcement/problem thread. Multiple chunks from one card share one `card_id` and `provenance_group`; identical cross-posts share one `provenance_group` even across platforms.
- **Abstention & Missing Scores**:
  - Missing or unsupported dimension scores return `Abstention(status="ABSTAINED", ...)`—never `0` or `null` coerced to `0`.
- **Six-Dimension Mapping (4 parallel M9 agents)**:
  - `demand` → `demand_pain`
  - `competition` → `competition`, `differentiation`
  - `feasibility` → `feasibility`, `learning`
  - `risk` → `risk`
  - Enforced by `AgentReply.dimensions_match` in `contracts/workflows.py`.

## 2. Owned Services & Jobs Inventory

All custom images build from repository root (`.`), install shared `contracts` and `scd_shared` at build time, run as non-root UID, and expose `/health` and `/ready` (long-running HTTP services only).

| Module | Name | Build Context / Dockerfile | Port | Primary Endpoints | Dependencies | External Egress |
|---|---|---|---|---|---|---|
| M4 | `scouts` | `.` / `services/scouts/Dockerfile` | 8000 | `POST /scout`, `GET /health`, `GET /ready` | `tools` (M5), `ingest` / Postgres KB | **None** (routes via M5) |
| M5 | `tools` | `.` / `services/tools/Dockerfile` | 8000 | `POST /fetch`, `POST /llm`, `GET /health`, `GET /ready` | Redis (rate/cache), Postgres | **HTTPS 443 only** to allowlisted APIs + `HOSTED_MODEL_ID` |
| M6 | `kb` | `.` / `services/kb/Dockerfile` | 8000 | `POST /search`, `GET /cards/{id}`, `GET /health`, `GET /ready` | Postgres (`pgvector`, `kb` schema), preloaded embedder/reranker | **None** |
| M6i | `ingest` | `.` / `jobs/ingestion/Dockerfile` | none (Job/CronJob) | CLI entrypoint (`python -m jobs.ingestion`) | `tools` (M5), Postgres (`kb` schema), Redis | **None** (routes via M5) |
| M7 | `analyst` | `.` / `services/analyst/Dockerfile` | 8000 | `POST /analyze`, `GET /niches`, `GET /niches/{id}/trends`, `GET /health`, `GET /ready` | `kb` (M6), Postgres (`kb` schema) | **None** |
| M9 | `validators` | `.` / `services/validators/Dockerfile` | 8000 | `POST /validate`, `GET /health`, `GET /ready` | `kb` (M6), `scorer` (M10), `agentops` (M13) | **None** |
| M10 | `scorer` | `.` / `services/scorer/Dockerfile` | 8000 | `POST /score`, `GET /health`, `GET /ready` | Model PVC (`/models`), `tools` (M5 hosted fallback) | **None** |
| M10t | `finetune` | `.` / `jobs/finetune/Dockerfile` | none (Colab / Job) | `validate_data`, `train`, `merge`, `export` | Colab GPU (training), `data/finetune/` | Build/Colab only |
| M12 | `critic` | `.` / `services/critic/Dockerfile` | 8000 | `POST /check`, `GET /health`, `GET /ready` | `kb` (M6), `tools` (M5 bounded check) | **None** |
| M13 | `agentops` | `.` / `services/agentops/Dockerfile` | 8000 | `POST /trace`, `GET /runs/{id}/trace`, `POST /replay`, `GET /metrics`, `GET /drift`, `GET /health`, `GET /ready` | Trace PVC (`/traces`), Postgres (`app`/`kb` read) | **None** |
| Eval | `evaluate` | `.` / `jobs/evaluation/Dockerfile` | none (Job/CronJob) | CLI (`retrieval`, `behavior`, `verdict`, `model-import`) | `kb`, `scorer`, `verdict`, `agentops`, Postgres | Model import job only |

## 3. Initial Resource, Volume & Timeout Estimates (Unmeasured)

> [!NOTE]
> All CPU/RAM values below are **initial Phase 0 estimates** for 16 GB laptop Minikube (`4 CPU / 8 GB`). They will be replaced by actual `kubectl top` and load measurements in Phases 2–5.

| Service / Job | CPU Request / Limit | Memory Request / Limit | Volumes / Mounts | Timeouts |
|---|---|---|---|---|
| `scouts` | 50m / 250m | 128Mi / 256Mi | none | 30s per scout batch |
| `tools` | 50m / 250m | 128Mi / 256Mi | Secret: `hosted-api-key` | 5s connect / 30s total |
| `kb` | 150m / 500m | 384Mi / 768Mi | `kb-models-pvc` (embedder/reranker) | 30s search |
| `analyst` | 100m / 300m | 192Mi / 384Mi | none | 30s |
| `validators` | 100m / 300m | 192Mi / 384Mi | none | 120s (4 parallel agents) |
| `scorer` | 500m / 1500m | 1536Mi / 2560Mi | `model-pvc` (`/models`, RO) | 120s queued CPU inference |
| `critic` | 50m / 250m | 128Mi / 256Mi | none | 30s |
| `agentops` | 50m / 250m | 128Mi / 384Mi | `traces-pvc` (`/traces`, RW) | 15s |
| `ingest` / `evaluate` | 100m / 500m | 256Mi / 768Mi | `eval-artifacts-pvc` | 600s job deadline |

## 4. Database Ownership Boundary

- **Member 1 (`services/profile` app Alembic)**: `users`, `profiles`, `ideas`, `idea_versions`, `runs`, `run_events`, `approvals`, `verdicts`, `dimension_scores`, `traces_index`, `conversations`.
- **Member 2 (`services/kb` knowledge Alembic)**: `cards`, `source_provenance`, `chunks` (with `pgvector` embedding + `tsvector` FTS), `niches`, `niche_stats` (monthly), `ingestion_runs`.
- Separate Alembic version tables (`alembic_version_app` vs `alembic_version_kb`) prevent migration collisions.
