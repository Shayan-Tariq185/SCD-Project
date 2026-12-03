# Idea Generator with Go / No-Go

CS4032 Software Construction and Development project for two students.
Member 1 owns application, workflows, deterministic verdict and delivery.
Member 2 (Mahrukh) owns evidence, models, guardrails, evaluation and PR quality.

Phase1 scaffold is implemented with passing offline checks. Real image builds,
Compose/Postgres/Redis and Kubernetes acceptance are pending human execution;
no full working validator/model/pipeline/deployment is claimed.
Begin with [current progress](docs/progress/member-1.md),
[Phase1 runbook](docs/phase-1-runbook.md) and [demo notes](docs/demo/member-1/phase-01.md).

Owned services: React UI; FastAPI gateway, profile, verdict, orchestrator and
ideation. The thin path saves a development profile and returns an explicit
INSUFFICIENT_EVIDENCE transport fixture. Shared Pydantic contracts live in
contracts/models.py; JSON Schema is generated, not separately maintained.
Partner modules remain disabled inventory entries until their handoff exists.

The source requirements are the two PDFs in `reference/` and
`SCD_Member_1_Master_Guide.md`. The assistant must stop at each phase gate.

For a verified empty remote, the initial seed commit contains only this README
and `.gitignore`. All other work enters `dev` through a reviewed `member-1` PR.
