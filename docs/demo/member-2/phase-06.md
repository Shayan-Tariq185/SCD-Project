# Member 2 — Phase 6 Demo & Teaching Note

## 1. What this phase adds and why it was needed
Phase 6 completes the automated CI PR gates (`behavior-and-retrieval-gate`), adds the deterministic NetworkPolicy probe (`scd_shared/netcheck.py`) for `E11`, provides `scripts/check-hosted.ps1` for M5 hosted verification, and establishes `docs/conflict-demo.md` for the controlled merge-conflict exercise (`E03`).

## 2. Key files
- [.github/workflows/ci.yml](../../../.github/workflows/ci.yml)
- [scd_shared/netcheck.py](../../../scd_shared/netcheck.py)
- [scripts/check-hosted.ps1](../../../scripts/check-hosted.ps1)
- [docs/conflict-demo.md](../../conflict-demo.md)

## 3. Commands & pending human verification
- Offline checks: `.\.venv\Scripts\python.exe -m pytest tests/contracts tests/unit -q`
- E11 NetworkPolicy test (human-run on Minikube): run `python -m scd_shared.netcheck --url https://api.github.com --timeout 5` inside `deploy/orchestrator` (blocked) and `deploy/tools` (allowed).
- E03/E04/E05: Open PRs to `dev` to capture green CI, one harmless failing check + fix, and the `docs/conflict-demo.md` merge resolution.
