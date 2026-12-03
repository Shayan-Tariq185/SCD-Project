# Phase 0 architecture

Status: IN_PROGRESS. Contract draft `0.1.0-draft`; Mahrukh's review is pending.
Read the [inventory](module-inventory.md), [handoff](handoffs/member-1-contracts.md)
and [requirements matrix](requirements-matrix.md) together.

## Product in plain English

Discover: save a profile, ask for ideas, inspect real products and problems,
debate promising gaps for at most three rounds, validate surviving ideas and
return a ranked list with evidence and verdicts.

Validate: submit an idea, answer useful questions, retrieve supporting records,
calculate features, collect six scores from four agents, check their claims,
then let fixed Python rules calculate the verdict. Missing evidence causes an
explanation of what is missing. It does not cause a guessed score.

```mermaid
flowchart TD
  Browser --> UI[UI M1]
  UI -->|relative /api| Gateway[Gateway M1]
  Gateway --> Profile[Profile and persistence M2]
  Gateway --> Orchestrator[M3 persisted workflow]
  Orchestrator --> KB[M6 hybrid search and reranking]
  Orchestrator --> Scouts[M4 scouts]
  Scouts --> Tools[M5 controlled external access]
  Tools --> Public[Approved public APIs and hosted model]
  Orchestrator --> Analyst[M7 trends and gaps]
  Orchestrator --> Ideation[M8 bounded debate]
  Orchestrator --> Validators[M9 four agents]
  Validators --> Scorer[M10 fine-tuned scorer]
  Scorer -->|hosted fallback through M5| Tools
  Orchestrator --> Critic[M12 evidence checks]
  Orchestrator --> Verdict[M11 deterministic engine]
  Orchestrator --> AgentOps[M13 traces and metrics]
  Profile --> PG[(Postgres app schema)]
  KB --> KPG[(Postgres knowledge schema and pgvector)]
  Profile --> Redis[(Redis TTL cache)]
```

The figure is a plan, not evidence of deployed services. All agents/services emit
sanitized traces to M13, including failures. M14 supplies delivery and cluster
controls. Ingestion and training are separate jobs; they are not hidden in KB
or scorer startup. Full deployment inventory is in `module-inventory.md`.

## Planned request, with explicitly hypothetical inputs

Input: a portfolio student knows Python/React, has 10 hours per person per week,
four weeks, and two members. Capacity is 80 person-hours. They propose a small
coursework deadline planner. Gateway authenticates them and passes the request
to M3, which saves a run via M2 and emits SSE progress events. M3 asks only for
missing facts that affect the decision, then calls M6 with date/source/niche
filters. If necessary M4 requests new public records through M5; M6i cleans,
deduplicates, chunks and indexes them before they become retrievable.

M7 calculates trend/gap features. M9 runs Demand/Pain, Competition/Differentiation,
Feasibility/Learning and Risk agents concurrently. M10 supplies structured scores;
invalid JSON retries once, then uses a hosted fallback through M5. A CPU scorer
may serialize inference even though the four workflow tasks are concurrent.
M12 removes or flags claims without support; M8 can supply supported objections.
M11 applies ordered gates, confidence and weighted rules, then all 14 sensitivity
scenarios and bounded what-if search. M2 saves an immutable result/version; M13
stores trace/usage. Gateway streams the card back. For a Discover request, M7/M8
first produce evidence-backed candidates, and each survivor takes this same route.

Example output if only two independent provenance groups were retrieved:
`INSUFFICIENT_EVIDENCE`, reason `Need at least 3 independent sources across 2 platforms`.
No real cards or model scores exist yet. The numeric worked example in the PDF
will be an engine test in Phase 3, not a live Phase 0 result.

## Boundaries and planned stack

Python 3.12, FastAPI/Pydantic, SQLAlchemy/Alembic; TypeScript React/Vite;
Postgres/pgvector and Redis; validated HTTP JSON and SSE. Pin exact compatible
dependencies and model revisions after actual smoke checks in the relevant phases.
Do not invent lockfiles from untested version guesses. Shared schemas live once
under `contracts/` and become a versioned local package in Phase 1.

Use lexical full-text and vector retrieval, RRF fusion, then a separate reranker.
A small local cross-encoder is the initial candidate; CPU/RAM and retrieval
quality decide acceptance. RRF alone is not the second-stage reranker.

UI reverse-proxies `/api` to gateway; runtime configuration sets the upstream.
Only M5 has runtime internet egress. Calico enforces default-deny, DNS and explicit
internal flows. M5 applies domain/operation allowlists, redirect/resolved-IP
checks, payload limits, throttles and injection defenses. A NetworkPolicy alone
cannot filter domain names. Retrieved text is untrusted data.

One Postgres instance may hold separate app and knowledge schemas with distinct
credentials and Alembic histories. Redis is disposable cache, never the authority
for runs, approvals or users. Trace/model artifacts use volumes. Imported model
absence must fail scorer readiness. Every service has `/health` and `/ready`;
Jobs use completion/backoff instead of HTTP probes.

Budget reservations are atomic and durable before dispatch, shared with M5.
Versioned cache keys include owner/profile/idea/rubric/config/model/evidence.
User ownership is enforced for every run, approval, history and trace view.
Timeouts, retries and debate rounds are bounded. Interfaces are described in the
handoff; no network server is implemented in this phase.

