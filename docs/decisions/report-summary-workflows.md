# Record C - Durable workflow and budget reservations

Submission summary of the detailed ADRs; human acceptance is not fabricated.

**Status:** Persisted workflow/replay implemented and exercised in owned Compose/Kubernetes smoke; full live call accounting remains separately scoped.

**Context:** Parallel validators, approvals and restarts can lose progress or spend the same resource allowance twice.

**Options:** In-memory task state and optimistic cost estimates; sequential one-shot requests; durable state transitions and atomic reservation/settlement.

**Decision:** Persist runs, revisions and event cursors. Reserve before dispatch, claim once, settle known usage and wait for explicit approval before exceeding caps.

**Why:** Observed replay restart tests retain pending state, resume approvals and preserve idempotency; SSE can reconnect using a sequence cursor.

**Cost:** More state, reconciliation paths and concurrency tests. Unknown external outcomes must not be silently refunded or retried.

**AI use:** AI drafted state machine, tests and explanatory notes. Humans ran the deployment checks; replay usage remains labelled synthetic.

**References:** docs/decisions/006-persisted-workflows.md; services/orchestrator/; phase-04-workflow-*.json.
