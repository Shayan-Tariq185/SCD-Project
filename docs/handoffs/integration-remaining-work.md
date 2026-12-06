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

- Orchestrator LiveProvider expects /capabilities and /workflow/{operation}.
  KB search, analyst gaps, validator agents, critic, and the M8/M5/M12 debate
  adapters (`/workflow/{ideator,gap_analyst,skeptic}` -> M5 `/llm` and M12 `/check`)
  now have local implementations tested offline with mocked responses.
  M9 `/capabilities`, actual hosted/model execution, and real deployment verification
  remain open. Do not switch live mode merely because routes exist.
- M13 /workflow/traces now acknowledges the same trace_id and atomically
  deduplicates retries. History/replay/metrics read its receipts as well as JSONL;
  same-run child annotations are excluded from duplicate budget accounting.
- M5 hosted inference now requires scoped per-call authorization and actual usage
  receipts. Source-fetch budgeting still needs integration. Do not route around
  the coordinator's approval/budget gate.
  The orchestrator now provides authorize-call and settle-call endpoints inside
  an already claimed operation. Authorization is atomic across concurrent attempts;
  duplicate authorization returns authorized=false. Uncertain calls retain their
  allowance. Final operation usage must equal settled call totals plus one operation
  step. Call receipts remain in private reservation storage after output publication.
  New local M5/M10/M9 wiring now uses these endpoints and passes offline route-chain
  tests and human Linux mypy112; user reported commit/push done. It is not yet
  deployed or tested with a real model/provider.
  The capability/artifact and full-deployment gates must remain closed until verified.
- M9's old 75%-of-capacity effort estimate was removed. Missing finite model effort
  stays unknown. Critic-rejected feasibility also clears its effort estimate.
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
from provider counters. Real inference/full serving, debate adapters, capabilities,
fetch budgeting and measured trace delivery completeness remain pending.

Latest independent critic/trace batch:188backend tests in33.37s, Ruff,19UI tests,
UI TypeScript checking and human Linux mypy113 all passed. It remains local,
uncommitted and undeployed. The deterministic critic uses citation validity and
text overlap, not semantic entailment. Rejected candidate/dimensions become
explicit abstentions. Challenge penalties require explicit dimension/citations
and the current screening criteria; real false-accept/reject quality is unmeasured.
AgentOps metrics describe recorded receipts only, distinguish live/replay token
totals, keep missing observations unknown and do not assert completed verdict
counts or complete outbox delivery. See context.md for detailed source status.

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

## Latest checkpoint: discovery and controlled rollback, 2026-12-06

The human reported the critic/trace batch saved and pushed; its commit SHA and
subsequent dev merge have not been supplied. The discovery/rollback batch was
subsequently reported committed and pushed on `member-1`; exact SHA, `dev` PR
merge, and local doc reconciliation updates remain pending before Jenkins validation.

Verification:207 backend tests passed in21.00s (one installed FastAPI/Starlette
HTTP client deprecation warning); final-source Ruff passed. Human Linux mypy
passed113 source files for scd/typecheck:discovery-rollback. Image manifest-list
SHA256:432763d8106a89f78c0c36ae11ca4b229a8347e226cf520fae04ad703c68617b.
Receipt:docs/evidence/phase-06-discovery-rollback-typecheck.json. Same file count
as the prior batch does not identify the same source snapshot. No UI source was
changed in this batch; prior19 UI tests and TypeScript pass remain scoped there.

Discovery: M3 passes full run/owner/input/version context to bounded M8 debate.
M8 uses typed proposal/objection schemas through M5 /llm, reserves count+generate
calls, validates actual hosted model provenance and known gap/evidence/proposal
IDs, and requires M12 citation screening for supported objections. Screening is
lexical, not semantic truth. Known invalid output settles observed usage then
fails without an invented proposal or blind retry. Unknown provider outcomes
retain allowances. Trace receipts include the actual debate model ID. Live
service policies, artifacts and real provider execution are still unverified.

Controlled rollback: Jenkins ROLLBACK_DEMO defaults false and is restricted to a
non-nightly, non-validation-only dev owned-replay delivery. It requires a verified
compatible prior release and a genuinely different full SHA/image set. OCI source
revision labels identify new images. After real smoke of the attempted release,
the demo intentionally fails before the new verified receipt is committed,
restores the old release, repeats authenticated smoke and checks image/receipt
and explicit persistent-claim references. Successful recovery still leaves that
build RED. A separate normal delivery with ROLLBACK_DEMO=false must return GREEN.
No bad fake image, PVC deletion or database downgrade is used. This tooling is
unit-tested only; actual Jenkins parsing, scans, deployment and recovery evidence
are pending. It does not prove database backup/restore or volume UID identity.

Next: human save this batch, integrate it into dev via PR, then validate the new
Jenkinsfile before considering the opt-in replay rollback exercise described in
docs/phase-5-runbook.md. Do not run full/live mode until capabilities, trained
artifact readiness, source-fetch budgeting, full service/job packaging and real
acceptance are implemented and verified. Mahrukh is still preparing real corpus,
human-reviewed datasets, training/export and evaluation; no new artifact arrival
has been reported. Keep Phase6 IN_PROGRESS and final main release unapproved.
