# Member 2 — Phase 1 Demo & Teaching Note

## 1. What this phase adds and why it was needed
Phase 1 creates independent, containerized FastAPI scaffolds for all 8 Member 2 HTTP services (`scouts`, `tools`, `kb`, `analyst`, `validators`, `scorer`, `critic`, `agentops`), 3 job packages (`ingestion`, `finetune`, `evaluation`), and the GitHub Actions CI pipeline (`.github/workflows/ci.yml`). This lets every module build, lint, typecheck, and run contract tests independently before live databases or ML weights are attached.

## 2. Chronological walkthrough (Start → Steps → Final behavior)
1. **Starting situation**: Phase 0 contracts and handoffs were frozen, but `services/` only had Member 1's 6 modules and `.github/workflows/` had no CI workflow.
2. **Service & job scaffolds**: Added `src/main.py`, `Dockerfile`, and `.dockerignore` for all 8 Member 2 services and `__main__.py` + `Dockerfile` for the 3 jobs.
3. **Readiness & fixture labeling**: Configured `/ready` to return `503` when required dependencies (`KB_DATABASE_URL`, `SCORER_MODEL_PATH`, `HOSTED_API_KEY`, downstream `/ready`) are missing, and `200` only when real dependencies exist or `FIXTURE_MODE=true`. All stub responses carry `"fixture": True` / `"SYNTHETIC_FIXTURE"`.
4. **CI workflow**: Added `.github/workflows/ci.yml` with `python-lint-and-types`, `python-tests`, `ui-tests-and-build`, `k8s-manifest-validate`, `docker-build-matrix` (all 17 images + Trivy scan), and `required-ci-gate`.
5. **Final behavior**: Every Member 2 service and job imports cleanly, validates request schemas with Pydantic, and is ready for PR checks.

## 3. Key files and concepts
- [services/scorer/src/main.py](../../../services/scorer/src/main.py): Returns `503` on `/ready` when `SCORER_MODEL_PATH` is missing (never silently falls back to a base model) and `ABSTAINED` on `/score` in Phase 1.
- [services/kb/src/main.py](../../../services/kb/src/main.py): Returns `503` on `/ready` until `KB_DATABASE_URL` and `KB_SNAPSHOT_VERSION` are set.
- [.github/workflows/ci.yml](../../../.github/workflows/ci.yml): Enforces `required-ci-gate` across all 5 check jobs on PRs to `dev` and `main`.
- [tests/unit/test_member2_phase1_scaffolds.py](../../../tests/unit/test_member2_phase1_scaffolds.py): Tests `/health`, `/ready` (503 vs 200), schema validation (422), and job exit codes offline.

## 4. Concrete example: Request through `scorer` in Phase 1
- **Request**: `POST /score` with `{"dimension": "demand_pain", "idea_text": "CLI tool", "rubric_version": "v1"}`.
- **Validation**: `ScoreRequest(WireModel)` rejects unknown fields or invalid `dimension` with HTTP `422` (`INVALID_INPUT`).
- **Response**: `{"fixture": true, "status": "ABSTAINED", "dimension": "demand_pain", "reason": "SYNTHETIC_FIXTURE: fine-tuned model artifact not loaded in Phase 1", "missing": ["fine_tuned_model"], "evidence_ids": []}`.

## 5. Commands, checks, and remaining blockers
- `.\.venv\Scripts\python.exe -m pytest tests/contracts tests/unit -q`
- `.\.venv\Scripts\python.exe -m ruff check .`
- `.\.venv\Scripts\python.exe -m mypy`
- **Remaining**: Push `member-2`, open PR to `dev`, and capture `E04` (green CI run) and `E05` (intentional failing-check PR + fix).

## 6. Key concepts & Viva Q&A
- **Schema validation (`WireModel`)**: Rejects extra/unexpected fields (`extra="forbid"`) and `NaN`/`Inf` at service boundaries.
- **Fixture vs. Live behavior**: Fixture outputs are explicitly tagged `SYNTHETIC_FIXTURE` and never count as real evidence or live model inference.
- **Root Docker build context (`.`)**: Each service's `Dockerfile` builds from the repo root so it can install shared `contracts/` and `scd_shared/` into a non-root (`10001:10001`) slim image.
- **PR checks vs. Delivery**: GitHub Actions validates code, tests, manifests, and image builds on PRs; Jenkins handles deployment to Kubernetes after merge into `dev`.
- **Offline replay**: Keeps unit/CI tests fast, free, and deterministic without calling external APIs or downloading gigabytes of weights on every PR.

**Viva Q&A**:
1. *Why do `/health` and `/ready` exist separately?*  
   `/health` checks if the process is alive (liveness); `/ready` checks if dependencies (DB, model file, downstream services) are actually ready before Kubernetes sends traffic.
2. *Why does `scorer` return `503` on `/ready` if `/models/scorer.gguf` is missing?*  
   To guarantee we never silently serve an untrained base model or broken scorer in production.
3. *Why do all 17 Dockerfiles build with context `.` instead of `services/<name>`?*  
   So each image can install the shared `contracts` and `scd_shared` packages from the root `pyproject.toml` without duplicating schemas.
4. *Why does `required-ci-gate` use `if: always()`?*  
   So if any upstream job fails or is cancelled, the aggregate gate explicitly fails instead of being skipped and looking green.
5. *Why does CI run offline with fixtures?*  
   So PR checks stay deterministic, fast, and free without burning hosted API quota or downloading multi-GB weights on every commit.

## 7. Spoken explanation (60–90s)
"In Phase 1, I built the independent FastAPI scaffolds and non-root multi-stage Dockerfiles for all eight Member 2 services and three job packages, all sharing Member 1's `contracts` and `scd_shared` runtime. Every service implements `/health` and dependency-aware `/ready` probes—for example, `kb` and `scorer` report 503 unready when their database or model artifact is missing rather than faking readiness. I also created `.github/workflows/ci.yml` covering Python lint/types, pytest, UI tests/build, Kubernetes manifest validation, a 17-image Docker build and Trivy scan matrix, and an aggregate `required-ci-gate`."

## 8. Screenshots captured
- Pending PR to `dev` (`E04` green CI run, `E05` failing-check + fix).

## 9. Ownership & AI usage record
- **Member 2 (Mahrukh)**: Owns all 8 service scaffolds, 3 job packages, and `.github/workflows/ci.yml`.
- **AI usage**: Assistant generated service scaffolds, Dockerfiles, CI workflow, and unit tests; human runs local checks, Docker builds, and GitHub PR verification.
