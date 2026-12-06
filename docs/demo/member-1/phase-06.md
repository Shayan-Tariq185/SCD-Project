# Member 1 Phase 6 demo notes

Date: 2026-12-06. Status: IN_PROGRESS. User authorized remaining integration;
final main release and submission still require human approval.

## 1. What this adds and why

This phase connects the independently built modules and measures the full system.
A passing unit test proves the tested function, not a real trained model or live
service connection. We retain separate records for each kind of evidence.

## 2. Starting situation and current behavior

Owned replay delivery is green at aae21b439d78b5de2352a5b10643fe5b5124cf98.
Mahrukh's merged source arrived through origin/dev 46e19ac; the human synced and
pushed member-1 at cc3c07a. Combined-source baseline: 149 tests passed and Ruff
passed; the human Linux checker passed on 108 source files. This checker preceded
the new bridge changes and does not validate their final source snapshot.

The human confirmed that real collection/ingestion, training/export and the related
dataset preparation are still being done by Member 2. No live-model acceptance,
calibration accuracy or signed human labels are claimed.

## 3. Files and function walkthroughs

Latest independent work connects /workflow/critic. critique_context reads each
candidate's scored reasons and cited evidence, then applies deterministic
citation/text-overlap screening. It returns candidate/dimension rejections;
M3 screen_scores replaces those scores with visible abstentions, clears rejected
feasibility effort and rejects unknown targets or another assessment's ID.
An explicit challenge uses `competition: objection text [evidence-id]`; missing
structure or unknown citations cannot silently become a supported penalty.
The UI explains the input and displays the screen's limitation. Matching words
are not proof of semantic truth; real quality evaluation is still required.

AgentOps workflow_receipts now loads immutable outbox files into trace history
and read-only replay. aggregate_metrics prefers operation usage receipts over
same-run child annotations, preventing duplicate spending. It reports unknown
measurements as null, separates live/replay tokens and explicitly warns that
recorded receipts do not prove complete outbox delivery or completed verdicts.
No fictional token input/output split, chronological order or latency is created.
Unsafe trace IDs and corrupt receipt identity are rejected. Tests use temporary
storage and synthetic records; the live persistence check is still pending.

scd_shared/partner_protocol.py validates operation/run/owner scope and a fixed
settlement destination. execute_reserved asks the authoritative orchestrator to
claim before executing, and settles only on success. An uncertain failure retains
its claimed allowance for reconciliation rather than silently issuing a refund.

services/kb/src/main.py adds /workflow/search while keeping /search. The analyst
adds /workflow/gaps while keeping /analyze. Gap citations are restricted to the
same evidence snapshot retrieved earlier. Five new tests cover ordering, duplicate
claims, scope/URL rejection, uncertain errors and the actual HTTP request shapes.

M13 adds /workflow/traces: a trace ID identifies immutable redacted event content;
an identical retry is acknowledged, a conflicting retry is rejected. Atomic file
publication prevents a partially written event from being acknowledged. The M9
effort estimate now comes only from a finite numeric model feature; missing effort
stays unknown instead of being invented from the user's capacity.

docs/handoffs/integration-remaining-work.md lists the remaining mismatches and
human artifact prerequisites. The expanded Linux checker includes partner services,
jobs and rubrics so missing paths do not masquerade as a successful narrow check.

## 4. Kubernetes objects in our app, with a worked example

The second integration batch adds per-call authorization and receipts inside an
already claimed operation. For example, a 200-token allowance cannot authorize
two concurrent 200-token attempts. A settled 80-token attempt frees the unused
part for a later attempt. A timeout retains the held amount until reconciled.
The final operation receipt must match its settled calls plus one operation step;
under-reporting is rejected. Private call receipts survive output publication.
New local M5/M10/M9 code now uses these endpoints, with offline route-chain tests.
Real provider/model enforcement still needs human deployment and live verification.
The previous working replay deployment has not been replaced by these source edits.

The present proven release runs the owned modules. Partner Dockerfiles alone do
not create Deployments, Services, NetworkPolicies or PVCs. The full handoff must
add each partner workload, model/snapshot/trace persistence, bounded Jobs and the
ingestion CronJob before a full rollout can be accepted. A Service DNS name also
depends on namespace: Jenkins uses ui.idea-validator.svc, not ui in cicd.

## 5. Checks actually run and next human checks

Latest discovery/rollback snapshot: 207 backend tests in 21.00s (one existing
Starlette warning), Ruff PASS, and human Linux mypy 113 PASS
(`scd/typecheck:discovery-rollback`, receipt
`docs/evidence/phase-06-discovery-rollback-typecheck.json`). UI source did not change
in this batch; prior 19 UI tests in 4.31s and UI TypeScript check remain scoped to
the critic/trace batch. Human reported committing and pushing on `member-1`; exact
SHA, `dev` PR merge, Jenkins `VALIDATION_ONLY=true` validation, live hosted calls,
and actual controlled rollback recovery remain pending.

Prior critic/trace snapshot: 188 backend tests in 33.37s (one existing Starlette
warning), Ruff, 19 UI tests in 4.31s, UI TypeScript and human Linux mypy 113 passed.
Eleven new tests cover critic/abstention boundaries, explicit challenge citations,
poisoned evidence, receipt replay/history, duplicate accounting, unknown metrics,
unsafe run IDs and corrupt persisted receipt identity. It does not establish real
model or critic accuracy.

Latest provider-wiring checks:177tests passed in66.09s, one existing Starlette
warning; Ruff passed. The40focused tests include the real service HTTP route
chain with fake model/provider responses, actual ephemeral ledger transactions,
denied budgets, charged invalid-JSON retries and unresolved-outcome retention.
This new source passed the human Linux checker on112source files. The109file
pass remains the historical preceding call-ledger checkpoint. Detailed continuation handoff: ../../../context.md.

Walkthrough: M9 claims its operation; M10 authorizes a native attempt with M3,
runs the model, settles actual tokens and validates the output. Invalid JSON may
retry with another charged attempt. Hosted fallback goes through M5; counting and
generation each need authorization. M9 totals settled usage and M3 checks the
final operation receipt against its own call ledger. Missing usage stops the path
and holds the allowance for reconciliation. No live provider call ran in tests.

Final first-batch checkpoint: 156 tests passed (26.84s, one existing warning),
including seven bridge/effort/trace regression tests; Ruff passed. The final batch
also passed the human Linux typecheck on 109 source files. Actual deployment and
live integration verification remain pending.

Baseline: 149 tests, Ruff and human Linux mypy108 passed. New bridge: five focused
offline tests passed (0.85s); receipts are fakes and no external request/model run
occurs. Preserve the actual receipts for the earlier owned Jenkins deployment.
Next: final merged typecheck, complete protocol/deployment, real artifact imports,
U1-U10 and fresh/cache comparison, resource/policy and controlled rollback checks.

## 6. Limits, dependencies and failure handling

Second batch actual checks: 162 tests passed in31.97s with one existing Starlette
deprecation warning; Ruff passed. Six added tests cover parallel allowance races,
duplicate/forged requests, exact usage reconciliation, expiry, restart uncertainty
and provider overages. The human supplied the updated Linux result: Success, no
issues found in109source files. This confirms type checking, not live inference.

Training needs actual grouped data and reviewer provenance. Each human must review
their own required held-out records. Calibration tuning/holdout IDs must be separate
from scorer training/test ideas. Do not modify the existing ten query strings.

Both verdict confusion matrices and harmful false-GO counts are PENDING_REAL_CASES.
They cannot be calculated honestly from the synthetic 70.5 arithmetic example.
No measurements are invented to fill report cells. The earlier eight-request smoke
latency is a smoke observation, not a load benchmark or a model comparison.

## 7. Questions and answers

- Why did integration need changes after unit tests passed? The services used
  different route names and request envelopes; standalone tests did not cross them.
- Why claim before execution? Parallel agents must not spend the same allowance.
- Why retain an allowance on an uncertain failure? The provider might already have
  spent it; a blind refund permits exceeding the user's cap.
- Why not report fixtures as evaluation? Their scores are invented for mechanics,
  so they cannot measure performance on real unseen cases.
- Why abstain after a rejected explanation? A number without a supported reason
  must not look like a verified score. The rejection remains visible.
- Why not add child traces to operation token totals? They may describe the same
  calls; doing so charges twice. The receipt totals are the accounting authority.
- Why are some metrics null? No observation exists for those measurements; zero
  would falsely claim that the system measured none of the event in question.
- Why use separate tuning and holdout cases? Tuning on the final test cases leaks
  information and makes reported performance optimistic.

## 8. Commit-to-cluster story and demo sequence

Show the owned Jenkins receipts first, labeled replay. Then show the real artifact
manifests and counts when they exist, the independent human labels, frozen tuning
and holdout results, exact rule ConfigMap/model revisions, and a full live workflow.
Compare a fresh and a cached run, a supported challenge and rescored scope revision.
Show policy denial with a paired allowed M5 request and controlled restored rollback.
Do not perform a final main release until mandatory acceptance and human reviews.

## 9. Gate and stop

Phase 6 remains IN_PROGRESS. Full acceptance is pending real artifacts, remaining
protocol/budget/deployment integration and measured evaluations. Final report
figures must follow actual results. The guide's mandatory missing requirements
remain visible; no claim of submission readiness is made.

## 10. Discovery and controlled recovery walkthrough

Explain the difference between a syntactically valid model response and a usable
proposal: the gap, citations, proposal identity and actual model version must
match known inputs. Show mocked invalid-output tests; they verify mechanics,
not real proposal quality. Explain that M12 overlap screening is a heuristic.

Show tests for rollback preconditions, restored image identity and failure when
restoration mismatches. For the actual Jenkins demonstration use the Phase5
runbook. An intentionally red build counts as a recovery demonstration only if
its delivery report says controlled_failure=true, failed_phase is
controlled_postdeploy_gate and rollback is PASS, with both smoke artifacts and
the restored release identity. Then show a separate green normal delivery.
Actual execution is PENDING;207 backend tests and human Linux mypy113 passed.
