# Member 1 contract handoff

Version: `0.1.0-draft`, 2026-12-03. Status: AWAITING_USER_VERIFICATION.
Author: AI-assisted Member 1 workspace; human/partner review not claimed.
Commit/PR: none. Mahrukh acknowledgment: PENDING. Do not change integration
interfaces until she agrees. Review [schema](../../contracts/schema.json),
[inventory](../module-inventory.md), [ADRs](../decisions/001-verdict.md).

## Public gateway capabilities

Browser uses `/api` prefix; tables below are gateway paths after removing prefix.
All except register/login require a session. User/run/idea/approval ownership is
checked server-side, never trusted from a submitted `user_id`.

| Method/path | Request -> response | Data/operation owner |
|---|---|---|
| POST /auth/register, /auth/login | credentials -> authenticated session | M1 gateway / M2 profile |
| GET, PUT /profile | profile patch/version -> stored Profile | M2 |
| POST /discover, /validate | idea/niche + profile version + caps + idempotency key -> run_id/state | M3 via M2 |
| GET /runs/{id} | owned run -> state/result/error | M3/M2 |
| GET /runs/{id}/events | Last-Event-ID cursor -> SSE Event sequence | M3 |
| POST /runs/{id}/answer | question_id/run_version/answer -> resumed run | M3 |
| POST /runs/{id}/approve | approval_id/run_version/decision -> resumed or cancelled run | M3 |
| POST /ideas/{id}/challenge | version/claim_id/objection/idempotency -> run | M8/M12/M11 via M3 |
| POST /ideas/{id}/whatif | base version/action/idempotency -> new run/version | M11/M3/M2 |
| GET /ideas, /ideas/{id}/versions, /compare | owned ids -> history/six-dimension comparison | M2 |
| GET /metrics, /dashboard | authorized aggregate -> sanitized metrics | M13 via gateway |

## Internal capabilities (proposed additions documented)

All internal services expose health/ready except jobs. Service identity and user
context are authenticated/validated; browser cannot bypass gateway.

| Service | Operations | Request -> output |
|---|---|---|
| profile | POST /users, /sessions; GET/PUT /profiles/{user_id}; POST/GET /runs; PUT /runs/{id}; POST /ideas/{id}/versions; GET /ideas; POST /trace-index | owned persistence operations with expected version -> saved records; app migrations M1 |
| orchestrator | POST /runs; GET /runs/{id}, /runs/{id}/events; POST /runs/{id}/answer, /approve, /cancel; POST /budget/reserve, /settle, /release | workflow or allowance -> durable state/Reservation |
| scouts | POST /scout | bounded sources/query/cursor -> job id/counts/status, through M5 only |
| tools | POST /fetch | approved connector operation/params + reservation -> sanitized source records/provenance/usage |
| tools | POST /llm | approved provider/model/task/messages/schema + reservation -> structured candidate/usage; key stays in M5 |
| kb | POST /search | query/filters/top_k/snapshot -> ranked Evidence/features/snapshot version |
| analyst | POST /analyze; GET /niches, /niches/{id}/trends | profile/query/snapshot -> niches/monthly trends/gaps |
| ideation | POST /generate, /object | profile/gaps/evidence/max_rounds<=3 -> cited ideas/objections |
| validators | POST /validate | idea/profile/evidence/features/versions -> six scored-or-abstained dimension results |
| scorer | POST /score | rubric/idea/evidence/dimension/model -> DimensionScore or Abstention |
| verdict | POST /verdict, /whatif | profile/gate facts/six scores/config -> Verdict/scenarios; no LLM |
| critic | POST /check | claims + quoted evidence -> supported/unsupported and accepted unique objections |
| agentops | POST /trace; GET /runs/{id}/trace; POST /replay; GET /metrics, /drift | sanitized Trace/owned run -> records/replay-tagged results/metrics |

These are interface skeletons, not running endpoints. Mahrukh must return runnable
examples, contract tests, image commands, artifact checksums and measured resource
specifications in her handoff. Any endpoint refinement needs reviewed change.

## Frozen proposal for data semantics

- Profile hours are per member per week; all efforts are total person-hours.
  Profile version increases on edit; old versions stay attached to old verdicts.
- Six dimensions/order and four-agent mapping follow ADR 001. Missing score uses
  Abstention with dimension, reason and missing facts; never null coerced to zero.
- Evidence ID is `card_id#chunk_id`. Provenance group identifies a common underlying
  source/announcement; identical cross-posts are one independent source even on
  several platforms. Multiple chunks are one card source. Count only relevant,
  valid supporting evidence, not KB size. Preserve record type/license/attribution.
- All payloads carry schema version; runs/results store profile/idea/model/prompt/
  rubric/config/engine/evidence-snapshot versions. IDs stay stable across reingestion.
- Canonical errors: schema_version/request_id/run_id, code, safe message, retryable,
  bounded details. 401 auth, 403 ownership, 404 missing, 409 stale/idempotency conflict,
  422 invalid input, 429 rate/quota, 503 dependency unavailable, 504 timeout.
  An evidence-based abstention is a successful domain result, not HTTP 500.
- Caller supplies X-Request-ID or gateway creates one; run_id joins events/traces.
  Mutating requests carry Idempotency-Key bound to actor+operation+payload digest;
  same key/body returns same result, different body is 409. Persist keys with runs.
- Timeout proposal: internal metadata 5s, search/critic 30s, queued scorer 120s,
  external M5 connect 5s/total 30s, workflow deadline 10min. At most one transient
  retry using the same operation ID; scoring schema retry once then hosted fallback.
  No retry of invalid/unauthorized mutations. Retry/backoff consumes budget and trace.
  Values require measurement and review; a caller timeout must not double-charge.

## Budget/approval protocol

Caps track requests, tokens, pages, steps and estimated dollars even at $0 billed.
M3 transaction compares spent + outstanding reservations + proposed upper bound
against every cap, then records a unique Reservation before dispatch. M5 checks
run/owner/operation, allowance/version and atomically claims it once. Retries reuse
the operation ID. On completion settle actual usage once and release unused
allowance; uncertain timeouts stay reserved until reconciled, never blindly freed.
M5 stops streaming/generation/fetch at its allowance so actual usage cannot silently
exceed the upper bound. This requires M3/M5 integration tests in Phase 4.

If not enough allowance, persist WAITING_APPROVAL with approval_id, run_version,
estimated quota/cost, proposed caps and expiry. Emit an event before any expensive
call. Only owner can accept once; stale/duplicate/mismatched approvals cannot run
work again. Decline cancels that proposed step and returns a clear outcome. Durable
reservation and event writes survive restarts; Redis is not authority.

## SSE and state

CREATED -> CLARIFYING -> RETRIEVING -> SCORING -> CRITIQUING -> DECIDING -> COMPLETED;
WAITING_APPROVAL pauses before dispatch. FAILED/CANCELLED are terminal. Actual
transition implementation waits for Phase 4. Event schema has version, run_id,
sequence, type, state, timestamp, safe payload. Event `id` is run_id:sequence;
Last-Event-ID resumes after that sequence, preserving order and avoiding UI duplicates.
Expired cursor returns a resync instruction. Never stream private prompts or secrets.
Event types include state, agent_started, tool_call, usage, approval_required,
clarification_required, result, error and heartbeat.

## Review receipt (humans fill)

Member 1 reports Mahrukh agreed to the explained contract semantics and evaluation
plan (2026-12-03). This records reported verbal agreement, not a fabricated GitHub
approval or proof of field-by-field schema review. No requested changes reported.
Agreed exact schema commit: not supplied; draft remains 0.1.0-draft.
Hosted/GPU outputs: PENDING. Member 2 service/image/data handoff: PENDING.
No partner acknowledgment, review, merge or signature is inferred from file creation.

