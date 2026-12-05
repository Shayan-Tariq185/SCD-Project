# Idea Generator with Go / No-Go

CS4032 Software Construction and Development project for two students.
Member 1 owns application, workflows, deterministic verdict and delivery.
Member 2 (Mahrukh) owns evidence, models, guardrails, evaluation and PR quality.

Phase 2 accounts, owned persistence, versioned-cache integration adapter and UI
are implemented for human runtime verification. Phase 1 thin Compose/Kubernetes,
ingress and persistence checks passed; PR #5 merged into dev per user.
Partner CI/review and full evidence/model/agent integrations remain pending.
Begin with [current progress](docs/progress/member-1.md),
[Phase 2 runbook](docs/phase-2-runbook.md) and [demo notes](docs/demo/member-1/phase-02.md).

Owned services: React UI; FastAPI gateway, profile, verdict, orchestrator and
ideation. The thin path saves a development profile and returns an explicit
INSUFFICIENT_EVIDENCE transport fixture. Shared Pydantic contracts live in
contracts/models.py; JSON Schema is generated, not separately maintained.
Partner modules remain disabled inventory entries until their handoff exists.

The source requirements are the two PDFs in `reference/` and
`SCD_Member_1_Master_Guide.md`. The assistant must stop at each phase gate.

For a verified empty remote, the initial seed commit contains only this README
and `.gitignore`. All other work enters `dev` through a reviewed `member-1` PR.
