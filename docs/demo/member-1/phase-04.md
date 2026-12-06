# Member 1 Phase 04 demo notes

Date: 2026-12-05, Asia/Karachi. Status: LOCAL_CHECKS_PASSED_AWAITING_RUNTIME_AND_LIVE_INTEGRATION.
User explicitly approved Phase4 after the supplied PR9 merged screenshot.
Phase5 is not authorized. Partner batch review is deferred by agreement.

## 1. What this adds and why

The application can now coordinate a saved workflow instead of only saving a draft.
It remembers where the work stopped, asks for the missing customer, reserves a
shared resource allowance before dispatch, waits for approval when needed, and
feeds six dimension outputs to the existing decision calculator. A failed model
response cannot silently become a made-up score.

Development deployment is explicitly **synthetic replay**. Its sample evidence,
scores and proposals are invented tests. The live adapter fails closed until the
partner supplies the agreed endpoints and a fine-tuned model artifact declaration.
We have not measured real product/model accuracy or completed live U1-U10.

## 2. Starting situation, steps and current behavior

Phase2 supplied accounts, profiles, saved drafts and immutable idea history.
Phase3 supplied M11 arithmetic, gates, sensitivity and proposed what-if changes.
Phase4 adds the M3 coordinator, M8 debate roles, application-owned workflow tables,
budget receipts, resumable events and browser interaction. Existing /runs draft
routes remain compatible; /workflows is the new executable public namespace.

States: CREATED -> CLARIFYING if the customer is missing -> RETRIEVING -> SCORING
-> CRITIQUING -> DECIDING -> COMPLETED. WAITING_APPROVAL pauses dispatch.
FAILED and CANCELLED stop advancement. A clarification answer resumes retrieval;
approval resumes the saved stage. Pending runs are found from the database after
process restart. A ten-minute worker lease prevents another process dispatching
the same run; a hard crash during dispatch can require reconciliation rather than
automatic replay. An orderly restart releases the lease.

## 3. Files and function walkthroughs

| File/function | Plain English |
|---|---|
| contracts/workflows.py | Typed starts, answers, approvals, exact agent dimensions and scoped reservation credentials |
| scd_shared/workflow_models.py | Five owned workflow tables, separate from partner knowledge/trace indexes |
| profile/migrations/versions/0003_workflows.py | Frozen app-schema migration; human runs it |
| orchestrator/src/store.py transaction/event | Lock one run, save nested JSON explicitly, allocate an increasing event number |
| Store.reserve/receipt | Reserve the entire parallel batch or pause; claim once and settle actual usage once |
| Coordinator.drive | Resume from durable checkpoints and invoke four independent validation agents concurrently |
| Coordinator.agent_key/seed | Reuse unchanged components for at most300seconds, isolated to the owner and versioned inputs |
| Coordinator.assessment/publish | Validate citations/provenance, invoke M11, reject stale profile/idea, publish atomically |
| ideation/src/debate.py | At most3rounds of Ideator/Gap Analyst/Skeptic; reject unknown citations and defeated candidates |
| providers.py / ideation/src/main.py | Explicit replay and fixed internal live destinations; no direct hosted inference from owned agents |
| orchestrator/src/main.py | Session/CSRF checks, background resume, public mutations, internal receipts, SSE and trace outbox delivery |
| ui/src/Workflows.tsx | Start, activity, approval/clarification, decision/evidence, revision and six-dimension comparison views |
| scripts/smoke-workflows.ps1 | Human-run local-container HTTP check, with an optional orchestrator restart pause |

Paths for named service modules are below services/. Inputs/cookies/private
prompts are not written to operational logs or event summaries. Scoped tokens
are hashed in storage, excluded from public workflow objects, and expire before
an unclaimed dispatch. Claimed uncertain work retains its allowance until an
authoritative receipt. Receipt capability is bound to run, owner and operation.

## 4. Worked example by hand

Replay uses the Phase3 invented scores:3.5,2,3,4,3.5,4.5. Portfolio weights give
70.5, GO/BORDERLINE. These are arithmetic fixtures, not evidence-backed advice.
At10hours/person/week *4weeks *2people, capacity=80hours; fixed replay effort60
fits. At5hours/person/week, capacity=40hours; the effort gate returns NO-GO.

Suppose only3requests remain and the four validators each require1. Reserving
separately could let callers race for the same allowance. The coordinator locks
the run and reserves all4 together. Since4>3, it pauses before any of those4
dispatch. Approval raises the declared cap; decline cancels without those calls.
Requests, tokens, pages, steps and dollars all use the same transaction. Dollar
cap is locked to0. Replay request counts simulate dispatch; actual model calls=0.

A supported demand objection reduces3.5 by0.5. Its weighted contribution changes
by15*0.5/5=1.5, so the total becomes69.0. Repeating that objection ID does not
subtract again: challenges recompute from original scores and unique objections.
An unsupported objection changes nothing. A scope revision reruns validators and
M11 before atomically saving a new idea version; it never applies a projected
score directly. Old run results and idea snapshots remain unchanged.

## 5. Checks actually run and human steps

Offline:107backend tests pass, including19new workflow tests.19UI tests pass.
Ruff passes; TypeScript and production UI build pass. PowerShell parser found0
syntax errors. Migration is compiled to PostgreSQL DDL offline; no persistent
migration was executed by the assistant. Human Linux Docker mypy initially found
4annotations; after fixes it reports no issues in56sourcefiles. Existing
Starlette/httpx deprecation warning is recorded, without changing dependencies.

Tests cover clarification restart via a fresh coordinator, concurrent reservation,
claim/settlement idempotency, approval resume/decline/staleness/expiry/ownership,
unknown usage holds, exclusive leases, stale publication, four overlapping
validators, bounded schema retry/abstention, cited discovery/rejection, selective
capacity refresh, challenge replay, rescored version2 and SSE cursors. These use
ephemeral SQLite and explicit providers. PostgreSQL cross-process locking,
container restarts, reverse-proxy SSE and network policies require human runtime
checks. Follow docs/phase-4-runbook.md; stop on the first error.

## 6. Limits and failures to explain

Live M5 budget enforcement, M6 snapshots, M7 gaps, M9/M10 fine-tuned scores,
M12 objections and M13 acknowledgements remain unverified with Mahrukh. A hash
declared by an endpoint is provenance metadata, not independent proof that model
weights were loaded. Actual traces/artifacts and real evaluation must establish it.
Readiness fails when live capabilities are absent; there is no automatic replay
fallback in live mode. Hosted fallback must be explicit and correctly labelled
by the partner; no trained-model success is claimed for a base-model response.

Schema-invalid scores get one charged retry, then explicit abstention. A timeout
with uncertain dispatch becomes FAILED with held/reconciling allowance; it cannot
be blindly refunded or repeated. Operations settled without a recoverable output
also require reconciliation. Cancellation blocks new claims but already-dispatched
work may finish and still incurs its actual usage. Claimed receipts can settle
after cancellation/expiry. No automatic recovery of unknown provider work is
claimed. Replay traces remain locally queued; M13 delivery is only attempted live.

Clarification currently asks for a missing target customer, not arbitrary invented
business facts. Other unknown gate facts abstain. The applied what-if action
requires a concrete revised scope and rescoring, not automatic adoption of an
estimated score. Capacity changes should first be saved in the profile and
validated again. Generated proposals and rankings persist in the workflow result;
saved validation ideas also enter immutable idea history. No account data is
deleted by the smoke script; its generated test accounts are local demo records.

## 7. Questions and answers

1. Why persist state? A restart must not forget a question, an approval or spent quota.
2. Why reserve before calling? Concurrent agents share one remaining allowance.
3. Why keep timed-out quota held? The provider might have spent it despite a lost response.
4. Why six dimensions from four agents? Demand has1, competition2, feasibility/learning2, risk1.
5. Why not use adjusted challenge scores as the next baseline? That would compound penalties.
6. Why rescore what-if? A proposed numerical improvement is not a verified feasible change.
7. Does replay prove the model works? No. It proves owned control flow with synthetic outputs.
8. Why delayed partner review? Both agreed to batch intermediate dev reviews; actual review remains pending.

## 8. Demo sequence and short explanation

After human deployment: sign in, save Python/React, Education,10hours,4weeks,
2people, Laptop, Portfolio. In Validate enter a manual deadline planner and its
scope. Start with no customer and request cap0. Show CLARIFYING; restart only
orchestrator in another terminal; answer "University students". Show the approval
before dispatch. Approve, show activity, then the labelled replay GO/BORDERLINE
card, six dimensions, weights, source placeholders and budget. Separately decline
a cap0run and show no dispatch. Apply a concrete smaller scope, show newversion2,
old history, comparison and challenge. Run the supplied smoke script and retain
its safe output. Do not present replay screenshots as E13-E17 real acceptance.

Suggested explanation: "The coordinator remembers the workflow and owns a shared
budget ledger. Four agents can work together only after allowances are reserved.
M11 computes the decision. A changed scope is rescored and saved as a new version.
This deployment uses clearly labelled synthetic replay; real model/evidence and
trace acceptance will be checked when we integrate the partner services."

## 9. Phase gate

Owned code/offline checks are ready for human image/migration/Compose/Kubernetes/
browser verification. Record actual outputs and image SHA before marking those
checks passed. Keep live U1-U10, partner protocol acknowledgement/trained artifact,
M5 receipts, M13 correlation and batch review open until observed. Screenshots
remain in the user's separate local folder for the final copy. Stop before
Phase5; a later explicit transition approval is required.

## Human Compose verification, 2026-12-05

Commit e38a4b0 was pushed on member-1; human fetch/merge reported already up to
date with origin/dev. Six owned images use tag e38a4b0e9e06. Compose migration
exited0 and all owned services plus PostgreSQL/Redis were healthy in supplied
screenshots. Actual workflow HTTP smoke passed after an orchestrator restart:
persisted clarification, ownership/CSRF, duplicate-start idempotency, approval
resume, zero-spend decline and rescored version2. Baseline70.5; mode=replay;
model_calls=0. Safe raw evidence: docs/evidence/phase-04-workflow-compose.json,
UTC2026-12-05T16:55:11.7616600Z. This is synthetic replay, not live acceptance.
Browser/SSE, Kubernetes and real partner integration remain pending.


Browser checkpoint2026-12-05 (supplied screenshots): zero-use WAITING_APPROVAL,
completed validation70.5GO/BORDERLINE with6simulated requests and ordered activity,
synthetic evidence links, revised idea v2 with immutable v1 visible after refresh,
six-dimension comparison, and completed Discover proposal70.5GO/BORDERLINE with
10simulated requests/0held/$0. Metadata: docs/evidence/phase-04-browser.json.
Equal revision/comparison scores are expected from fixed replay. Browser challenge
and independent SSE transport/reconnect verification remain pending; a rendered
activity panel alone cannot distinguish SSE from polling. Screenshots remain in
the separate local folder; no repository image/path is invented. K8s/live gates open.


Browser challenge checkpoint2026-12-05: supplied screenshots show completed
Coursework Deadline Planner challenge, workflow revision10,1simulated request,
0held/$0, unchanged70.5GO/BORDERLINE and objection text. Expected replay critic
has no supported objections; real M12 accuracy remains pending. An earlier
attempt on the discovery run correctly returned409 rather than revising it.
Metadata updated in phase-04-browser.json. All guided Compose browser interactions
have now been observed; independent SSE wire/reconnect, Kubernetes and live
partner acceptance remain open. Screenshots remain separately local.


Kubernetes checkpoint2026-12-05: human supplied staged application apply and all
owned rollouts successful, six owned pods1/1Running, PostgreSQLPVC Bound2Gi and
new app migration Completed. Images e38a4b0e9e06; migration job
migrate-app-e38a4b0e9e06-20261205221724. Actual ingress workflow smoke PASS after
orchestrator restart: clarification persistence, approval resume/decline,
idempotency, ownership/CSRF and rescored version2. Baseline70.5; model_calls0;
mode=replay. Raw phase-04-workflow-k8s.json at2026-12-05T17:20:24.6126549Z;
deployment metadata phase-04-k8s.json. Kubernetes browser observation, independent
SSE wire/reconnect and network-policy denial tests remain unverified. No real
source/model/critic/M5/M13 integration or Phase5 work is claimed.


Kubernetes browser checkpoint2026-12-05: supplied127.0.0.1 screenshot shows
Coursework Deadline Planner COMPLETED (workflow revision22),70.5GO/BORDERLINE,
6simulated requests,0held,24cap,$0 and explicit synthetic/no-model label. Metadata
updated in phase-04-k8s.json. Guided owned Compose and Kubernetes HTTP/restart/
browser replay checks are observed. Independent SSE wire/reconnect and explicit
network-policy denial tests remain open, alongside real partner integration and
agreed batch review. No Phase5 implementation or live model quality is claimed.
