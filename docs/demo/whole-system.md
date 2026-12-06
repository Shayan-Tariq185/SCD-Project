# Fieldnote whole-system demonstration

Prepared 2026-12-06. This is a rehearsal script, not a record that every step
passed. Current verified runtime is the owned replay deployment; full live mode,
model/data acceptance and exact-main deployment still need their real checks.

## Before presenting

Use the human-confirmed source and image SHA. Preserve the working database and
volumes; do not delete/reset data to make the screen look clean. Keep private
passwords, API keys, cookies, agent secrets and kubeconfig off screen. Confirm
which instance is open: Compose uses localhost:8080; the Minikube ingress uses
127.0.0.1 with a human-run tunnel. These use separate stored data. Jenkins uses
localhost:8081 with its own human-run port forward.

Have the report, captioned appendix, data/model manifests and actual evaluation
receipts open locally. Missing results must be identified, not replaced with
screenshots or fabricated numbers. A replay demonstration must retain its
SYNTHETIC REPLAY label. Do not describe it as a live model run.

## Six-to-eight-minute script

| Time | Lead | Demonstration and explanation |
|---|---|---|
| 0:00-0:40 | Both | Introduce the student problem, Discover and Validate. Explain that LLMs propose cited scores while fixed Python rules decide the verdict. Show the logical architecture and separate source/runtime status. |
| 0:40-1:20 | Member 1 | Sign in using a private demo account. Show saved profile: Python, React; Education; 10 hours/person/week; 4 weeks; 2 people; Laptop; Portfolio. Explain 10 x 4 x 2 = 80 person-hours. Reload to demonstrate persistence. |
| 1:20-2:00 | Member 2 | Show actual source counts, snapshot identity, citations and retrieval comparison. Current recorded worksheet is 11 indexed cards/20 queries; do not call it the required 1,500-card corpus. Explain the observed keyword-versus-hybrid result honestly. |
| 2:00-2:40 | Member 1 | Discover: show ranked candidates with their linked evidence only after live acceptance exists. Otherwise demonstrate the labelled replay and explicitly state the missing live integration. Each surviving proposal must follow the same validation rules. |
| 2:40-3:40 | Member 1 | Validate the coursework planner below. Show clarification, request cap, progress events, six scores, evidence gates and explanation. Explain why too little evidence causes INSUFFICIENT EVIDENCE rather than a guessed score. |
| 3:40-4:30 | Member 1 | Show a supported/rejected challenge with cited reason. Apply a concrete scope change and rescore into immutable version 2. Open both versions and compare all six dimensions. Typing an objection or editing a draft alone is not the completed result. |
| 4:30-5:20 | Member 2 | Show real training settings/log/artifact checksum and paired held-out base/tuned/hosted results, including a case where tuning did not help. If absent, state the limitation; a manifest or two-step smoke is not that comparison. |
| 5:20-6:10 | Member 2 | Open one correlated run trace, dashboard metrics and post-ingestion drift report. Explain version identity, replay versus new execution, fallback/native validity and why no baseline is not zero drift. |
| 6:10-7:20 | Member 1 | Show green/red Jenkins history, exact image digests, rollout, restored rollback and full ready pods using actual saved evidence. Explain paired NetworkPolicy denial/allowance. Do not trigger an outage during the presentation. |
| 7:20-8:00 | Both | Show the real evaluation limitations, construction decisions and contribution split. Each member should be able to explain the other's boundary and name any unfinished mandatory work. |

## Concrete input for the interface

**Title:** Coursework Deadline Planner.

**Description:** A web app for university students to manually add assignment
titles and deadlines, mark assignments complete and view upcoming deadlines.
The MVP excludes notifications, calendar integration, priorities, weekly study
plans and AI features.

**First users:** University students managing their own coursework.

**Clarification:** We are two students with four weeks and ten hours per person
each week. Keep the MVP to manual assignment entry, completion status and an
upcoming-deadlines list.

**Challenge text:** Students may already use existing deadline planners. Recheck
whether the evidence shows a distinct target user or useful differentiation.
For a real supported challenge, cite a known evidence ID and relevant dimension;
this sentence alone is not an evidence-backed objection.

**Scope revision:** Limit the MVP to manual assignment entry, deadlines and
completion status. Exclude priorities, weekly study plans, notifications and
calendar integration. Applying it must call the scorers and save a new result.

For approval mechanics, the replay can start with request cap 0, pause before
dispatch, and resume only after approval. Restore a suitable cap for the next
run. Do not claim a replay receipt's zero tokens as live inference efficiency.

## Member 1 viva questions and answers

1. **Why deterministic verdicts?** The same validated facts and rules give the
   same decision; an LLM cannot silently change hard gates or thresholds.
2. **Why four agents but six scores?** Demand supplies one; competition supplies
   competition/differentiation; feasibility supplies feasibility/learning; risk
   supplies one. The contract validates this mapping.
3. **What is independent evidence?** Distinct provenance groups, not several
   chunks or copies of one announcement. At least three groups on two platforms
   are needed for the evidence gate.
4. **Why not score missing facts as zero?** Zero asserts a known bad score.
   Missing facts are uncertainty, so the system abstains and explains the gap.
5. **What do the hours mean?** Hours per person per week. Total capacity is
   hours x weeks x team size, measured against estimated total person-hours.
6. **How is the weighted result calculated?** Sum the six weight-score products
   and divide by five; weights sum to 100 and scores range from zero to five.
7. **What is the confidence rule?** 0.7 times mean score confidence plus 0.3
   times min(1, independent source count/5); below 0.5 causes abstention.
8. **Is BORDERLINE another verdict?** No. It annotates stability when one of the
   fourteen perturbations changes the baseline decision.
9. **Why exact arithmetic?** A rounded value near a threshold must not change
   whether a gate or score comparison passes.
10. **Why immutable versions?** They retain the profile, scope, evidence and
    rules behind the old decision after the user changes the idea.
11. **Why a durable budget reservation?** Parallel agents must not each spend
    the same remaining allowance, and restart recovery must preserve approvals.
12. **What happens after an uncertain provider failure?** Do not invent a refund
    or retry blindly: the external service may already have spent the request.
13. **What is SSE reconnect evidence?** Last-Event-ID resumes after a saved
    event cursor; a UI that refreshes by polling does not prove this behavior.
14. **Why M5-only egress?** It centralizes allowed destinations, rate limits,
    payload bounds and usage controls. NetworkPolicy enforces the network side.
15. **What is a valid policy test?** The same external destination is denied
    from a non-M5 pod and allowed from M5, with DNS/internal dependencies working.
16. **Does a green validation build mean delivery passed?** No. Validation-only
    skips image publication, deployment and live smoke; inspect the parameters.
17. **Is a restart a rollback?** No. Rollback restores a verified previous image
    set and checks health/smoke. A PostgreSQL restart tests another property.
18. **Why tune separately from holdout?** Selecting thresholds using the final
    test cases leaks information and makes reported agreement optimistic.
19. **What proves fine-tuning?** Real training records and adapter/export
    provenance, followed by loading the artifact. A renamed base model or prompt
    change does not update model weights.
20. **Why report a negative result?** It bounds the claim. Hybrid search did not
    beat keyword on the saved small worksheet, and tuning may not help every case.

## Recovery and honest fallback

If the browser has no history, first check account and deployment URL. If scorer
readiness fails, verify actual artifact import/load; do not set fixture mode and
call it live. On quota exhaustion preserve the observed error and use a clearly
labelled recorded replay for explanation. Never enable billing to rescue a demo.
Keep the final report's missing-results statements until actual results exist.
