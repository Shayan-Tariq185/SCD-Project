# ADR 005: Exact M11 decisions and bounded what-if search

Status: Implemented proposal; partner batch review pending. 2026-12-05.
Refines ADR001 without claiming independent human acceptance or tuned accuracy.

M11 uses exact Fraction arithmetic from validated decimal input strings. All
gate/threshold/floor/confidence comparisons precede float conversion for JSON.
Sensitivity includes exact score/confidence and weight ratios for audit; display
rounding must not feed decisions. Configuration accepts only six nonnegative
weights summing exactly100. It does not silently repair incorrect totals.

Order: evidence count -> required six-score completeness -> evidence-linked
effort/capacity -> named risk -> duplicate comparison -> confidence -> score/floor.
Incomplete/abstained dimensions or unknown effort/duplicate comparison produce
INSUFFICIENT_EVIDENCE, never substituted zero scores. Failed effort/risk/duplicate
gates give NO-GO and stop later gates. Below T_no is NO-GO even with a floor breach;
the first-five floor does not include learning. Equal capacity, T_go, floor3-point
duplicate exception and confidence threshold are inclusive passing boundaries.
Evidence precedence is from Description; completeness is our explicit safe input
policy before making further gate claims. Every response explains the stop.

Counts derive from referenced score/gate/accepted-objection evidence. Unused
records do not count. Same-card chunks must share provenance/platform; correlated
cards in one provenance group count once. Source aliases normalize known HN/Stack
Overflow names. This validates bookkeeping, not whether a quote genuinely supports
a claim or whether a producer's provenance grouping is correct; M6/M12 own those.
Snapshot/profile/idea/rubric/prompt/model metadata is checked. A mixed-model
manifest is sorted unique actual per-dimension model IDs joined with '|'.

Fourteen sensitivity scenarios: six relative weight -20%/+20% changes plus the
least-confident score -1/+1, clamped0..5. Tie order is demand_pain, competition,
differentiation, feasibility, risk, learning. Follow Description5.3 prose (least
confident), not the figure's weakest wording. Redistribute other weights
proportionally. At100% target, increasing clips to100; decreasing distributes
the freed share equally across the five zero-weight dimensions. Zero target
relative changes are recorded no-ops. Recompute the duplicate gate after score
changes. Any label flip gives baseline label+BORDERLINE; no flip gives STABLE
only within this perturbation policy, never a general prediction of success.

Challenges are pure replay over immutable original scores and one assessment's
union of unique objection IDs. Same ID/different content is rejected. Unsupported
objections change nothing. Accepted objections lower score0.5 each (total1.0 per
dimension), confidence0.1 each clamped0..1. Output includes baseline hash,
accepted/rejected IDs and original/adjusted numbers. Never submit an already
adjusted response as a new original baseline to replay the same challenge.
M3 Phase4 must retain baseline/assessment IDs and reject stale versions. Repeated
requests replay the same result; new evidence/rescoring creates a genuinely new
baseline/version. Stateless M11 cannot authenticate a caller's invented history.

What-if version grid-halfpoint-two-fields-v1 searches at most two changed fields.
Score candidates increase in0.5 steps with a final clipped5 point. Profile options
are hours+2/+5 (max168), weeks+1/+2 (max520), team+1 (max100). Scope candidates
multiply estimated effort by0.75 or0.5. These are proposals requiring real scope
review/rescoring, not evidence that work has become easier. Block missing evidence,
confidence/scores/unknown gates and named risk rather than cosmetically adjusting
scores. Rank candidates by number of changed fields, sum normalized changes,
fixed field order and new values; first GO is the minimum in that finite space.
Normalized costs: score delta/5, hours delta/168, weeks delta/520, team delta/100,
effort reduction/original effort. These are declared comparison units, not dollars,
hours of user work or a universal preference. No solution means none within this
grid; more than two simultaneous changes are deliberately outside the claim.
ALREADY_GO needs zero changes even if BORDERLINE. Projected results carry current
version metadata and requires_rescoring=true; they are not applied version2.

Calibration CLI proposes a13-candidate threshold/floor/weight grid, selects only
from human-labelled tuning cases and evaluates a frozen selection on disjoint
holdout cases. Harmful human-NO-GO/system-GO has first priority, then disagreements,
then baseline-first grid order. No actual labels/results or trained parameters
exist yet. Fixtures explicitly remain synthetic unit checks, not measured accuracy.

Cost: more audit/schema/tests, finite search may miss useful multi-field changes.
Verification: boundary/gate/challenge/sensitivity/minimum/CLI tests and Linux mypy.
Actual package/HTTP/ConfigMap deployment remains human verification. This ADR and
engine were AI-authored; partner acknowledgement and joint calibration are pending.
