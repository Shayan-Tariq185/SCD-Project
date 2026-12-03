# ADR 002: One shared contract and separate data ownership

Status: IN_PROGRESS (proposed).
Context: Independently copied schemas and shared migrations would drift.
Options: duplicate schemas; shared package with separate schema/credential ownership.
Decision: JSON Schema skeleton `contracts/schema.json`, draft 2020-12, version
`0.1.0-draft`. Phase 1 adds the packaged Pydantic implementation and validation
tests without duplicate sources of truth. Reviewed contract changes are versioned.
No interface is team-accepted until Mahrukh acknowledges the handoff.

M2 owns durable application state; M6/M7 own knowledge records. Separate Alembic
histories/DB roles. M13 full trace storage and M2 trace index cooperate through
documented APIs. SSE event sequence is monotonic per run and replayable by cursor.
M3 owns atomic budget reservation, M5 enforces allowances before external work.
Error payloads distinguish malformed input, abstention and unavailable dependency.

Cost: additional coordination/review; no claim of implemented database isolation.
Verification: partner review now, contract tests/isolation tests in Phases 1/2/4.
AI drafted; no human signature or measured numbers supplied.

