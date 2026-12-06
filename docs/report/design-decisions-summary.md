# Three short design decision records

These summarize implemented choices using Guide Section 11.1. They do not forge team acceptance or replace the six detailed ADRs in docs/decisions/.

## Record A - Deterministic decisions

**Status:** Implemented in M11; human batch acceptance is not recorded as a signature.

**Context:** Model responses can be inconsistent and cannot safely own hard gates, thresholds or resource constraints.

**Options:** Let an LLM choose the verdict; implement only a weighted score; use ordered deterministic gates plus tested scoring.

**Decision:** Use fixed Python gates, exact Fraction arithmetic, versioned goal presets, confidence, sensitivity and bounded what-if.

**Why:** Boundary cases and the 70.5 worked example are reproducible. Missing facts cause explicit abstention instead of fabricated zeros.

**Cost:** More contracts and tests; exact rules still require independent human calibration and do not prove model accuracy.

**AI use:** AI drafted implementation and tests. Humans executed runtime checks; no human labels or accepted-design signature invented.

**References:** docs/decisions/001-verdict.md and 005-verdict-engine.md; services/verdict/src/engine.py.

## Record B - Shared contracts, separate data ownership

**Status:** Shared contracts and separate migration histories implemented; full runtime isolation needs acceptance evidence.

**Context:** Two members build many independently deployable modules; copied schemas and competing migrations drift.

**Options:** Duplicate JSON structures; one monolithic shared database writer; packaged typed contracts with separate app/knowledge owners.

**Decision:** Keep Pydantic records and generated JSON Schema in contracts/. Separate application and KB migration histories, credentials and APIs.

**Why:** Contract validation catches incompatible payloads while clear ownership prevents two modules from changing the same tables.

**Cost:** Interface coordination, schema versioning and explicit integration tests. File presence alone does not prove least-privilege runtime isolation.

**AI use:** AI drafted contracts and integration checks; partner acceptance is not inferred from a merge or a generated schema.

**References:** docs/decisions/002-contracts.md; contracts/; services/profile/migrations/; services/kb/migrations/.

## Record C - Durable workflow and budget reservations

**Status:** Persisted workflow/replay implemented and exercised in owned Compose/Kubernetes smoke; full live call accounting remains separately scoped.

**Context:** Parallel validators, approvals and restarts can lose progress or spend the same resource allowance twice.

**Options:** In-memory task state and optimistic cost estimates; sequential one-shot requests; durable state transitions and atomic reservation/settlement.

**Decision:** Persist runs, revisions and event cursors. Reserve before dispatch, claim once, settle known usage and wait for explicit approval before exceeding caps.

**Why:** Observed replay restart tests retain pending state, resume approvals and preserve idempotency; SSE can reconnect using a sequence cursor.

**Cost:** More state, reconciliation paths and concurrency tests. Unknown external outcomes must not be silently refunded or retried.

**AI use:** AI drafted state machine, tests and explanatory notes. Humans ran the deployment checks; replay usage remains labelled synthetic.

**References:** docs/decisions/006-persisted-workflows.md; services/orchestrator/; phase-04-workflow-*.json.
