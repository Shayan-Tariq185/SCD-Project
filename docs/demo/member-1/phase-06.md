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
