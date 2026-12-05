# ADR006: Durable workflow ledger and explicit replay boundary

Status: implemented locally2026-12-05; proposed live partner protocol awaiting acceptance.

M3 owns app-schema workflow state and budget ledger. A PostgreSQL run row lock
serializes state/mutation/batch-reservation transactions. No network I/O occurs
inside those transactions. Expected versions and owner-scoped idempotency keys
reject stale or conflicting actions. Atomic publication checks current profile
and idea rows, writes immutable snapshots and result references together.

Reserve all concurrent allowances before dispatch. M5 claims a scoped capability
once and settles actual usage. Capabilities are hashed, expire before unclaimed
dispatch and never enter public objects/traces. Unknown spending stays held;
claimed operations cannot be blindly refunded or retried. Dollars remain zero.
Worker leases prevent duplicate workers; durable checkpoints reuse settled output.
Automatic recovery of lost remote output is deliberately not claimed without a
partner reconciliation protocol. A hard crash may require lease expiry/manual
investigation; the UI keeps the honest state.

Live is the code default and requires a fine-tuned capability/artifact declaration.
Compose/Minikube explicitly choose labelled replay to verify owned behavior while
partner endpoints are unavailable. Replay never silently substitutes for live.
Four typed agents feed M11; M8 uses separate role HTTP calls and bounded cited
debate. Challenge reuses original scores with cumulative unique supported
objections. A revised scope is actually rescored before a new idea version.

Durable component reuse is owner/version/dependency-scoped and expires in300s;
operational cache events explain reuse. SSE sequences and a transactional trace
outbox retain correlation without storing hidden reasoning or private prompts.
M13 deduplicates delivery IDs. Existing draft APIs remain compatible alongside
new /workflows execution APIs. Additional module deployment/CI and real U1-U10
remain later observed gates; separate artifacts do not prove integration alone.
