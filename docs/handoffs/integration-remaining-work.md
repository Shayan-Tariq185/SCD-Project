# Integration handoff after Member 2 merge

Date: 2026-12-06, Asia/Karachi. Member 1 user authorized remaining integration
and submission preparation. Status: IN_PROGRESS; no final release approval.

## Verified checkpoint

The human merged origin/dev (46e19ac) into member-1, pushed cc3c07a, and reported
a clean working tree. The combined source has 149 passing offline tests (20.96s,
one existing Starlette deprecation warning); Ruff passed. These tests do not prove
cross-service HTTP or real model execution. The previous owned replay deployment
at aae21b439d78b5de2352a5b10643fe5b5124cf98 remains the demonstrated working release.

## Human artifact work: Member 2, with both humans reviewing labels

Member 1 relayed that ingestion and QLoRA training/export have not yet been run.
Do not treat pushed scripts, successful fixtures, or planned report text as results.

1. Establish whether source cards and labeled dataset files exist. Preserve real
   source IDs, dates, licenses and provenance. No invented cards or signatures.
2. Run real collection/ingestion and retain the snapshot and manifest/counts.
   jobs.ingestion currently requires --input-cards; it does not collect 1,500 cards
   automatically merely because --target defaults to 1500.
3. Prepare grouped scorer splits: at least 300 actual training rows after splitting,
   60 human-checked held-out rows (30 reviewed by each human), independent of verdict
   calibration. Keep correction and reviewer provenance.
4. Validate data, run Colab smoke training, then full training, merge and export.
   Return training settings/log/loss and adapter/model manifests plus GGUF path/hash.
   The current export implementation requests q8_0 despite its q4_k_m filename;
   correct the format/manifest before claiming Q4 export. A base revision of main
   is mutable and must be recorded as the actual resolved revision.
5. Run retrieval evaluation on all human queries and compare base, tuned and hosted
   models on the same untouched held-out records. The current retrieval job derives
   one query from the first card's own name; this is a smoke check, not the required
   human query benchmark. Retain real reports and failures, not only screenshots.

## Code and deployment integration: Member 1 coordinating with Member 2

- Orchestrator LiveProvider expects POST /capabilities on validators and POST
  /workflow/{operation} on kb, analyst, validators, critic and tools. Merged services
  currently provide /search, /analyze, /validate, /check and /llm instead. Implement
  and contract-test the bridge before switching WORKFLOW_MODE to live.
- M13 must acknowledge /workflow/traces with the same trace_id and deduplicate
  retries. Existing /trace accepts another schema.
- M5 accepts a reservation field but currently never claims or settles it. Wire
  authoritative claim-before-spend and actual usage before enabling live hosted
  traffic. Do not route around the coordinator's approval/budget gate.
  The orchestrator now provides authorize-call and settle-call endpoints inside
  an already claimed operation. Authorization is atomic across concurrent attempts;
  duplicate authorization returns authorized=false. Uncertain calls retain their
  allowance. Final operation usage must equal settled call totals plus one operation
  step. Call receipts remain in private reservation storage after output publication.
  New local M5/M10/M9 wiring now uses these endpoints and passes offline route-chain
  tests. It is not yet committed/deployed or tested with a real model/provider.
  The capability/artifact and full-deployment gates must remain closed until verified.
- M9 currently estimates effort as 75% of the user's available hours. This is not
  evidence of project effort and must not determine a real feasibility verdict.
- Scorer Dockerfile lacks the llama_cpp dependency; readiness only checks file
  presence. Validate artifact integrity and actual model load, not a file existing.
- Add shared rubrics/job/service dependencies to partner images; several modules
  import Python packages that their current Dockerfiles never copy/install.
- Add partner Kustomize workloads/services/probes/resources/NetworkPolicies,
  model/snapshot/trace PVCs and bounded knowledge-migration/model-import/evaluation
  jobs plus ingestion scheduling. config/member-2-platform.json is still absent.
  Do not create a handoff marked acknowledged by either human on their behalf.
- Replace old partner Bookworm runtime bases or otherwise remediate real scanner
  findings; preserve the HIGH/CRITICAL gate. The owned image fixes remain available.
- Collect actual startup/build/runtime CPU/RAM and M5-vs-non-M5 network evidence.
  Complete the controlled rollback with a recorded restored image and smoke pass.

## Joint acceptance and submission

Current continuation context: ../../context.md (repository root). Provider-wiring
batch now passes177offline tests in66.09s plus Ruff and human Linux mypy112. M9 has /workflow/{agent}; scorer service calls require a reservation and
native attempts settle actual model counters. M5 requires matching operation scope,
configured model and HOSTED_FREE_TIER_CONFIRMED=true (human-confirmed free quota and
billing disabled), separately authorizes counting/generation and requires actual
usage metadata. Missing receipts/timeouts retain allowances. Token-count API
requests count against request caps; generated-model token usage is accounted
from provider counters. Real inference, full serving, critic/debate adapters,
capabilities, fetch budgeting and trace-metrics integration remain pending.

Integration batch checkpoint: /workflow/search and /workflow/gaps are now added
with scoped claim/settle checks; M13 /workflow/traces now atomically deduplicates
outbox retries and rejects conflicting event content. The 75%-of-capacity effort
  estimate has been removed; only a finite numeric estimated_effort_hours model
feature is used, otherwise effort stays unknown. These changes have offline
tests, not deployed live acceptance. Other protocol/data/deployment gaps above
remain open. Do not switch live mode on the strength of these bridge tests.

Run U1-U10 with live evidence/model provenance, cache/fresh-run evidence, four
behavior failures, all resource caps, real calibration tuning/holdout confusion
matrices and harmful false-GO counts. Then integrate the <=10-page report, evidence
appendix, human hours/signatures, reviews and demo rehearsal. Preserve the existing
query strings and explicitly label replay fallback. Final main release requires
both humans' readiness approval; submission is human-run.
