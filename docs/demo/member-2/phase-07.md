# Member 2 — Phase 7 Demo & Teaching Note

## 1. What this phase adds and why it was needed
Phase 7 consolidates Member 2's report sections (`docs/report/member-2-sections.md`), the joint 5–8 minute demo script and 16 viva Q&As (`docs/demo/member-2/demo-cheatsheet.md`), and the read-only submission audit (`scripts/audit-submission.ps1`).

## 2. Reproducibility & honest limitations
- All offline unit/contract tests, lint, type checks, rubric coverage, critic poison checks, M9 parallel validation, and M13 trace/replay/metrics/drift run deterministically offline via `pytest`.
- Live 1,500-card ingestion, Colab QLoRA training (`E23`), live model comparison (`E22`), and Kubernetes Calico `E11`/Jenkins runs remain human-executed steps whose measured numbers must be pasted into `docs/report/member-2-sections.md` after execution.

## 3. Final audit command
```powershell
.\scripts\audit-submission.ps1
```
