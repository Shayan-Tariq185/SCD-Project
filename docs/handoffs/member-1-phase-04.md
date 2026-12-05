# Phase4 Member1 handoff

Status2026-12-05: owned local implementation checked; human app runtime and real
partner integration pending. PR9 merge supplied; Phase4 authorized explicitly.
Existing0.1.0-draft records remain. New protocol: **m1-workflow-v1**; proposed
partner adapters require acknowledgement before live integration. No partner
endpoint compatibility is assumed. No training, download or hosted call run here.

## Ownership and public routes

M3 owns scd_app.wf_runs/events/reservations/mutations/trace_outbox via app revision
0003_workflows. The profile service runs the app migration image. Partner knowledge
and trace-search migrations stay separate. Shared auth/profile/idea records belong
to the Member1 application. Run snapshots are owner-filtered; mutations check
session, CSRF, origin, expected_version and Idempotency-Key(8..128characters).

| Gateway route below /api | M3 route | Purpose |
|---|---|---|
| POST /workflows | POST /runs | Validate saved idea/current profile or a new title/description |
| POST /discover | POST /discover | Cited proposals, debate, validation and ranking |
| GET /workflows | GET /runs | Latest100owned runs |
| GET /workflows/{id} | GET /runs/{id} | Current state, budgets, checkpoints/results |
| POST .../{id}/answer | .../answer | expected_version, question_id, answer |
| POST .../{id}/approval | .../approval | expected_version, approval_id, approved/declined |
| POST .../{id}/cancel | .../cancel | Stop new dispatch |
| POST .../{id}/challenge | .../challenge | New run from original score baseline and cumulative supported objections |
| POST .../{id}/whatif | .../whatif | Concrete revised scope -> rescore -> immutable next version |
| GET .../{id}/events | .../events | SSE with Last-Event-ID runid:sequence |

Legacy /api/runs remains Phase2 draft storage; do not silently route it to execution.
Revision body: expected_version of completed source run, source_run_id, text,
optional caps. New validation body examples:

```json
{"profile_version":1,"title":"Deadline planner","description":"Manual deadlines and completion tracking only","customer":"Students","caps":{"requests":24,"tokens":20000,"pages":20,"steps":60,"cost_usd":0}}
```

Saved idea variant: profile_version, idea_id, idea_version, customer. Discover:
profile_version, query, customer, debate_rounds(1..3). seed_run_id explicitly opts
into owner-isolated reuse within300seconds. Keys include relevant profile inputs,
idea content, snapshot, rubric, prompt, actual model, engine/config and mode.
Profile-capacity edits rerun feasibility+learning and critic/M11, preserving other
unchanged outputs; scope/snapshot changes invalidate more. SSE checks ownership,
validates cursor/run identity, sends increasing IDs, replays bounded pages and
rechecks session on reconnect. Only operational summaries/usage are streamed.

## Proposed partner protocol

Fixed internal URLs only; external access stays in M5. Configurable destinations:
KB_URL, ANALYST_URL, VALIDATORS_URL, CRITIC_URL, IDEATION_URL, TOOLS_URL and
AGENTOPS_URL. No arbitrary caller URLs or redirects. Maximum dependency response
256KiB. Provider timeout30s, coordinator dispatch deadline35s. No blind timeout retry.

POST VALIDATORS_URL/capabilities, body{} -> PartnerCapabilities from contracts/workflows.py:
protocol, mode=live, snapshot/rubric/prompt/model, fine_tuned=true,
artifact_sha256(actual exported artifact), hosted_model(explicit fallback ID ornull),
reservation_protocol=claim-before-spend-v1. Incompatible/missing capability fails closed.

POST /workflow/{operation}: context(run/profile/idea/customer/query/version data,
plus bounded evidence/scored context), reservation, settlement_base. Operations:

| Service | Operation | output |
|---|---|---|
| M6 KB | search | SearchReply: snapshot,evidence[] |
| M7 analyst | gaps | items: Gap[] citing supplied evidence |
| M9 validators | demand,competition,feasibility,risk | AgentReply with exact dimension mapping |
| M12 critic | critic | ChallengeAssessment, supported objections citing known evidence |
| M8 ideation -> M5 tools | ideator,gap_analyst,skeptic | proposals or supported proposal objections |

M3 makes all four M9 operations concurrently after one atomic batch reservation.
Each AgentReply retains actual model/rubric/prompt IDs and evidence references.
Feasibility supplies estimated_effort_hours; competition supplies duplicate
comparison facts; risk supplies named blockers. Unknown values must stay unknown.
One invalid-schema retry has a separate charged operation ID; still-invalid output
abstains. A partner-hosted fallback, when used, must fit the same reserved operation
allowance and retain its real model ID. It is not proof of a fine-tuned model run.

### M5 enforcement is mandatory

Reservation fields: run_id,owner_id,operation_id,reservation_id,token. Token is a
scoped, short-lived capability; never log, persist raw, include in traces or send
to the browser. Before expense, M5 POSTs those fields to
http://orchestrator:8000/internal/reservations/claim. Execute only when authorized=true,
and enforce every returned allowance resource. Duplicate claim is not authorization
to execute again. M5 must bound provider max tokens/pages/retries and keep dollars0.

After actual usage is known, M5 POSTs the same credential plus actual Usage to
/internal/reservations/settle. Only then return the output envelope to M3:
{"output": <typed operation output>, "actual": <Usage>}. M3 requires a SETTLED
ledger receipt before accepting/caching output; it does not trust that envelope
as independent proof of spending. Same actual receipt is idempotent; conflicting
receipt fails. Excess actual usage is recorded honestly and fails the run.

Unknown timeout remains held/reconciling; do not refund/retry without authoritative
reconciliation. Restart after a CLAIMED operation never repeats expense blindly.
After a hard crash, an existing lease may take up to10minutes to expire. If M5
settled but the output was lost, the current implementation fails safely pending
reconciliation; automatic remote result recovery is not claimed. No expensive
work occurs after approval decline, though already-claimed in-flight work can
still finish and must settle its actual usage.

### M13 traces and network boundaries

M3 persists summary/usage and operation traces in an outbox. Live worker POSTs
AGENTOPS_URL/workflow/traces with trace_id,event. M13 deduplicates trace_id and
acknowledges the same trace_id. Lost acknowledgements may cause repeat delivery.
Replay traces stay in the owned outbox; no remote delivery is claimed. Traces carry
run/operation IDs, model IDs, versions, usage, retry and mode, never private prompts.

Default-deny remains. Central policies permit gateway->M3, M3->PG/Redis/owned
services/partner internal service pods, M3->M8 and M8->M5; only tools/gateway may
connect to M3's service. M5 receipts are not public gateway routes. Mahrukh supplies
matching ingress rules for her pods plus narrowly scoped M5 external egress. No
M3/M8 blanket Internet egress is enabled.

## Deployment and remaining acceptance

Six owned images now participate in the development deployment. Explicit
WORKFLOW_MODE=replay is set in Compose/Minikube. Application code defaults live,
which requires the partner capability. Runbook: ../phase-4-runbook.md. Human image
SHA, runtime evidence, real U1-U10/quotes/model artifact/trace correlation and
partner acknowledgement/review remain pending. Offline107backend/19UI tests and
human Linux mypy56 passed. No real training/calibration/accuracy has been claimed.
