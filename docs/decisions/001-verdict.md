# ADR 001: Deterministic verdict and ambiguity handling

Status: IN_PROGRESS (proposed, awaiting both humans' review).
Context: Description pp4-6 defines fixed decisions, but text and figures differ.
Options: model decides; literal diagram; explicit prose plus documented precedence.
Decision: M11 uses plain code, no LLM; explicit prose governs ambiguities.

Hours are per member per week. Capacity = hours_per_week * weeks_available *
team_size; estimated effort uses total person-hours. This assumes equal stated
availability; unequal schedules need a future reviewed contract change.
Four agents produce six dimensions: demand_pain; competition+differentiation;
feasibility+learning; risk. Higher scores always mean better fit.

Gates: evidence >=3 independent provenance groups across >=2 platforms, then
effort <= capacity, no named risk blocker, no same-user/core-feature clone unless
differentiation >=3. Missing data is abstention, not a made-up zero. Confidence
below .5 abstains. Weighted score = sum(weight*score)/5. Below 50 is NO-GO before
considering floors; >=70 and first five scores >=1.5 is GO; otherwise PIVOT.
Learning is excluded from the floor. Presets match Description p5 exactly.

Description p5 prose says "least confident score"; Figure 4 says "weakest score".
Use least confidence; break ties by demand_pain, competition, differentiation,
feasibility, risk, learning order. Twelve relative weight +/-20% scenarios balance
the remainder proportionally, plus least-confidence score +/-1 clamped to [0,5].
Recompute all gates including duplicate exception. Any flip gives baseline verdict
with BORDERLINE stability, not a fifth verdict. Phase 3 handles numeric zero-edge
weights explicitly and tests deterministic behavior.

Description p6 says "so it is a stable GO" after one changed-weight example.
That scenario alone cannot prove all 14 perturbations. Preserve the example's
arithmetic but report actual full sensitivity outcomes, never hardcode stability.

Supported objections: score -.5 each, total reduction capped at 1 per dimension
per assessment; confidence -.1 each accepted unique objection, clamped. Persist
assessment+objection IDs and original values; retries/repeated IDs do not subtract
again. New independent assessments create immutable new versions, retaining audit.
Finite what-if grid: .5-point improvements plus explicit profile/scope changes;
cost lexicographically minimizes number of changed fields then sum of normalized
changes, then dimension order. Profile/scope changes are separate feasible actions;
score-only results are provisional. Evidence/risk blockers need actual new facts.

Cost: more tests and audit metadata; no accuracy or stability measured yet.
Verification: Phase 3 gate/threshold/sensitivity/idempotency tests; Phase 6 human
calibration on tuning and untouched holdout. AI drafted; human acceptance pending.

Phase3 refinement: implemented policy is ADR005. Exact rational arithmetic,
explicit completeness/unknown-fact abstention, zero-weight redistribution and
at-most-two-field minimum grid are documented there. Configuration/package/API
and synthetic tests exist; no real calibration or human ADR acceptance invented.
