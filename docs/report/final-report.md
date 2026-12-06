# Fieldnote - Final project report

Core report: 10 pages; screenshots are separate.

## 01. Fieldnote

EVIDENCE-BASED STUDENT PROJECT IDEA GENERATOR AND VALIDATOR

CS4032 Software Construction and Development | FAST-NUCES
Shayan Tariq, 24I-3024 | Mahrukh Masroor, 24I-0778
Repository: https://github.com/Shayan-Tariq185/SCD-Project

### Summary

Fieldnote helps a student discover a feasible project or validate an existing idea against public evidence, skills, available person-hours and a stated goal. Models supply structured, cited dimension scores. A deterministic Python engine makes the final GO, PIVOT, NO-GO or INSUFFICIENT EVIDENCE decision. This separation makes the decision rules testable and explainable.

### What this report establishes

| Observed result | Scope |
|---|---|
| 208 offline tests passed | Integrated dev 2f8c41f; 39.47 seconds, one dependency warning; Ruff and human Linux mypy (114 files) passed before report finalization. |
| Owned Jenkins delivery passed | Six owned application images; dev SHA aae21b4; explicitly synthetic replay, not full live acceptance. |
| 20-query retrieval result recorded | 11 indexed cards / 30 chunks; keyword outperformed hybrid on this small worksheet. |
| Training run + GGUF supplied | 356/59/65 rows; supplied Colab run: 2 epochs / 90 steps. GGUF checksum matches manifest. Held-out quality is not measured. |

### Changes and evidence boundary

Persistent member branches integrate through dev; dev is intentionally unprotected and main protection was reported by Member 1. Human output confirms integration at dev/member-1 2f8c41f. Earlier main 26a430e and the older replay deployment are separate checkpoints. Supplied Actions screenshots show failing checks followed by 23 successful checks; they do not identify the latest dev SHA.

Report date: 6 December 2026. Evidence is bounded to local files and supplied terminal output. Core report: 10 pages. Screenshot appendix and construction records are separate. Source keys [R1-R9] are listed on page 10.

## 02. Modules and architecture

The source uses Python 3.12, FastAPI/Pydantic, SQLAlchemy/Alembic and React/TypeScript. Each module has its own service or job image. Four logical validator agents run within M9; they are not four extra containers. [R2]

```mermaid
flowchart TD
  UI[M1 UI + gateway] --> M3[M3 durable workflow]
  M3 --> M2[M2 accounts and app state]
  M3 --> M6[M6 retrieval + M7 analysis]
  M3 --> M8[M8 bounded debate]
  M3 --> M9[M9 validators + M10 scorer]
  M3 --> M12[M12 critic + M11 deterministic verdict]
  M3 --> M13[M13 trace and metrics]
  M6 --> M4[M4 scouts + M6i ingestion]
  M4 --> M5[M5 controlled egress]
  M5 --> APIs[Approved public and hosted APIs]
```
Logical source architecture; full live deployment is unverified.

| Work package | Responsibility / owner |
|---|---|
| M1 / M2 / M3 | UI and gateway; accounts/profiles/versions; durable workflow and budgets. Member 1. |
| M4 / M5 / M6 / M6i / M7 | Scouts; controlled tools; retrieval; ingestion job; trends and gaps. Member 2. |
| M8 / M11 | Bounded ideation/debate; deterministic decisions, sensitivity and what-if. Member 1. |
| M9 / M10 / M10t / M12 / M13 | Validators; CPU scorer; training job; critic; AgenticOps. Member 2. |
| M14 / evaluation | Central delivery/platform by Member 1; Actions and evaluation jobs by Member 2. |

### Deployment versus intended topology

The repository contains 14 long-running application image definitions (UI plus 13 backends) and three primary job images: ingestion, fine-tuning and evaluation. The verified central Kubernetes receipt covers the six owned application services plus PostgreSQL and Redis. The base Kustomization does not establish deployment of every partner service. Full module readiness must be shown independently.

Postgres app state and knowledge data use separate migration histories. Redis is a disposable cache, not the authority for accounts, workflow progress or approvals. Model and trace artifacts need durable storage and reproducible import paths.

## 03. User journeys and durable workflows

### Discover

The student saves skills, interests, goal, compute and availability. Retrieval and trend analysis identify cited gaps; a bounded Ideator, Gap Analyst and Skeptic debate produces candidates. Surviving candidates take the same validation route as a directly submitted idea, then appear as ranked decisions. Source code provides this route; the saved screenshots do not demonstrate a complete live ranked Discover result.

### Validate

A student saves an idea and scope, answers decision-relevant clarification, and starts a persisted run. M9 maps four agents onto six dimensions: Demand/Pain; Competition plus Differentiation; Feasibility plus Learning; and Risk. M12 screens support, and M11 applies fixed gates. UI actions expose approval pauses, history, challenge and a new version after rescoring.

| Construction choice | Reason and observed behavior |
|---|---|
| Opaque sessions + CSRF + ownership | Authenticated users only see and mutate their own records; scripted account tests include logout, ownership and CSRF. |
| Immutable idea/result versions | Edits preserve prior scope. Saved profile, conversation and versions survived service restarts in the supplied replay smoke evidence. |
| Atomic dispatch reservations | M3 reserves requests, tokens, pages, steps and cost before dispatch. Approval can extend a cap; decline cancels without dispatch. |
| Persisted events and SSE cursor | A per-run sequence supports Last-Event-ID reconnect. The authenticated replay smoke verified resume after event 3 through event 22. |
| Cache version identity | Profile, idea, model, prompt, rubric and snapshot versions belong in cache identity; a stale result must not survive a dependency change. |

### Observed scope

Phase 4 Compose and Kubernetes replay checks exercised restart recovery, clarification, duplicate-start idempotency, approval resume/decline, ownership/CSRF and rescored version 2. Their scores and evidence are labelled synthetic. They validate transport and persistence, not model accuracy, evidence quality or all live U1-U10 acceptance criteria. [R3]

## 04. Deterministic verdict design

All dimensions use a 0-5 scale where higher is better. Six versioned rubric files provide anchors and worked examples. M11 uses exact rational arithmetic internally, so display rounding cannot change a boundary decision. The LLM never selects the verdict. [R1, R2]

| Gate (checked in order) | Rule / failure |
|---|---|
| Evidence and completeness | At least 3 independent provenance groups on 2 platforms; all required scores and facts must exist. Otherwise abstain. |
| Feasibility | Estimated person-hours must fit hours/person/week x weeks x team size. Failure is NO-GO with the gap stated. |
| Risk | A named legal or safety blocker produces NO-GO. |
| Duplicate | A same-user, same-core-feature product produces NO-GO unless differentiation is at least 3. |
| Confidence / score / floor | Confidence below 0.5 abstains. Below 50 is NO-GO; at least 70 with first-five scores at least 1.5 is GO; otherwise PIVOT. |

### Weights and confidence

Weighted total = sum(weight x score) / 5, with weights summing to 100. Confidence = 0.7 x mean dimension confidence + 0.3 x min(1, independent sources / 5). The learning dimension is excluded from the first-five floor.

| Goal | Demand | Compet. | Differ. | Feasib. | Risk | Learn. |
|---|---|---|---|---|---|---|
| Startup | 25 | 20 | 20 | 15 | 15 | 5 |
| Portfolio | 15 | 15 | 15 | 25 | 10 | 20 |
| Course | 10 | 10 | 15 | 35 | 10 | 20 |

### Worked example and sensitivity

Portfolio scores 3.5 / 2 / 3 / 4 / 3.5 / 4.5 give (52.5 + 30 + 45 + 100 + 35 + 90) / 5 = 70.5. Lowering feasibility weight from 25 to 20 and proportionally redistributing the difference gives 69.8667, a PIVOT; therefore the baseline GO is BORDERLINE. Raising competition to 3 gives 73.5, but one passing perturbation cannot prove stability across all scenarios.

Fourteen scenarios: each weight +/-20%, then the least-confident score +/-1 with clamping. ADR001/005 follow the teacher's prose where the figure says weakest. Accepted unique objections reduce the relevant score by 0.5, capped at 1, and confidence by 0.1 each. Bounded what-if projections require real rescoring before becoming version 2; they do not manufacture evidence or remove blockers.

## 05. Knowledge base and retrieval results

The selected public platforms are Hacker News, GitHub and Stack Exchange. Normalization preserves URL, record type, attribution, license and provenance group; unknown funding or maturity is left null. Canonical identity deduplication precedes chunking and snapshot hashing. Stack Exchange is a master-guide extension to the teacher's example source list and should be acknowledged as such. [R1, R2]

### Actual corpus available to the measured worksheet

| Source / quantity | Recorded result |
|---|---|
| GitHub | 5 indexed cards |
| Stack Exchange | 5 indexed cards |
| Hacker News | 1 indexed card |
| Total | 11 deduplicated cards; 30 chunks; 4 duplicates dropped from the 15-card sample |
| Required full corpus | 1,500 useful deduplicated cards: no completed full-corpus receipt supplied |

### Twenty-query comparison (k = 5)

| Retrieval mode | Recall@5 | nDCG@5 |
|---|---|---|
| Keyword | 0.8000 | 0.7815 |
| Dense / hashed features | 0.7500 | 0.5948 |
| Hybrid + reranker | 0.7500 | 0.7500 |

On this small worksheet, hybrid did not outperform keyword retrieval: recall was 0.05 lower and nDCG was 0.0315 lower. This negative result is retained. These values describe the saved sample, not a 1,500-card benchmark or an independently signed human relevance study. Existing Member 1 queries were AI-assisted and then relevance-confirmed by the user. [R4]

### Implementation and limitation

Current retrieval combines lexical scoring with cosine similarity over deterministic 64-dimensional hashed n-gram features, reciprocal-rank fusion and a coverage/title/phrase reranker. It is not a measured learned embedding or cross-encoder pipeline. The active implementation is backed by a versioned JSON snapshot; pgvector schema presence alone does not establish that the running search uses it.

Snapshot: 158be44db886d9ec748e9d52d04c4495ace922dcbc8a8a9aeb138a44166e5c60. Source: docs/evidence/phase-02-retrieval-sample.json. Re-run all modes on a frozen full corpus and independently reviewed relevance labels before claiming generalization.

## 06. Fine-tuning and model comparison

The configured base is Qwen/Qwen2.5-1.5B-Instruct (license recorded as Apache-2.0). The pipeline supplies QLoRA training, adapter merge, GGUF export and CPU serving with one inference at a time. Model calls validate JSON and evidence IDs, retry once, then fall back through M5 or abstain. Source code is distinct from a successful serving run. [R5]

| Dataset / settings | Recorded value |
|---|---|
| Chat rows (locally counted) | 356 train + 59 validation + 65 test = 480 |
| Held-out review | 124 held-out rows; manifest human_checked = 0; 30 checks per member still require signed records |
| Training configuration | seed 42; sequence 1,024; LoRA rank 16 / alpha 32 / dropout 0.05; learning rate 2e-4; 2 epochs; batch 1; accumulation 8 |
| Provenance limitation | base_revision is mutable main; chat rows omit idea_id. The manifest claims 80 ideas, but source grouping/review records are not retained in these rows. |

The supplied Colab screenshot shows 356 training examples, 90/90 steps, epoch 2, runtime 426.9 seconds and train_loss 1.2826738251580132 (smoke=false). The supplied 1,646,572,704-byte GGUF matches the manifest SHA-256. Its header is GGUF v3 with 338 tensors and file_type 7, consistent with the exporter requesting Q8_0 despite the q4_k_m filename. These are training/artifact observations, not held-out accuracy or a serving demonstration. [R5, R9]

### Required comparison on identical human-checked holdout

| Model | MAE / within 1 | Native JSON / IDs | Latency / cost |
|---|---|---|---|
| Base | Not measured | Not measured | Not measured |
| Fine-tuned | Not measured | Not measured | Not measured |
| Hosted | Not measured | Not measured | Not measured |

No genuine case where tuning underperformed the base model can be reported without paired raw predictions. eval/models/compare.py computes that negative-case list and keeps native JSON validity separate from fallback-assisted validity. The local split audit found no exact normalized idea-text overlap; this does not establish semantic independence or recover missing idea IDs.

Manifest GGUF SHA-256: ddf87f150e3f4f9cb1582719f5c1ee15fc9c7529a7fbfb4de6e9ecda3de38686. Artifact: scorer-q4_k_m.gguf supplied separately; static receipt: docs/evidence/member-2/model-file-receipt.json. Immutable base revision, reviewed labels and paired held-out predictions remain unverified.

## 07. AgenticOps, safety and traceability

### Agent operations

M13 provides trace write/read APIs, recorded replay, aggregate metrics and drift reports. M3 emits operation receipts through an outbox; duplicate trace content is acknowledged and conflicting content rejected. Versioned prompts, rubrics, model identity and snapshot identity allow an assessment to be explained after a later update. [R2]

| Measure / behavior | Evidence boundary |
|---|---|
| Trace + replay | Source endpoints exist. No correlated live trace screenshot or exported run trace is supplied in this report's evidence folder. |
| Dashboard metrics | Token/cost/latency/cache/fallback/approval/injection counters are implemented. A real full-run dashboard measurement is not supplied. |
| Drift | GET /drift returns NO_BASELINE_YET when no baseline exists. No observed baseline-versus-current drift report is present. |
| Recorded workflow usage | Owned replay smoke: 6 simulated requests, 0 tokens, 0 pages, 6 steps and $0. These are replay accounting values, not live inference cost. |

### Security boundaries

M5 is intended to be the only runtime internet exit. Its source applies HTTPS/domain checks, private-IP and metadata defenses, redirect validation, payload constraints and sanitization. Retrieved text is data and must not change system instructions, invoke tools or decide the verdict. M12 checks evidence IDs, quote support and injection markers; lexical overlap is a heuristic, not proof of semantic truth.

Calico and default-deny policies are configured for the owned deployment. An enforceable proof requires the same external destination to fail from a non-M5 pod and succeed from M5, with DNS and necessary internal flows shown working. Merely listing policies, or two failed requests, is insufficient; that paired test screenshot remains missing.

### Behavior verification

The offline test suite includes invalid scorer JSON/retry/fallback, timeout or unavailable dependencies, empty retrieval, poisoned text, claims, ownership, budgets and replay mechanics. These are repeatable software checks. They do not replace native model-output measurements, actual network enforcement or recovery from an observed production failure.

## 08. Platform and continuous delivery

GitHub Actions defines lint/types, backend tests, UI tests/build, manifest validation, image builds/scans and a behavior/retrieval gate. Jenkins uses a trusted Linux agent, exact SCM revision, validation guards, scan-before-push, SHA/digest image identity, staged migrations/rollout and authenticated smoke. [R2, R3]

| Actual Jenkins evidence | Result / interpretation |
|---|---|
| Builds 2 / 3 / 4 | SUCCESS / expected FAILURE / SUCCESS at 052aba9; build 3 rejected invalid-sha before delivery. Not a rollback demonstration. |
| Delivery at aae21b4 | PASS; mode owned-replay; rollback NOT_REQUIRED; six owned images and matching digests recorded. |
| Authenticated smoke | SSE resume PASS; 8 HTTP observations: median 45.57 ms, nearest-rank p95/max 1,828.76 ms; workflow 2,351.71 ms. |

### Kubernetes design and recovery

Minikube uses the Docker driver and Calico. Owned workloads have Deployments/Services, readiness/liveness probes, resource settings, gateway HPA and ingress. PostgreSQL uses a StatefulSet with a 2 Gi PVC; migration Jobs are distinct from serving pods. A saved profile remained readable after a PostgreSQL restart using the same claim. This is persistence evidence, not database backup/restore.

Delivery code can restore a previous release after post-deployment failure. The current receipt reports rollback NOT_REQUIRED; an actual controlled restored rollback, full partner rollout and final exact-main-SHA smoke are not established. The new main merge 26a430e does not supersede the older dev runtime receipt.

### Resource measurement, not guessed guarantees

| Container (12 idle samples each) | Peak CPU (m) | Peak RAM (MiB) |
|---|---|---|
| Jenkins controller | 14.16 | 692.51 |
| Jenkins agent | 22.64 | 519.30 |
| Build daemon | 18.42 | 39.84 |

Measurements were taken idle after validation, with no build running. Provisional requests/limits in the sampler were not auto-applied. Repeat during startup, builds and CPU inference and include node headroom; idle peaks cannot justify production limits. The smoke's eight requests are not a load benchmark. Nightly real evaluation and a frozen baseline report remain pending. [R6]

## 09. Evaluation and remaining acceptance

### Verdict calibration protocol

Both members must label separate ideas independently, reconcile disagreements with reasons, then freeze tuning and untouched holdout splits. Scorer-training ideas must not leak into this set. Tune only thresholds, floors and weights on the tuning split; report baseline and selected settings on the holdout. No signed verdict-label set or actual calibration output is present. NR below means not run, never zero.

Before and after holdout matrices: rows human, columns system; GO/PIVOT/NO-GO/IE. All 16 cells in each matrix are NR (not run). No human label set or measured matrices supplied.

Both harmful human-NO-GO to system-GO counts are unmeasured. There is no before/after accuracy improvement to claim. The 70.5 worked example tests deterministic mechanics only; it is not a human agreement benchmark.

### Acceptance ledger

| Requirement | Current evidence / next action |
|---|---|
| Source verification | Integrated dev 2f8c41f: 208 offline tests PASS; Ruff PASS; human Docker/Linux mypy PASS on 114 files. No new project tests ran during final report preparation. |
| Real data and model | Sample retrieval, two-epoch training screenshot and checksum-matched GGUF supplied. Full corpus, signed checks and native holdout comparison remain unverified. |
| Full live U1-U10 | Owned replay flows observed. Still need live Discover, cited scoring/challenge, actual rescored what-if and thin-evidence output. |
| Operations and release | Owned dev delivery observed. Need full pods, paired policy proof, actual rollback, trace/dashboard/drift and exact-main release verification. |

### Known limits and priority

Small-sample retrieval is not representative, hashed features are not learned embeddings, and free-tier CPU/GPU/API limits constrain throughput. Keep uncertain claims explicit. Prioritize artifact and label integrity, paired evaluation, complete service wiring and final release smoke before cosmetic improvements. Missing mandatory evidence remains a submission limitation even when the report is formatted.

## 10. Construction record and references

### Ownership and accountable use of AI

Member 1 owns product/accounts, orchestration/ideation, deterministic verdict and central delivery. Member 2 owns sources/RAG, validators/model training, critic/AgenticOps, Actions and evaluation. Both report approximately 25 hours. This is a human-reported estimate, not a duration derived from commit timestamps. Both must sign the separate contribution sheet.

| Human history evidence | Examples from supplied all-refs log |
|---|---|
| Shayan Tariq / Shayan-Tariq185 | 3f89dff platform; 8a174a1 Jenkins checkout guard; 3829e67 Kustomize; a3ba728 smoke DNS; c87ecf8 receipts; 8e05c96 bridge. PRs 12-21 and 23 recorded. |
| Mahrukh Masroor / mahrukh-m | c243241 validators/AgenticOps/eval; 8805294 CI/audit; b11b50e CI fixes; 5de3c1a retrieval; 325f1b4/0ddb647 training fixes; 4e2c593 model manifest; 69e976b report. PRs 22,24,26,27 recorded. |

Human synchronization output confirms Member 1 commits 13250ee, 8e8b994, 549b260 and 70c76bf integrated into dev 2f8c41f; final main promotion is not established. Merge authorship does not prove partner review. No review/signature is fabricated. AI drafted implementation, tests and prose, helped diagnose errors, and consolidated evidence. Humans ran Git, installs, infrastructure, hosted/training commands and reviewed outputs. Full chronological disclosure remains in docs/ai-usage-log.md.

### Design decisions

ADR001/005: deterministic rules and exact arithmetic; ADR002: shared contracts and separate persistence ownership; ADR006: durable workflows and atomic budget reservations. The separate construction-records PDF provides three concise records using the teacher's template. It records implementation status without inventing acceptance signatures.

### Local source and evidence key

[R1] reference/Project (2).pdf, pp. 5-6; reference/Project_Guide (1).pdf, pp. 7-8; SCD_Member_1_Master_Guide.md.
[R2] contracts/; services/; jobs/; rubrics/v1/; .github/workflows/ci.yml; Jenkinsfile; k8s/base/; docs/decisions/.
[R3] docs/evidence/phase-04-workflow-*.json; phase-05-jenkins-{validation,negative,delivery-success}.json; phase-05-{delivery,image-manifest,authenticated-smoke}.json.
[R4] docs/evidence/phase-02-retrieval-sample.json; services/kb/src/retrieval.py; docs/handoffs/retrieval-query-worksheet.csv.
[R5] data/finetune/manifest.json and JSONL; jobs/finetune/configs/qlora.yaml; artifacts/model-manifest.json; docs/report/member-2-sections.md. Supplied training screenshot and checksum-matched GGUF receipt are included.
[R6] docs/evidence/phase-05-resources-cicd-summary.json and raw samples.
[R7] docs/report/report-data-audit.json; report-build-checks.json (current local tests and PDF verification).
[R8] docs/evidence/report-history-excerpt.txt (47 unique supplied entries, pager repetitions removed; partial all-refs log).
[R9] docs/report/screenshot-index.json and evidence-checklist.md; original images retained in SCD Project Pics Member 1/ and docs/evidence/member-2/.
