# Project continuation context — Member 1

Last updated: **2026-12-06, Asia/Karachi**.

This is a living handoff for a new coding assistant opening this same repository.
The user explicitly requested an extensive context file because this conversation
may run out of tokens. Update it after every meaningful implementation,
verification, human command result, merge, artifact arrival or change of plan.
Keep current facts above historical details. Do not replace missing results with
optimistic assumptions. Never put passwords, API keys, cookies or tokens here.

## 1. Read this first: where we actually stand

We are building **Fieldnote**, an evidence-based project idea generator and
validator for students, for CS4032 Software Construction and Development at
FAST-NUCES. The user is **Member 1, Shayan Tariq**, GitHub `Shayan-Tariq185`.
His teammate is **Member 2, Mahrukh Masroor**, GitHub `mahrukh-m`.

The user says the deadline is **tonight, 6 December 2026, at 9pm Pakistan time**.
He wants us to finish the remaining integration while he is available. Be direct,
helpful and efficient. Do not promise that the project is almost finished just
because many source files or unit tests exist.

**Current phase: Phase 6, IN_PROGRESS.** The owned application works in explicitly
labelled synthetic replay mode and has a real successful Jenkins delivery receipt.
Member 2's source is merged into dev, but real data collection, human dataset
review, fine-tuning/export and real evaluations have not been demonstrated.
Several service/deployment interfaces still need integration. The project is
**not submission-ready**. A final main release has not been approved or verified.

Most recent work:

1. PR23 merged the first integration bridge batch. The user fetched/merged dev
   into member-1, pushed and showed an empty `git status --short` at **1cee418**.
2. We implemented an atomic per-model-call budget ledger. **162 offline tests,
   Ruff and the human Linux mypy check on 109 source files passed.**
3. We gave targeted add/check/commit/push commands for that ledger. The user said
   **done**. Treat commit/push as human-reported; its new SHA was not supplied.
   **Do not assume this second batch has also been merged into dev.**
4. We are now wiring M9 validators, M10 scorer and M5 hosted fallback into that
   ledger. This newer source is **not yet committed or deployed**. Its focused
   checks pass: **40 tests, 5.82s**, with one existing Starlette warning. Ruff passes.
   The full suite now passes **177 tests in 66.09s**, with one existing warning.
   The human Linux checker now also passes **112 source files** for this newer source.
5. During that work, the user requested this file. Preserve the active integration
   task; creating context.md does not cancel or approve the final release.

## 2. Correct workspace and operating rules

Authoritative clone:

`C:\Users\PC\Desktop\5th Semester\Software Construction and Development\Project\SCD-Project`

The parent `Project` directory contains historical planning copies **and an
accidentally initialized Git repository**. Never stage, commit, reset, delete or
otherwise manipulate the parent repository. Implementation and progress belong
inside `SCD-Project`. A new terminal may start in the parent or System32.

Correct human PowerShell navigation:

```powershell
Set-Location 'C:\Users\PC\Desktop\5th Semester\Software Construction and Development\Project\SCD-Project'
```

Follow the workspace AGENTS.md instructions and master guide command boundary:

- Assistant may read files, write code/docs and run **bounded offline local tests,
  lint and type checks with already installed dependencies**. Ephemeral test DBs
  and mocked HTTP providers are permitted; persistent migrations are not.
- **Human runs ALL Git/GitHub commands, including read-only Git queries**, installs,
  Docker/Compose, kubectl/Minikube/Jenkins, downloads, ingestion, hosted inference,
  training and persistent database migrations. Do not run them through wrappers,
  a browser, subprocess, MCP or another agent either.
- Give short PowerShell steps, from the correct directory, one at a time. Stop
  on the first failure. The user specifically requested **no `if` command blocks**.
- Do not read `.env`, private Secrets, credentials or API keys. `.env.example` is
  safe to edit. Use hidden human prompts for credentials. Never paste secrets
  into chat, code, logs, commits or screenshots.
- Do not disable Windows security to get tests working. Native mypy is blocked
  by Application Control; the user runs the Linux checker in Docker instead.
- No destructive reset/force push, no cluster/PVC/volume deletion, no blanket
  audit suppression, no weakening scanner gates to obtain a green build.
- No paid tools, API billing upgrades, paid GPU or paid cloud were authorized.
- Mahrukh owns her own laptop setup and her query work. Do not ask Shayan to
  troubleshoot her environment.
- Do not invent human labels, reviews, contribution hours, signatures, training,
  metrics, screenshots, artifact provenance, CI runs or release approval.

The user authorized phases individually in earlier conversation and later
explicitly requested remaining project integration. Do not restart Phase 0 or
ask permission for already authorized reversible source fixes. Stop at genuine
phase/release gates. **No automatic GCR submission or final main promotion.**

## 3. Source documents and reading order

Use this file to resume, then inspect the current source before changing it:

1. Workspace AGENTS.md and any applicable nested instructions.
2. `SCD_Member_1_Master_Guide.md` (original assistant read all 786 lines).
3. Teacher PDFs: `reference/Project (2).pdf` (6 pages) and
   `reference/Project_Guide (1).pdf` (8 pages). Both were fully read/rendered in
   the earlier conversation. A new assistant must consult them for requirements
   it is interpreting, rather than claiming it independently read them already.
4. `docs/progress/member-1.md`, `docs/progress/phase-06-local-checks.json`.
5. `docs/handoffs/integration-remaining-work.md`.
6. `docs/demo/member-1/phase-06.md`, `docs/requirements-matrix.md`.
7. `docs/progress/member-2.md` and M2 checklists, read with the caveat below.

**Important:** Several documents preserve historical statuses and proposals.
M2 progress says code for phases 0–5 is APPROVED and later phases await manual
verification; that is not proof that the corpus or trained model exists. The user
subsequently confirmed the real data/training work was not done. Likewise early
M1 docs say Jenkins was pending; later actual receipts supersede that old entry.
Always separate source implementation, offline tests, human runtime evidence,
partner acknowledgement and phase approval.

## 4. Product, architecture and ownership

The product has two journeys:

- **Discover:** retrieve real problems/products, find gaps, run bounded Ideator /
  Gap Analyst / Skeptic debate, then validate every surviving proposal and rank it.
- **Validate:** save an idea, ask useful clarification, retrieve evidence, run
  four scoring agents concurrently, verify claims and compute an explained verdict.

Student profiles include skills, interests, hours per person per week, weeks,
team size, computing resources and goal. Capacity is hours × weeks × people.
Saved profiles/ideas, version history, progress events, spend, approval/decline,
challenges, what-if revisions and comparison are part of the application.

**Models supply scores; deterministic Python rules decide the verdict.**
Verdicts are GO, PIVOT, NO-GO and INSUFFICIENT_EVIDENCE. Missing evidence must
produce abstention, not fabricated citations or unsupported scores.

| Module | Role | Owner / service |
|---|---|---|
| M1 | React UI and API gateway | Member 1: ui, gateway |
| M2 | Accounts/profile/idea persistence | Member 1: profile |
| M3 | Durable orchestration, budgets, approvals, progress | Member 1: orchestrator |
| M4 | Public source scouts/normalizers | Member 2: scouts |
| M5 | Secure external fetch and hosted model exit | Member 2: tools |
| M6/M6i | Knowledge retrieval and ingestion | Member 2: kb, ingest job |
| M7 | Trends/gap analysis | Member 2: analyst |
| M8 | Bounded cited ideation debate | Member 1: ideation |
| M9 | Four logical parallel validation agents | Member 2: validators |
| M10/M10t | Local trained scoring model/training | Member 2: scorer, finetune job |
| M11 | Deterministic verdict/calibration tools | Member 1: verdict |
| M12 | Claim/evidence verification and objections | Member 2: critic |
| M13 | Trace/replay/metrics/drift | Member 2: agentops |
| Platform | Compose, K8s, Jenkins, delivery | Member 1, partner integration review |

Target inventory is 14 long-running app containers (UI plus 13 backends),
three primary job images, reused migration/import jobs, PostgreSQL/pgvector,
Redis and separate Jenkins controller/build-agent infrastructure.

All HTTP backends use container port8000; UI process listens8080 behind a
Kubernetes Service on port80. Namespace is `idea-validator`; CI is `cicd`.

## 5. Human collaboration and Git workflow

Repository: `https://github.com/Shayan-Tariq185/SCD-Project`

Persistent branches: main, dev, member-1, member-2. Work on own member branch,
PR into dev, final single dev→main release at the end. Keep merge commits and
persistent branches. Do not rebase or recreate branches to make history look tidy.

**Main is protected. Dev is intentionally unprotected at the user's explicit
request.** This overrides the guide's original proposed dev protection. Mahrukh
agreed to deferred batch review so Shayan can continue and merge dev PRs without
waiting every time. Record review as pending until it genuinely happens. Her
agreement to the plan is not a fabricated GitHub approval. Final main release
requires actual required checks/reviews and both humans' readiness approval.

Known checkpoints (historical, not necessarily current HEAD):

| Checkpoint | Known evidence |
|---|---|
| Main seed | fa3bafa; no demonstrated final release yet |
| Phase0 | PR2 and PR3 merged into dev |
| Phase1 | PR5 merged into dev |
| Phase2 | PR7 merged into dev |
| Phase3 | PR9 merged into dev |
| Phase4 | Issue10, PR11 merged into dev |
| Phase5 initial platform | PR12 and subsequent CI fixes merged by user |
| Owned replay delivered | aae21b439d78b5de2352a5b10643fe5b5124cf98 |
| M2 source merged | dev46e19ac; member-1 integration mergecc3c07a |
| First bridge source | 8e05c96, PR23, merged and synced at1cee418 |
| Atomic call-ledger source | Human reported commit/push done; new SHA not supplied |
| Current provider wiring/context.md | New local edits; not yet committed/deployed |

Do not run Git to fill the unknowns yourself. Ask for targeted human `git status`
and branch/SHA output when needed; never infer a merge from an open PR screenshot.

## 6. Environment and terminal navigation

- Windows11, PowerShell5.1, Python3.12 virtualenv `.venv` in this repo.
- Node26.13.1 / npm11.20 in the observed environment.
- Docker Desktop Linux containers, Docker29.9.3, Compose5.7.
- kubectl1.36.1; Minikube1.39, profile/context **scd**, Docker driver, Calico.
- Cluster observed Kubernetes1.37/containerd2.3.4, 4CPU and6144MiB.
- Laptop has16GB RAM; Docker engine previously exposed8CPU/~7.6GiB.
- Prefer one heavy workload at a time; don't run Compose, full Minikube builds
  and training peaks together. Do not erase working data to reclaim RAM.

Native Python commands use the correct path, with the dot and backslash:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The user once typed `..venv`, causing a PowerShell module error. Do not repeat it.
Fresh PowerShell/VSCode restart may be needed after installing a new executable
because older terminals retain the old PATH.

Application entry points:

- Compose UI: `http://localhost:8080`.
- Minikube ingress: `http://127.0.0.1` with the human's tunnel kept running.
- Jenkins: `http://localhost:8081` with a separate human port-forward kept running.
- A terminal running tunnel/port-forward is occupied; give new commands in a
  different terminal with a prompt. Ctrl+C stops that forward, not the cluster.

Human-only stop/resume examples (give only when appropriate):

```powershell
docker compose stop
minikube stop -p scd
minikube start -p scd
kubectl --context scd -n cicd port-forward svc/jenkins 8081:8080
minikube -p scd tunnel
```

Docker Desktop can be quit through its UI when no workloads are needed. Do not
recommend Docker down -v, Minikube delete or database volume deletion.

## 7. What Member 1 has actually implemented

### Accounts, persistence and UI

Opaque HttpOnly sessions (`scd_session`, Path/api), scrypt passwords, CSRF and exact
Origin/custom client headers. Owner checks and expected-version/CAS checks apply
to saved data. PostgreSQL app schema is `scd_app`; app Alembic version table is
`scd_app_alembic_version` to avoid collision with partner knowledge migrations.
Migrations0001profiles,0002accounts and0003workflows exist.

UI is React/TypeScript. It supports profile, discover, validate and history,
immutable idea revisions and workflow actions. Phase4 UI had19passing tests.
Do not claim a new UI test result without running it. Some legacy Phase2 saved
drafts appear as CLARIFYING/Pending runs; those are distinct from executed M3
workflows. Do not clear the user's database to hide an old draft.

### Deterministic verdict engine

Six dimensions: demand_pain, competition, differentiation, feasibility, risk,
learning. Uses exact Fraction arithmetic for boundaries, tested gates, unique
supported-objection adjustments,14sensitivity scenarios, bounded minimum what-if
search and goal-specific JSON rule ConfigMap. Default thresholds GO70 / NO50,
first-five floor1.5, confidence threshold.5; inspect source for exact gate order.

Rules live in `services/verdict/config/verdict.json` and
`k8s/base/verdict-rules.json`. `eval/verdict` provides calibration tools. Config
version `verdict-defaults-v1` is a default, not evidence of human calibration.

The repeated **70.5 / GO / BORDERLINE** result comes from an explicitly synthetic
arithmetic fixture. It is not real model quality. Same synthetic scores after a
scope revision are expected until live evidence/model integration is enabled.

### Workflow engine and storage

M3 uses SQLAlchemy transactions, PostgreSQL row locks, SQLite serialization for
tests, durable run/event/reservation/mutation/trace-outbox records. Never hold a
DB transaction during network I/O. States include CLARIFYING, RETRIEVING, SCORING,
CRITIQUING, DECIDING, WAITING_APPROVAL, COMPLETED, FAILED and CANCELLED.

Five resources: requests, tokens, pages, steps, cost_usd. Parent operation grants
are run/owner/operation/reservation/token scoped; only token hashes persist.
Claim happens before execution. Duplicate claims cannot redispatch. Uncertain
calls retain resources for reconciliation, not blind refunds. Actual overages
are retained and block more work. Idempotency keys prevent duplicate mutations.

Public gateway routes are under `/api/workflows` and `/api/discover`; M3 uses
`/runs` internally. Legacy `/api/runs` is Phase2 draft storage and must not be
silently mistaken for the newer workflow execution route.

Progress uses persisted SSE cursor `runid:sequence`, Last-Event-ID reconnect and
bounded streams plus UI polling. M3 cache reuse is scoped by owner/profile/idea,
snapshot/model/rubric/prompt/config and short TTL. Challenges start from original
scores with cumulative supported objections. What-if scope changes are rescored
and saved as new idea versions, never applied as user-suggested scores.

M8 runs at most3debate rounds, with citation validation and all surviving ideas
going through validation. Owned development deployments remain explicit replay.

## 8. Jenkins/platform: real success and limits

There is a real Jenkins instance in Kubernetes. Controller2.580.3-jdk21 has
zero executors. Permanent Linux agent **scd-linux**, one executor, is online.
The agent pod has agent + privileged Docker-in-Docker builder containers; no host
Docker socket. Controller and agent are in cicd with separate PVCs/policies/RBAC.

Previously fixed failures include:

- DIND tried binding wildcard and loopback2375; now explicit dockerd loopback.
- Wrong agent secret caused WebSocket handshake failure; human corrected it.
- Jenkins branch guard used an absent env variable; now uses SCM checkout result.
- Old UI/Python image vulnerabilities; owned images remediated without disabling
  the HIGH/CRITICAL scanner gate.
- Absolute Kustomize overlay resources rejected; rendering now uses relative paths.
- CI used the wrong UI Service address/port; correct cross-namespace base is
  `http://ui.idea-validator.svc/api` (Service80, target8080).
- Redis needed startup time; startup probe added.
- Failed rollback could not delete its named release receipt ConfigMap; scoped
  RBAC changed. This fix is not itself proof of a successful controlled rollback.

Jenkins validates dev/main source, runs offline tests/lint/mypy/UI build, builds
sequentially, scans **all** images before any push, tags full40-character commit
SHA, records OCI digests, stages migrations/rollouts and authenticated smoke.
It retains artifacts and fails on broken promotion/rollback. Validation-only and
intentional-negative controls exist. Dev polling/nightly use Pakistan timezone;
nightly real full evaluation/baseline still needs genuine partner assets.

Known real success:

- Validation green/failing/green builds **2/3/4** recorded.
- Actual owned-replay registry publication/deployment passed at
  **aae21b439d78b5de2352a5b10643fe5b5124cf98**.
- Six matching owned image digests and authenticated workflow/SSE reconnect passed.
- Smoke used6requests,0model tokens,6steps,$0. Eight observed HTTP requests had
  median45.57ms, p95/max1828.76ms; workflow2351.71ms. These are smoke observations,
  **not** a load test or model benchmark.
-12actual idle CI resource snapshots exist. Peaks aroundcontroller692.51MiB,
  agent519.30MiB,builder39.84MiB; these are idle, not build/startup peaks.

Important receipt files:

- `docs/evidence/phase-05-delivery.json`
- `docs/evidence/phase-05-image-manifest.json`
- `docs/evidence/phase-05-authenticated-smoke.json`
- `docs/evidence/phase-05-jenkins-delivery-success.json`
- `docs/evidence/phase-05-jenkins-validation.json`
- `docs/evidence/phase-05-jenkins-negative.json`
- `docs/evidence/phase-05-resources-cicd.json` and its summary

Application defaults and full handoff requirements are in `config/platform.json`,
`scd_shared/platform.py`, `scd_shared/delivery.py` and
`scripts/platform_delivery.py`. Full mode requires **config/member-2-platform.json**;
it was absent at last inspection. `config/nightly-baseline.json` was also absent.
Do not forge acknowledgements, write passing gate reports manually or change
owned-replay into an asserted full acceptance.

Owned app Python images were moved to python3.12.16-alpine3.24 with binary wheels
and patched packages. UI uses nginx-unprivileged1.30.8-alpine-slim with patched
Alpine packages. Partner image bases/packaging still need review/remediation.
The dev-only checker image still uses3.12.14-slim-bookworm; do not confuse it with
application image provenance. See actual Dockerfiles and scan artifacts.

## 9. What Mahrukh is doing, and what is still missing

Mahrukh pushed code for scouts, tools, KB/ingestion, trends/rubrics/critic,
training/export/scorer, validators/AgenticOps, CI/evaluation and report sections.
Her code was merged into dev and into Member1's checkout.

The user first believed only screenshots were left. We inspected source/artifacts
and asked him to verify. He then relayed explicitly that **real ingestion,
training/export, collected cards and human-checked train/held-out datasets were
not done yet**. He says **she is doing that now**. Await genuine artifacts/results;
don't repeatedly ask whether she has installed tools or make him fix her laptop.

Required real handoff, still not supplied at this checkpoint:

1.1,500+useful deduplicated real cards across HN/GitHub/Stack Exchange, with
   URLs/source dates/licenses/provenance and snapshot manifest/counts.
2. Grouped data splits with **>=300training rows after splitting** and
   **>=60human-checked held-out examples**, both humans independently reviewing
   **>=30each**. Real correction/reviewer records; no AI signatures.
3. Actual QLoRA/LoRA training logs, pinned base commit, settings/seed/loss,
   adapter and merged/exported GGUF manifest/checksum and accessible artifact.
4. Retrieval evaluation using human queries, plus base/tuned/hosted comparison
   on exactly the same untouched held-out data, raw outputs and failures.
5. Dataset/training ideas must not leak from verdict tuning or holdout ideas.

Known source limitations that a new assistant must not overlook:

- `jobs.ingestion` requires input cards; setting target1500does not collect them.
  Scouts currently collect small pages; proper bounded pagination/collection is
  still needed for that scale. Keep source attribution, especially Stack Exchange.
- KB currently reads a file snapshot and uses deterministic hashed64-dimensional
  features/RRF/reranker code. Do not call it a verified learned embedding model or
  a deployed pgvector retrieval pipeline. Readiness may overclaim dependency state.
- M2's retrieval job derives a query from the first card: smoke, not the required
  human query benchmark. `docs/report/member-2-sections.md` has pending live results.
- `jobs/finetune/export.py` asks forq8_0while planned filename suggestsq4_k_m.
  Fix format/provenance honestly before claiming a particular quantization.
  A mutable base revision `main` is not an immutable training commit.
- Scorer Dockerfile lacks the actual llama_cpp dependency; model file presence
  is not proof of loading a genuinely fine-tuned model. Several partner Dockerfiles
  omit imported shared packages/rubrics. A model manifest needs training provenance.
- `_load_local_gguf` has a global cached model; review artifact/cache identity
  before supporting runtime model replacement. Tests currently use fake models.
- The local context window is1024tokens. Check actual prompt size with the real
  tokenizer/chat template and bound retrieved context before enabling real runs;
  long evidence envelopes may exceed that window. Do not silently drop citations
  or treat a failed native attempt as a successful trained-model demonstration.
- Partner Kubernetes workloads, policies, asset PVC/import and job wiring/full
  handoff are not yet demonstrated. Code merge alone did not deploy all modules.

## 10. Integration batches: precise source status

### A. First bridge batch — merged through PR23

- `scd_shared/partner_protocol.py`: fixed settlement destination, scoped
  WorkflowDispatch, claim-before-execute and settle-on-success; uncertain outcomes
  do not get invented zero receipts.
- KB `/workflow/search` maps real snapshot search output to M3 protocol.
- Analyst `/workflow/gaps` checks snapshot and filters citations to retrieved IDs.
- AgentOps `/workflow/traces` atomically deduplicates immutable redacted event
  files by trace ID, accepts identical retries, rejects conflicting content.
- Removed M9's fake estimated effort equal to75%of user capacity. Effort now
  comes only from a finite numeric feasibility feature; otherwise it is unknown.
- Expanded Linux checker to all partner services/jobs/rubrics.
- Actual result156offline tests/Ruff; human mypy109passed. Not live acceptance.

### B. Per-call budget ledger — user reported committed/pushed

- `contracts/workflows.py`: ReservationCall / ReservationCallSettlement.
- M3 `/internal/reservations/authorize-call` and `/settle-call` inside a previously
  claimed parent operation. PostgreSQL row transaction serializes all attempts.
- Calls reserve at least one request. Duplicate authorization cannot dispatch
  twice. Used + held resources cannot exceed parent allowance. One parent step
  is reserved separately. Expired/forged capabilities are rejected.
- Uncertain calls retain held allowances. Duplicate identical receipts are
  idempotent; conflicting receipts rejected. Actual overages fail the run.
- Final operation usage must equal settled call totals plus one operation step.
- The ledger remains in private reservation JSON through output publication;
  operation readers unwrap actual output. No new persistent migration required.
- Actual162tests/31.97s/Ruff; human Linux mypy109passed. Sanitized receipt:
  `docs/evidence/phase-06-budget-typecheck.json`.

### C. Current provider wiring - checks passed, local edits awaiting commit

- New `scd_shared/spending.py`: fixed-destination authorizer/receipt session,
  exact usage accumulation and SpendingError. A lost/unknown receipt stops retries.
- `partner_protocol.py` now maps dependency receipt errors safely to403/409/503
  and supports dynamic final actual usage for model-backed operations.
- New `services/scorer/src/reserved_inference.py`: serial CPU queue, native
  inference authorized before generation, reserves1024tokens (llama.cpp n_ctx),
  settles actual model usage counters; fallback passes the same parent grant toM5.
- `/score` requires a reservation for real service inference. Fixture-only old
  scaffold test remains explicit. Pure offline scorer tests can inject callbacks.
- Scorer rejects model/rubric/prompt provenance spoofing. SpendingError is not
  swallowed by schema retry/fallback loops.
- New `services/tools/src/hosted.py`: only configured model, sanitized model ID,
  explicit human free-tier/billing-disabled confirmation, bounded streaming
  response, separately authorized countTokens and generateContent calls.
  Input count + output cap must fit both8192attempt limit and parent allowance.
  Actual totalTokenCount is required; missing usage is never interpreted as zero.
- M5 `/llm` requires a reservation and matching operation/task before real calls.
  `.env.example` adds **HOSTED_FREE_TIER_CONFIRMED=false**. Do not silently enable
  it or read/write the user's private.env. No paid usage is authorized.
- M9 `/workflow/{agent}` maps each exact agent to scorer dimensions, passes grant
  and version metadata, totals settled usage and settles the parent operation.
- M3 live scoring allowances account for2native attempts plus hosted count and
  generation per dimension. A higher ceiling causes WAITING_APPROVAL through the
  existing gate; it does not silently increase the user's chosen caps.
- Live operation timeout now240s (internal request235s), grant lifetime300s,
  lease600s. Replay stays35s. These bounds need real CPU performance verification.
- New tests exercise real M9/M10/M5/M3 HTTP routes and the ledger with fake
  provider/model responses: success, charged JSON retries/fallback, denied budget,
  unknown outcome with retained allowance. Separate tests cover missing grants,
  free-tier/model configuration, missing usage/timeouts and provenance spoofing.
- Focused40tests and full177tests pass; Ruff passes. **Not yet deployed, not proof of live model
  quality or actual provider quota behavior.**

External API details checked against Google's official token-counting and
generateContent docs during implementation:
`https://aistudio.google.com/docs/tokens` and
`https://aistudio.google.com/api-reference/generate-content`.
These docs do not prove this user's quota, billing setting or API success.

## 11. Still-open integration work: do not lose these gaps

Read `docs/handoffs/integration-remaining-work.md` and current source before acting.

1. Finish verifying batchC, update notes/check records, get human final Linux
   checker output has now passed112files; next is targeted commit/push/PR into dev. No deployment yet.
2. M9 `/capabilities` still needs genuine artifact/snapshot/rubric/prompt provenance
   and actual model readiness. M3 LiveProvider rejects missing or non-fine-tuned
   capabilities. **Do not invent fine_tuned=true to get around this gate.**
3. Critic `/workflow/critic` adapter is still missing; existing `/check` uses a
   different schema. Include supported, evidence-backed objections/challenges.
4. M5 `/workflow/ideator`, gap_analyst and skeptic adapters still missing. M8's
   live route forwards there. Debate context also needs correct run/owner scope;
   M3 currently passes a different debate envelope from the common scoring context.
5. M5 source-fetch path has separate gaps: reservation currently unused there,
   buffering-before-size-check and declared but unenforced host throttling.
   Provisioning ingestion is not an excuse for unbudgeted runtime external calls.
6. M13 aggregate metrics/replay read old JSONL traces, but first-batch workflow
   outbox uses workflow-events files. Connect them without duplicate counts.
7. Real artifact integrity/load checks, packaging/pinned llama.cpp binding,
   complete partner images and full K8s/job/import/schedule configuration.
8. Full predeployment handoff/config/report inputs and actual CI checks. Preserve
   scanner gates, branch guards, private credential handling and rollback safety.
9. Human actual full deployment/smoke/traces, non-M5 egress denial paired with
   allowedM5, real resources/startup/build peaks, Cron/manual jobs, controlled
   rollback with restored image receipt and working smoke. Keep demo data intact.

## 12. Verification record and how to run checks

Already observed offline checkpoints:

| Source stage | Actual result |
|---|---|
| Combined M1/M2 baseline |149tests20.96s, Ruff, human Linux mypy108 |
| First bridge batch |156tests26.84s, Ruff, human Linux mypy109 |
| Atomic per-call ledger |162tests31.97s, Ruff, human Linux mypy109 |
| New provider wiring focused |40tests5.82s, Ruff; real routes/fake providers only |
| New provider wiring full suite |177 tests passed in66.09s, one existing Starlette warning |
| New provider wiring Linux typecheck |Human confirmed PASS on112source files |

One existing warning is Starlette/httpx TestClient deprecation, not an invented
missing dependency fix request. Do not install packages merely to suppress it.

Assistant-permitted offline Python checks from repo root:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check contracts scd_shared services eval tests scripts/platform_delivery.py scripts/smoke_http.py
```

Human-only Linux checker (use after final source changes, stop on first error):

```powershell
docker build -f infra/typecheck/Dockerfile -t scd/typecheck:integration .
docker run --rm --network none --read-only --tmpfs /tmp scd/typecheck:integration
```

The **last supplied output** is `Success: no issues found in 112 source files`
for batchC, including spending.py / reserved_inference.py / hosted.py.
Ask for the final line, not a whole repeated install log. Don't disable Windows
Application Control and don't run Docker on the user's behalf.

Tests do not prove deployed HTTP, actual loaded model, live provider usage,
real source counts, human judgement or phase completion. Save separate receipts.

## 13. Phase 6 joint evaluation and Phase 7 final deliverables

Mandatory work still includes real retrieval evaluation, base/fine-tuned/hosted
comparison, independent human labels and verdict calibration. Tune only the
tuning split; evaluate untouched holdout separately. Report both confusion
matrices and harmful false-GO counts. Synthetic arithmetic cases cannot substitute.

Run full U1–U10 on the real dev deployment, fresh versus cached cases, failures,
caps/approval/decline, challenges/rescored versions, trace correlation, security,
restarts and model persistence. Complete intentional conflict/CI failure and
recovery evidence. Every required row in requirements-matrix needs actual evidence
or an explicit unresolved blocker. Do not claim submission readiness if mandatory
training/corpus/acceptance remains missing.

Phase7: integrate a **<=10-page PDF report excluding screenshots**, real architecture
figure/metrics/design choices/limitations, separate captioned evidence appendix,
README with reproducible setup/artifacts,>=3ADRs, specific AI-use log, real signed
contribution hours/reviews. Member2 report sections exist but pending result cells
must stay pending until actual runs. Never invent equal hours or sign for anyone.

Prepare `docs/demo/whole-system.md`, Member1 cheatsheet,5–8minute demonstration,
troubleshooting and>=15viva questions. Both should understand both roles. Keep an
explicitly labelled replay fallback for free-service outages after honest real
acceptance; fallback is not a replacement for completing the required real work.

Final release: member PRs into dev, freeze/review/audit, **both humans approve
readiness**, final dev→main PR/merge commit with real checks/review, Jenkins exact
new main SHA, final smoke/U1–U10/evidence. Record accepted dev/released main SHAs.
Do not automatically submit or fabricate the release approval credential.

## 14. Existing human queries and early evidence — preserve exactly

Do not edit these ten AI-assisted, user-submitted, relevance-confirmed strings
unless the user explicitly requests a change. They are not independently authored
human gold labels. Worksheet: `docs/handoffs/retrieval-query-worksheet.csv`.

1. how to break down software project into parallel tasks
2. best zsh plugin and theme manager
3. cli tool to reduce llm token usage coding
4. rewrite messy code or ship mvp first
5. online whiteboard hand drawn style diagrams
6. software project behind schedule unstable what to do
7. floor plan as code export svg dxf pdf
8. nixos fleet management tool for multiple machines
9. cms alternative to wordpress written in rust
10. scheme vs common lisp real world developer experience

Phase0 had15real source samples,5eachHN/GitHub/StackExchange; snapshot:
`c3123faf856e0955bc3898be8ee22fb2c04bfaa4f9b3eda50f25d669d4147e65`.
These15samples do not satisfy the1500corpus requirement.

Hosted provisioning preflight succeeded with the user's verified free-tier
gemini-3.5-flash-lite:4input+2output=6tokens,11285ms. At that earlier checkpoint
quota screenshot showed15RPM/250kTPM/500RPD. Quotas can change; verify before use.
This was **Phase0 human provisioning**, notM5 runtime/integrated acceptance.

Colab GPU probe showed **TeslaT4,15360MiB**. That proves allocation only, not
training, adapter export, model quality or current GPU availability.

## 15. Screenshots and communication preferences

The user saves screenshots in a separate local folder and explicitly plans to
copy them into the project near the end. Respect that. Record inspected chat
screenshots separately from files actually present under docs/evidence. Don't
claim a PNG exists in the repository just because it was shown in chat.

The user is a beginner with infrastructure. Explain in simple English and name
which terminal and working directory. Keep commands short; no if blocks. Tell
him whether to leave a tunnel running or use another terminal. Avoid repeated
permission loops, huge logs and promises that every next Jenkins run will pass.
Give useful work while Mahrukh handles her own artifact tasks. No need to wait
for her laptop setup to implement independent Member1 fixes.

## 16. Immediate next assistant actions

Latest user steering: Mahrukh is still completing her part; Member1 asked what
can be finished independently. We requested the final provider-wiring Linux
checker result; the human supplied a PASS on112source files. Do not change more backend source during
that check and then misattribute its result to a later snapshot. Reviewed the
existing rollback/runbook and AgentOps/critic interfaces read-only. Independent
next priorities after saving this batch are critic/debate/trace integration,
reviewed controlled rollback tooling and owned runtime resource evidence, then
report/demo material with missing real metrics visibly pending. Corpus, training,
joint labels and real model comparison remain genuine dependencies. No new
runtime command, artifact arrival or partner completion was reported.

1. Provider-wiring full offline suite has now passed177tests in66.09s; progress,
   demo and AI-use records reflect it. The updated human Linux checker is still
   now confirmed PASS on112source files. Save/commit/push the tested batch next.
2. Review the new source for consistency and security. Any remaining fix is still
   inside authorized integration. Run meaningful bounded offline tests only.
3. Ask the human for the final updated Linux checker, after source is final;
   last109pass belongs to older code. Record genuine output before committing.
4. Ask for human branch/status output and give targeted staging/commit/push
   commands including context.md and new provider files. Don't stage private.env,
   model weights or unrelated partner work. Confirm the dev PR/merge separately.
5. Continue open protocol/deployment work while Mahrukh prepares actual assets.
   Request the genuine artifact paths/manifests when she reports progress, not
   an assertion that only screenshots remain. Do not invent completion.
6. Keep this file current after each meaningful checkpoint, preserving concise
   historical references and clearly identifying current uncommitted work.

Suggested message when switching assistants:

> I am Member1. Read context.md, the master guide, applicable AGENTS.md and the
> teacher PDFs. Continue the existing Phase6 integration from the current files.
> Respect the human-only command boundary, preserve our data/branches/queries,
> verify current edits before deployment and keep context.md updated. Do not
> claim the corpus, trained model, human labels or final release are complete
> without actual evidence. Explain next steps in simple English.
