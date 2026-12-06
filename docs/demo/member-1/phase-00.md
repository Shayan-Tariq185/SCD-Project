# Member 1 Phase 00 demo notes

Status: AWAITING_USER_VERIFICATION. Prepared 2026-12-03, Pakistan time.
These notes describe an agreed-build proposal awaiting human review. There is no
running product yet. Phase 1 has not started.

## 1. What this phase adds and why

We decided how the pieces should fit before writing application code. Discover
will suggest suitable ideas from real products/problems. Validate will judge an
idea the student supplies. Both use the same evidence and rule-based validator.
The model supplies scores with supporting quotes; plain Python decides GO,
PIVOT, NO-GO or INSUFFICIENT_EVIDENCE. A model opinion is not evidence. Evidence
is public source material we can identify, quote and inspect.

Phase 0 creates the map, ownership rules, shared message shapes and honest access
checklist. This avoids two teammates independently inventing incompatible APIs.
It does not implement accounts, models, agents, containers or deployment.

## 2. Starting situation -> steps -> current behavior

1. Started in a Windows folder containing only the master guide and two PDFs.
   No local `.git`, service, test or project environment was present.
2. Read all 786 guide lines and all six Description/eight Guide pages. Extracted
   text and rendered all pages with installed local PDF tools; inspected figures.
3. Compared the rules. Recorded least-confident/weakest sensitivity discrepancy,
   worked-example stability limitation, dev/main delivery adaptation, image floor
   and Stack Exchange source extension rather than silently dropping requirements.
4. User identified Member 2 as Mahrukh and reported no remote commits/branches.
   No remote request verified this; the human bootstrap starts by checking refs.
5. Wrote architecture, inventories, requirements/ownership/environment ledgers,
   four draft ADRs, schema skeleton, handoff and review receipt.
6. Prepared human-run setup/provisioning instructions, templates, AI log,
   unsigned contribution record, labeling worksheet and evidence manifest.
7. Ran bounded offline document/schema/link/syntax checks. Actual audit results
   are recorded in the progress folder, not inferred from suggested commands.
8. Stopped in Phase 0 awaiting environment/access/partner/evidence verification.

Current behavior: a teammate can review the plan and know exactly what to build,
what JSON to exchange, what they own and how to verify setup. No live API output
or screenshots have been claimed.

## 3. Files and important concepts a teacher may ask about

| File | Explain this concept |
|---|---|
| [architecture](../../architecture.md) | Discover/Validate route, shared validator, model vs rules |
| [inventory](../../module-inventory.md) | Every service/job/image remains a separate unit; all HTTP backends port8000 |
| [ownership](../../ownership.md) | M1 application/platform; Mahrukh evidence/model/quality; separate migrations |
| [handoff](../../handoffs/member-1-contracts.md) | API paths, error/abstention, SSE, budgets, versions and pending receipt |
| [schema](../../../contracts/schema.json) | `$defs.Profile`, Evidence, DimensionScore, Abstention, Reservation, Event, Verdict |
| [verdict ADR](../../decisions/001-verdict.md) | Ordered gates, confidence, thresholds, first-five floor, 14 scenarios |
| [git ADR](../../decisions/004-git-delivery.md) | member->dev->main, merge commits, reviewed exact main release |
| [requirements](../../requirements-matrix.md) | Every requirement has owner, intended check and honest status |
| [runbook](../../phase-0-runbook.md) | Human commands, expected results, stop-on-failure and screenshot timing |
| [hosted probe](../../../scripts/preflight-hosted.ps1) | Human-only one-request access check with hidden key and sanitized summary |
| [progress](../../progress/member-1.md) | Current phase, evidence gaps, exact transition requirement |

Schema walkthrough: input is a JSON record such as a Profile or Evidence. The
schema describes required fields, allowed names/types/enums/ranges and links to
other record definitions. Output of this phase is a reviewable contract, not a
running validator. Wrong types/ranges should be rejected in Phase 1; cross-record
rules such as six unique dimensions, weight sum100, citation integrity, ownership
and transactions still need semantic code/tests. Local checks only parsed JSON,
inspected references and checked example shape. They did not prove those rules.

Hosted-probe walkthrough: inputs are a human-verified free model ID and hidden
key. It validates the identifier, confirms free-only settings, builds one tiny
request with max32 output tokens and 30-second timeout, calls generateContent,
and prints model/status/token/elapsed metadata. Failure prints a sanitized status,
then stops. Key storage is cleared in finally. It does not retry, collect data,
train, or act as a runtime M5 bypass. PowerShell syntax passed; no API request
was run, so availability remains unverified.

## 4. Concrete planned example, not a live result

Profile input: Python/React, 10 hours per member/week, four weeks, two people,
laptop, portfolio. Available capacity = 10*4*2 = 80 person-hours. Idea input:
small coursework deadline planner. UI submits through gateway `/api/validate`.

Gateway checks identity; M2 saves an owned run; M3 controls steps and emits events.
M6 searches existing cards, or M4 asks M5 for allowed public records and M6i indexes
them. M7 supplies calculated features. Four M9 agents request six M10 scores:
Demand/Pain; Competition+Differentiation; Feasibility+Learning; Risk. M12 checks
claims and M8 can supply objections. M11 applies rules; M2 stores an immutable
result and M13 records traces/usage. Gateway returns the verdict card.

Hypothetical evidence output has only two independent source groups, despite
five chunks. M11 returns INSUFFICIENT_EVIDENCE with the missing-source reason.
Five chunks from the same two sources cannot pass a three-source gate. No real
card IDs, scores, token totals or model run have been invented for this example.
Discover first uses M7/M8's gap/debate process (at most three rounds) then sends
surviving generated ideas through this same validator.

## 5. Commands, actual checks and remaining blockers

Actual permitted checks: local file reading/inventory, full PDF extraction and
rendering, installed-library inspection, static JSON/reference/document audit,
   PowerShell parser check. Commands and output are in
[local check record](../../progress/phase-00-local-checks.txt).
No application/unit/integration tests exist or ran in Phase 0.

One initial read-only `git status --short` ran before the command restriction was
read. It failed because the folder is not a repository; no change was made. The
assistant explicitly corrected course. Early PDF reader probes failed (missing
tools/quoting), then local bundled pdfplumber/pdfium succeeded without installation.
Windows `py -0p` found no installed project Python; file discovery found some
executables but did not prove working environments.

Commands for humans, from the current planning folder then cloned repository
root as labelled: runbook sections 1-4 verify tools/remote, seed ONLY README/ignore
if truly empty, protect branches and create a reviewed member-1->dev contract PR.
Mahrukh leads hosted/GPU preflight and source samples; both write real queries
after inspecting samples and acknowledge the label plan. Run one block at a time;
send the first failure instead of continuing. Exact commands/expected outputs and
screenshot filenames are in the runbook. Do not run the whole master appendix.

Blockers: neither environment fully verified, remote/access/settings untested,
no contract acknowledgment/PR, no hosted/GPU results, no real sample cards or
handwritten queries. Final E01 waits for Phase1's actual workflow check names.
These are missing evidence, not passing checks.

Follow-up tool evidence: Member1 pasted actual versions and hardware output.
Git/Python/Node/npm/Compose/kubectl respond; gh and Minikube are unrecognized,
and Docker's Linux engine is unavailable. Recorded the sanitized summary at
`docs/evidence/phase-00-m1-tools.txt`. We fix the first failed check (gh) before
continuing. No environment-complete or screenshot claim follows from this output.

## 6. Vocabulary and viva questions

- **Contract/schema:** the shared shape and rules of a message.
- **API/endpoint:** a named HTTP operation one component can call.
- **Evidence/provenance:** the actual source material and where it came from.
- **Independent source:** a separate origin; copying a post does not create one.
- **RAG:** retrieve relevant source text before generating or scoring.
- **Fine-tuning:** actually update model weights using training examples.
- **Container/image:** a running isolated program / its packaged build recipe output.
- **PR:** a proposed change another human reviews before integration.
- **SSE:** server-to-browser stream of numbered progress events.
- **Idempotent:** retrying the same operation does not repeat its effect.
- **Reservation:** budget held aside before concurrent work starts spending.
- **ADR:** a short record of a decision, alternatives and costs.
- **Abstention:** clearly say evidence is missing rather than guessing.

1. **How do Discover and Validate differ?** Discover proposes ideas first;
   both then use the same evidence-based validator.
2. **Can the model say GO?** It supplies evidence-backed scores. M11 alone decides.
3. **Why separate containers?** Teacher requires deployable modules; each can be
   built, checked, configured and diagnosed separately.
4. **Why are three chunks not three sources?** Several chunks can come from one
   origin. Gates count independent provenance, plus platform diversity.
5. **How do we avoid conflicting edits?** Clear file/data ownership, one schema
   source, reviewed contracts and one central platform integrator.
6. **Why use PRs?** The partner checks real scoped changes before protected dev/main
   accept them; it also records each person's engineering contribution.
7. **What is BORDERLINE?** Stability metadata: a small defined perturbation flips
   the baseline verdict. It is not a fifth verdict.
8. **Why reserve budget?** Four simultaneous requests cannot all spend the same
   remaining allowance. Reserve before dispatch, settle once afterward.
9. **Why is Phase0 not verified yet?** Files exist, but human access checks,
   Mahrukh's agreement and real evidence are still missing.
10. **Is a downloaded base model fine-tuning?** No. We must train, save our artifact,
    serve it and compare it fairly with base and hosted models.

## 7. 60-90 second spoken explanation and short live walkthrough

“Our project helps students choose an idea they can actually build. It has two
paths. Discover suggests ideas from gaps in real public evidence. Validate checks
an idea the student already has. Both paths use the same validator. Four agents
produce six evidence-backed scores, but a deterministic Python engine makes the
final verdict. If evidence is missing, the system says so.

In Phase zero, I prepared the architecture, ownership map and shared contracts.
I own the application, workflows, verdict engine and delivery. Mahrukh owns the
sources, retrieval, models, guardrails and operational evaluation. We separate
our database migrations and review changes to shared interfaces. We also defined
how progress events, budget reservations and evidence identifiers should work.

We will use separate module containers on Kubernetes. Each member works through
a reviewed branch into dev; main is the final release. These files are a plan,
not a running system. We still need actual setup evidence, free-model and GPU
access results, real sample-card queries and both members' contract agreement.
I stop here until Phase zero is verified and the next phase is explicitly approved.”

Live walkthrough (document walkthrough only): open architecture journeys and
diagram; show inventory and ownership; open Profile/Evidence/Abstention/Event
schemas; follow the 80-hour example; show gate checklist with honest pending rows;
show ADR sensitivity decision and planned dev/main protection. After human setup,
show actual protection and preflight screenshots, clearly distinguishing
provisional settings from final E01. Do not try to demonstrate nonexistent APIs.

## 8. Screenshots captured

**None.** The [manifest](../../evidence/manifest.md) lists planned capture names
and captions only. Source PDF renders are not application evidence. Capture
tools/provisional main+dev settings/hosted/GPU screens when humans run the checks,
then record timestamp, owner, SHA/run and actual caption. Final required-check
protection screenshots follow Phase1. No screenshot filenames are claimed present.

## 9. My work, partner dependencies and AI review

This workspace contains AI-assisted Member1 planning/schema/template work. The
user provided Mahrukh's name and remote-empty report. Mahrukh has not yet reviewed
the interfaces or supplied her environment/services/artifacts. Member1 must
understand and review these files, not treat AI authorship as human acceptance.
See [AI log](../../ai-usage-log.md) and [unsigned contributions](../../contributions.md).
AI recorded ambiguities and suggested explicit transactional/version/error rules;
humans must record what they accept/change and why. No human query, label, review,
signature or commit history was generated on their behalf.

Gate: Status AWAITING_USER_VERIFICATION; local document checks recorded; human
checks and partner agreement pending. After evidence is verified, await exact
`Approve phase 0. Proceed to phase 1.` No Phase1 implementation is included.


User-reviewed workflow change (2026-12-03): protect main only, leave dev
unprotected. This overrides the master guide, not the teacher requirement for
protected main. Continue member-to-dev PRs/reviews; enforcement on dev is procedural.
Do not present unprotected dev as protected or request dev protection screenshots.
Main rule exists in supplied screenshot; detailed options confirmed by user.

Integration follow-up: issue #1 verified from screenshot. User reports planning
PR merged into dev after Mahrukh permitted merging. Merge is not the phase gate:
PR link/actual contract agreement, Mahrukh environment, real-card queries and
labeling-plan agreement remain pending. Hosted/GPU preflights remain untested
access blockers. No Phase1 approval or implementation has occurred.

Hosted preflight follow-up: Member1 ran the hidden-key provisioning script with
gemini-3.5-flash-lite on the verified Free tier. Screenshot shows success,
4 input and 2 output tokens (6 total), 11285ms. Safe JSON was transcribed into
docs/evidence/phase-00-hosted.json; screenshots inspected in chat. This proves
one hosted request works, not scorer quality or runtime routing through M5.
No assistant inference call or training occurred. GPU allocation check is next.

GPU follow-up: after a connection delay, Colab executed the probe and returned
Tesla T4, 15360MiB. Screenshot inspected in chat; safe metadata transcribed to
docs/evidence/phase-00-gpu.json. This proves GPU allocation now, not completed
training or guaranteed later allocation. Both Phase0 access preflights passed.

Sample collector walkthrough: scripts/phase0_samples.py accepts no external
URLs/keys, reads fixed official HN/GitHub/Stack Exchange endpoints, normalizes
HTML text, retains source IDs/URLs/attribution/license metadata and writes public
previews plus snapshot hash. At most8 requests/15 records; no model/database.
Errors save partial results and stop; existing snapshots are preserved. Syntax
checked offline only, not API tested. This is not production M5/1500-card
ingestion. Read docs/handoffs/phase-00-query-instructions.md; humans write queries.

Sample collector human-run result: all three APIs returned5 records each;
assistant inspected saved previews/snapshot after the run. Snapshot begins
c3123faf. HN title-only previews support limited claims; questions remain problem
evidence; unknown licenses stay unknown. Human-written query/relevance judgments
are pending. This supersedes the collector's earlier untested/pending note above.

Query follow-up: ten user search strings saved verbatim, with actual card IDs,
URLs/snapshot. AI provided scenarios and example drafts beforehand; worksheet
provenance states this, not independent-human authorship. AI proposed relevance
judgments (query6 partial); human confirmation pending. Offline integrity checks
passed; Mahrukh's ten rows remain blank. No retrieval-quality test was run.

Subsequent human review: Member1 explicitly confirmed all ten mapped records
relevant/useful to their searches. Worksheet records this assisted human review;
queries and matches were coached/proposed by AI beforehand, so independence is
not claimed. Query6 now asks what to do about a delayed unstable project. Exact
user wording retained, IDs/URLs/snapshot checked; Mahrukh's rows left untouched.

Gate handoff: PR3 merged into dev, merge short SHA3e43def,21 files. Screenshot
shows0 checks/No reviews; do not equate merge with partner approval or CI. Read
docs/progress/phase-00-gate-review.md for verified results/open items. Current
status AWAITING_USER_VERIFICATION; phase approval has not been received. Keep
member-1 persistent; no Phase1 code until explicit transition authorization.
