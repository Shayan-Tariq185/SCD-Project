# Idea Generator with Go / No-Go

CS4032 Software Construction and Development project for two students.
Member 1 owns application, workflows, deterministic verdict and delivery.
Member 2 (Mahrukh) owns evidence, models, guardrails, evaluation and PR quality.

Phase 3 deterministic verdict engine and calibration tooling are prepared.
88 offline backend tests and final human Linux mypy49 source files pass; new
container HTTP/ConfigMap checks are pending. Phase2 accounts/persistence and
thin Compose/Kubernetes checks passed; PR7 merged into dev per user.
Partner CI/review/live producers and real joint evaluations remain pending.
Begin with [current progress](docs/progress/member-1.md),
[Phase3 runbook](docs/phase-3-runbook.md) and [demo](docs/demo/member-1/phase-03.md).

Owned services: React UI; FastAPI gateway, profile, verdict, orchestrator and
ideation. The thin path saves a development profile and returns an explicit
INSUFFICIENT_EVIDENCE transport fixture. Shared Pydantic contracts live in
contracts/models.py; JSON Schema is generated, not separately maintained.
Partner modules remain disabled inventory entries until their handoff exists.

The source requirements are the two PDFs in `reference/` and
`SCD_Member_1_Master_Guide.md`. The assistant must stop at each phase gate.

For a verified empty remote, the initial seed commit contains only this README
and `.gitignore`. All other work enters `dev` through a reviewed `member-1` PR.

## Phase4 owned workflow checkpoint

M3 durable state/budgets/receipts, bounded M8 debate and interactive workflow UI
are implemented locally. Compose/Minikube explicitly use labelled synthetic
replay; live partner/model/evidence/trace acceptance remains pending. Offline107
backend/19UI tests, lint, UI build and human Linux mypy56 pass. Human app runtime
checks are next. See [Phase4 runbook](docs/phase-4-runbook.md),
[demo](docs/demo/member-1/phase-04.md) and [handoff](docs/handoffs/member-1-phase-04.md).
No Phase5 work is authorized.

## Phase5 platform preparation

Phase5 is IN_PROGRESS. Jenkins controller/agent setup, scoped RBAC, delivery and
rollback gates, full inventory/partner contract, real SSE/resource/network
diagnostics and nightly comparison are prepared. Actual CI setup/builds/registry,
measurements and full partner integration remain pending. Start with the
[human runbook](docs/phase-5-runbook.md); do not run all commands at once.
