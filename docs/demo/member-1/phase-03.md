# Member 1 Phase 03 demo notes

Date: 2026-12-05. Status: AWAITING_USER_VERIFICATION.
User explicitly approved Phase3 after PR7 merge and branch sync to89e5d86.
Deferred partner batch reviews/live integrations remain named gaps. No Phase4
approval. This phase implements M11 and calibration tooling; not live model quality.

## 1. What this adds and why

We now have the actual decision calculator. Models may supply evidence-backed
scores, but plain code applies the rules and chooses GO/PIVOT/NO-GO or abstention.
The same valid inputs/configuration give the same result. Confidence and stability
help explain uncertainty; neither is a probability that the project will succeed.

## 2. Starting situation, steps and current behavior

Phase2 saved accounts, profiles and idea history; its cards were labelled examples.
We added a pure rule engine, validated assessment contracts, mounted configuration,
fourteen sensitivity checks, challenge adjustments and bounded what-if proposals.
Internal HTTP endpoints wrap those functions. We also added a local calibration
CLI with provenance/split guards and confusion matrices, without inventing human
labels or tuning results. The browser still shows Phase2 examples until Phase4
connects the workflow to real evidence/scorers. No model is needed to test M11.

## 3. Files and function walkthroughs

| File/function | Plain English |
|---|---|
| contracts/verdict.py | Reject wrong dimensions, unknown citations, mixed snapshots, stale metadata and invented source counts |
| src/engine.py classify | Check gates in order, then confidence, total and first-five floor; explain the stop |
| aggregate/confidence | Compute exact weighted total and locked confidence formula |
| adjusted_scores | Replay supported objections from original scores once per unique ID; retain audit |
| rebalance/evaluate | Redistribute one relative weight change and run all fourteen variants |
| src/whatif.py search | Compare finite candidate changes in a declared cost order; never promise a universal minimum |
| src/configuration.py | Load validated server rules; missing/invalid rules mean not-ready |
| config/verdict.json | All three goal presets, thresholds and policy versions |
| eval/verdict | Baseline/grid/tuning/holdout tooling; no fetching or model training |
| scripts/smoke-verdict.ps1 | Human-run actual local-container HTTP test with explicitly synthetic inputs |

Paths above are under services/verdict except contracts/eval/scripts.
classify returns the first grounded decision, leaving later gates NOT_EVALUATED.
Missing dimensions become explicit abstentions rather than score zero. Complete
scores are required before further gates; null effort/duplicate comparison abstains.
Aggregate sums weight*score and divides by5. Below confidence threshold abstains;
below T_no is NO-GO; then GO needs T_go plus all first five scores at the floor.
All other complete/pass-gate cases are PIVOT. Learning is excluded from the floor.

evaluate retains the baseline label and tests six weights at Ã‚Â±20% plus one least-
confident score at Ã‚Â±1. It repeats duplicate/other rules for every changed input.
One flip makes the baseline BORDERLINE, not a fifth verdict. Least-confidence ties
use fixed dimension order. The weakest numerical score is a different concept.
Exact ratios are retained until output; a rounded screen value cannot choose GO.

search tries at most two changed fields. Score improvements use0.5 steps, ending
at5; hours/weeks/team and scope proposals use explicit finite options. It minimizes
changed-field count, normalized cost, fixed field order and values. Every cheaper
candidate precedes the returned result. A scope/profile suggestion still needs
real feasibility checks/rescoring and an actual immutable next version in Phase4.

## 4. Worked example by hand

Portfolio weights:15,15,15,25,10,20. Scores:3.5,2,3,4,3.5,4.5.
Assume three independent sources/two platforms, effort60h, capacity80h, no named
risk or duplicate. These are synthetic example facts, not collected observations.

Weighted terms:52.5+30+45+100+35+90=352.5. Divide by5 -> **70.5**.
All first-five scores >=1.5 and confidence passes, so baseline GO.
Example confidences are0.8 except feasibility0.6. Their mean is4.6/6; confidence
is0.7*(4.6/6)+0.3*(3/5)=approximately0.7167, above0.5.

Decrease feasibility weight25->20. Other weights get the freed5 proportionally:
16,16,16,20,10.6667,21.3333. Exact calculation gives approximately **69.8667**,
so this scenario is PIVOT. Baseline remains GO, with stability BORDERLINE.

Raise competition2->3: baseline becomes **73.5**. Under that same feasibility
weight scenario it is approximately **73.0667**. But feasibility is the least-
confident score: its4->3 perturbation subtracts25/5=5, leaving **68.5**, PIVOT.
Therefore the full test still says BORDERLINE. The PDF's one changed-weight
illustration is not proof of stability across every required scenario.

For a clean minimum-search example, all six scores3 give60. Raising feasibility
3->5 adds25*2/5=10 and reaches70 with one changed field. No other single field
can reach70 in that example. Two first-five dimensions at1 instead require two
separate0.5 increases to satisfy both floors; that has its own tested two-field case.

## 5. Checks actually run and human steps

Offline unit/API/CLI tests cover every named gate, precedence, effort boundaries,
2/3 sources and1/2 platforms, duplicate2.99/3, totals49.99/50/69.99/70,
floor1.49/1.5, learning exclusion, confidence below/equal/above0.5, missing/invalid
scores, snapshots, source identity/counts, zero/100% weights, all14 scenarios,
determinism, objection support/caps/replay, one/two-field minimum and blocked/
impossible searches. Calibration tests reject split/provenance/identity leakage,
check false-GO counts, baseline-first ties and no output overwriting.

Linux mypy first found6 annotation/narrowing issues; fixes use actual types, not
ignore directives. Human Docker rerun reported no issues in49sourcefiles. Final
counts/package hash and static results live in phase-03-local-checks.json.
Existing Starlette/httpx deprecation warning remains non-failing and visible.
No dependency installs, Git/Docker/cluster/migrations/data/model calls run by AI.
Human commands are in docs/phase-3-runbook.md. Actual runtime smoke remains pending
until supplied output; its synthetic facts must stay labelled as such.

## 6. Limits and failures to explain

Configuration/provenance validation does not prove a quotation is genuinely
supporting, a model score correct or a provenance group independently sourced.
M6/M9/M12 and later real evaluation supply that. M11 is not an LLM or a success
predictor. All fixture URLs/scores are invented examples; no real accuracy claimed.
No configuration has been tuned or automatically applied. Human holdout and
training exclusion declarations require later genuine review and dataset audit.
What-if cannot remove missing evidence/risk with cosmetic score edits, and may
miss useful changes outside its two-field grid. Projected values are not applied
version2 and every suggestion needs rescoring. Stateless challenge replay needs
M3 to preserve original baseline/IDs; a forged caller history cannot be detected
from a bare score array. Formal partner review and live producers remain pending.

## 7. Questions and answers

1. Why not let the LLM choose GO? Fixed code makes the decision repeatable and
   exposes precisely which gate or threshold decided it.
2. Score versus confidence? Score measures estimated fit; confidence measures
   support under the rubric/source formula. High score with low confidence abstains.
3. Hard gate versus weighted score? A named blocker can stop even a high total;
   a good average cannot erase an actual legal/effort/duplicate failure.
4. BORDERLINE versus PIVOT? PIVOT is a baseline verdict. BORDERLINE means one of
   the declared perturbations changes that verdict; baseline GO may be BORDERLINE.
5. Why rational arithmetic? Decimal input values become exact fractions; comparisons
   happen before conversion for display. No hidden rounding turns69.99 into70.
6. Is a what-if guaranteed? Only its minimum within the stated grid is established.
   A real change needs evidence/rescoring and may produce a different result.
7. Why separate holdout? Choosing rules using the final test answers overstates
   accuracy. Tuning selects parameters; untouched cases assess them afterward.

## 8. Suggested spoken demo (60Ã¢â‚¬â€œ90 seconds)

"The scorers do not decide GO. This module takes their validated scores and cited
facts, checks independent evidence, effort, risk and duplicates, then applies the
confidence, weighted total and floor rules. Here the arithmetic gives70.5 and GO.
Changing feasibility's weight drops it to69.87, so it remains baseline GO but is
BORDERLINE. I also check the least-confident score, not just the weakest value.
Raising competition gives73.5, but all fourteen scenarios still have to be run.
The what-if search explains its exact grid and cost; it does not promise the
suggestion is feasible until rescoring. Missing evidence abstains. These are
synthetic arithmetic tests; actual human calibration and partner evidence/model
integration are later checks, and no accuracy number has been invented."

## 9. Phase gate

Finish the human Linux type/image/HTTP checks and record actual source SHA/output.
Publish the internal API/config handoff in a member-1->dev phase PR. Partner review
can follow the agreed batch timing, but remains a real pending review. Human
calibration may finish in Phase6 as the guide allows. Stop before Phase4 and wait
for explicit user approval; do not claim the full interactive product is finished.

Human Compose checkpoint2026-12-05: source7af276824aaf committed/pushed,
six owned images built. Compose config passed; migrationExited0; gateway,
profile,verdict,Postgres,Redis healthy, UI health starting at capture. Actual
container HTTP smoke PASS:70.5GO/BORDERLINE,14scenarios,69.8667 weight case,
73.5 improved total, thin abstention and whatifFOUND; configverdict-defaults-v1,
model_calls0. Raw safe output phase-03-verdict-compose.json at
2026-12-05T14:58:28.5744734Z. These are explicit synthetic engine checks, not
real source/model evaluation. K8sConfigMap/HTTP and Phase3 issue/PR pending.
Keep image tag7af276824aaf when committing evidence-only docs. No Phase4 approval.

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
