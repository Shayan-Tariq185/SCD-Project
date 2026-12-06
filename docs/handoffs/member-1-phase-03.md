# Member 1 Phase 03 M11 handoff

Status: implementation/offline checks prepared; human runtime/PR pending.
Engine m11-v1; contract0.1.0-draft, additive contracts/verdict.py. Source revision
awaits human commit. User explicitly approved Phase3 after PR7 merged and branch
sync to89e5d86. Delayed batch review agreed per user; no actual review fabricated.

## Internal API and package

| Operation | Contract |
|---|---|
| GET /config | VerdictSettings: engine_version, all3 goal Config presets, WhatIfPolicy |
| POST /verdict | VerdictRequest -> EngineVerdict (extends existing Verdict with reason/challenge_audit) |
| POST /whatif | Same VerdictRequest -> WhatIfResult baseline/projected/changes/grid/minimum claim |
| GET /health | Process alive; no model dependency |
| GET /ready | Valid mounted verdict configuration;503 if absent/invalid |

Public gateway/UI do not expose arbitrary score submission. Phase4's trusted M3
will call M11 after validated M9/M12 output. /dev/verdict remains the explicitly
labelled Phase1 transport fixture; it is not the new deterministic endpoint.
No external request, model inference, training or database writes occur in M11.

Pure functions in services.verdict.src.engine: classify, evaluate, aggregate,
confidence, adjusted_scores, rebalance. services.verdict.src.whatif.search returns
the explicit bounded-grid result. Calibration calls classify without performing
the14 perturbations for every comparison. All six output score records are present;
missing input dimensions become explicit Abstention records, not invented scores.

VerdictRequest includes idea_id/version/run_id, Profile, scores, Evidence list,
GateFacts, Versions and optional ChallengeAssessment. At most6 input dimensions,
100 evidence records and100 objections. Extra fields, including an LLM verdict,
are rejected. Evidence identities must match card#chunk. All referenced IDs must
exist in the supplied snapshot; counts must equal referenced distinct provenance
groups/platforms, not database counts. Facts available_hours must equal profile
hours*weeks*team; version strings must match current profile/idea/config/engine.
Score rubric/prompt metadata must agree. Top model manifest is sorted unique
per-dimension model IDs joined by '|'; do not relabel a base result as fine-tuned.

An explicit null risk_blocker means no named blocker from the producer. Null
effort or duplicate comparison is unknown and abstains. A positive duplicate
match requires actual product ID/name; differentiation3.0 is the passing exception.
Missing scores abstain before later gates. Gate facts need evidence references.
These validations cannot themselves certify semantic relevance or independence;
M6/M12 must supply supported, normalized provenance and exact quotations.

Config is selected by profile.goal from mounted settings. Client cannot override
weights via HTTP. Stale engine/config version ->409; invalid payload ->422;
missing/invalid config ->503. Plain health remains200 on config failure. There is
no silent fallback to an unrelated configuration. Every result retains versions,
score/confidence, gates, weakest dimension, fourteen actual scenarios and reasons.

Canonical defaults: services/verdict/config/verdict.json, packaged into the wheel.
Compose mounts it read-only; K8s generates verdict-rules ConfigMap from matching
k8s/base/verdict-rules.json (test rejects drift) and mounts the whole directory at
/etc/scd-verdict. VERDICT_CONFIG_PATH selects that file. Increment config.version
for any rule edit; caches must include it. No automatic calibration deployment.
Partner services must fetch/record the active versions and retry409 through an
explicit rerun, not silently erase provenance.

## What-if and challenges

See ADR005 for exact search space/ranking and zero-weight policies. Changes are
provisional and always require rescoring. /whatif returns ALREADY_GO, FOUND,
BLOCKED or NO_SOLUTION with counts/costs. Minimum claims apply only to the declared
at-most-two-field grid. Normalized costs are not money. A zero-cost blocked advice
entry in /verdict means no quantified grid proposal, not free evidence collection.
Actual new idea/profile versions and score history belong to M3/M2 in Phase4.

Challenges carry assessment_id and supported objection IDs/dimensions/evidence.
Only the trusted critic/orchestrator should create these facts. Unsupported
claims do nothing; duplicate IDs apply once; conflicting reuse is rejected.
Store original baseline + cumulative accepted IDs and replay from that baseline,
not from the adjusted response. Assessment persistence/ownership is still M3's
responsibility; stateless M11 cannot independently prove an arbitrary caller's
history. Audit includes original/adjusted score/confidence and baseline digest.

## Human handoff and known gaps

Synthetic request factory: services.verdict.src.examples.example_request(). It
uses example.org links and invented scores/quotes, never collected evidence.
Human HTTP checks: scripts/smoke-verdict.ps1 -Target compose or -Target k8s.
No credentials or hosted key needed. Follow docs/phase-3-runbook.md for images,
ConfigMap rollout and actual results. UI remains accounts/drafts + examples until
the Phase4 workflow integration; no completed product claimed from this engine.

eval/verdict supplies baseline, proposed grid, tuning and held-out reports with
confusion matrices/harmful false-GO and provenance/split guards. Actual independent
human tuning/holdout labels and end-to-end calibration remain Phase6 joint work.
No scorer training data reused or measured accuracy claimed. Mahrukh's API/model/
snapshot/critic handoff and acknowledgement remain pending for real integration.
Existing ten search queries unchanged. Phase4 requires new explicit approval.

Final scoped Phase3 runtime checkpoint2026-12-05: actual7af276824aaf image
load/render/server dry-run/staged apply, verdict-rulesConfigMap creation,
migrate-app-7af276824aaf-20261205200219 Complete, six thin podsReady and2GiPVCBound
observed. Actual pod HTTP smoke passed70.5GO/BORDERLINE,14scenarios,69.8667,
73.5, thin abstention and whatifFOUND; configverdict-defaults-v1, model_calls0.
Raw result phase-03-verdict-k8s.json, metadata phase-03-k8s.json. These remain
synthetic engine checks, not actual model/evidence accuracy. Owned Phase3 code,
offline checks, Compose and K8s internal engine/config checks complete. Remaining
phase task: issue/PR/merge, with agreed batch review pending; real human
calibration remains joint Phase6 work. No Phase4 approval or implementation.
