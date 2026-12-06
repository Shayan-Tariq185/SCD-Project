# Member 2 — Phase 1 Checklist

Phase: **1 — Independent service scaffolds, CI and contract fixtures**  
Overall Status: `AWAITING_USER_VERIFICATION`

| Requirement | Owning File(s) | Verification Method | Actual Result / Evidence Path | Status |
|---|---|---|---|---|
| 8 FastAPI service scaffolds (`scouts`, `tools`, `kb`, `analyst`, `validators`, `scorer`, `critic`, `agentops`) | `services/*/src/main.py` | `pytest tests/unit/test_member2_phase1_scaffolds.py` | Implemented `/health`, dependency-aware `/ready`, and fixture-tagged endpoints | `AWAITING_USER_VERIFICATION` |
| Non-root multi-stage Dockerfiles for all 8 services + 3 jobs | `services/*/Dockerfile`, `jobs/*/Dockerfile` | CI `docker-build-matrix` & local `docker build` | Written using root build context, UID `10001:10001`, `.dockerignore` | `AWAITING_USER_VERIFICATION` |
| 3 job package scaffolds (`ingestion`, `finetune`, `evaluation`) | `jobs/*/__main__.py`, `jobs/finetune/requirements-colab.txt` | `pytest` job CLI checks | Implemented bounded CLI flags & exit codes | `AWAITING_USER_VERIFICATION` |
| GitHub Actions PR workflow targeting `[dev, main]` | `.github/workflows/ci.yml` | Open PR `member-2 -> dev` (capture `E04`, `E05`) | Lint/types, pytest, UI tests/build, k8s kustomize, 17-image matrix + Trivy, `required-ci-gate` | `AWAITING_USER_VERIFICATION` |
| Phase 1 demo & teaching note | `docs/demo/member-2/phase-01.md` | File inspection | Written with schemas, fixture vs live, container context, and viva Q&As | `VERIFIED_AWAITING_APPROVAL` |
