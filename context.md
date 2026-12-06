# Project continuation context - merged report and integration

## Current synchronized source checkpoint - 2026-12-06

Human output confirms report and Member 1 integration merged into dev and the
local/member-1 branch fast-forwarded and pushed to 2f8c41f. The human query
origin/dev..member-1 returned no commits. Merge conflicts are resolved and that
merge is complete; the older merge-pending record below is historical.
Assistant checked this combined working source offline: pytest 208 passed,
1 existing FastAPI/Starlette client deprecation warning in 39.47s; Ruff passed
for contracts, scd_shared, services, eval, tests and the two CI Python scripts.
No current-source Docker typecheck, deployment or live acceptance was run here.
The Word backup remains untracked. This context update is a local documentation
edit after synchronization. Do not equate passing offline checks with completion
of missing corpus/model/calibration/runtime requirements.

## Active merge checkpoint - 2026-12-06

The human reports the report branch merged into dev. Supplied output identifies
origin/dev as c06ecb6 and member-1/origin/member-1 as 7d49994 before this merge.
The human moved the locked leftover DOCX to fieldnote-report-local-backup.docx;
keep that local backup untracked. The merge of origin/dev into member-1 stopped
on four documentation conflicts. Assistant resolved their file content, preserving
both report and integration records. Human staging, merge commit, push and the
member-1-to-dev PR are still pending. The later push saying Everything up-to-date
did not complete the stopped merge.

The integration commits are 13250ee (ledger), 8e8b994 (provider budgets),
549b260 (critic/trace), 70c76bf (discovery/rollback), plus 04339cb (notes).
Historical source-specific test counts below must not be treated as a new pass
of this combined source. No live deployment, model artifact arrival or final
project acceptance has been established. No assistant Git commands were run.

## Report handoff retained from dev

# Project continuation context - current main and report

Updated: 6 December 2026, Asia/Karachi. This is the living handoff for a new
assistant. Keep it current after each meaningful result. New observations below
supersede older progress entries only within their explicitly stated source scope.

## 1. People, deadline and current request

Member 1 is Shayan Tariq, roll 24I-3024, GitHub Shayan-Tariq185. Member 2 is
Mahrukh Masroor, roll 24I-0778, GitHub mahrukh-m. Member 1 reported approximately
25 actual hours for each. Mahrukh must confirm her estimate and both humans must
review and sign their own contribution declaration. No signatures are generated.

The user says submission is due 6 December 2026 at 9pm Pakistan time. He first
asked for independent integration while Mahrukh prepared data/training. He then
reported that she had merged her work into main, pulled that source locally, and
requested the completed report and captioned evidence using his screenshot folder.
The report is now formatted; missing mandatory project evidence remains explicit.

## 2. Workspace and strict action boundary

The authoritative clone is SCD-Project/ within the shared Project workspace. The
parent contains historical planning copies and an accidental Git repository. Do
not stage, reset, delete or otherwise manipulate parent Git. Read applicable
AGENTS.md, SCD_Member_1_Master_Guide.md and both teacher PDFs in reference/.

Assistant may edit code/docs and run bounded offline local tests. ALL Git/GitHub,
installs, Docker/Compose, Jenkins, kubectl/Minikube, downloads, ingestion, hosted
calls, training and persistent migrations are HUMAN-RUN. Do not use wrappers,
other tools or browser automation to evade that boundary. Give short PowerShell
commands without if blocks, stop on errors, and never infer a pass from a command
that was merely suggested. Never read .env, Secrets, tokens or kubeconfig.

Native mypy is blocked by Windows Application Control; human-run Linux Docker
checking is the established alternative, without changing Windows security. No
paid API/GPU/billing upgrade is authorized. Main protection was reported by the
user; dev was intentionally left unprotected. Mahrukh agreed to deferred batch
review, but that is not a formal review record. Preserve all ten existing query
strings. Mahrukh handles her own laptop/setup. User prefers plain English and
short steps, frequent progress updates and no repeated permission loops.

## 3. Git facts actually supplied by the human

User fetched origin, switched member-1 to local main and fast-forwarded fa3bafa
to26a430e without conflicts. git status --short was empty immediately after that
update. Member-1 was preserved. Assistant ran no Git operations. Report/document
edits described below were made afterward and now create local changes.

Human supplied a partial git log --all excerpt. Pager repetitions were removed
into docs/evidence/report-history-excerpt.txt, retaining47 unique entries:

-26a430e: Mahrukh merged PR27 from dev into main.
-8fef0bf: merged PR26 from member-2;69e976b: integrated report draft.
-4e2c593: model manifest;0ddb647/325f1b4: training compatibility fixes.
-5de3c1a: retrieval worksheet; b11b50e: CI fixes.
-1cee418: member1 PR23;8e05c96: first workflow/trace protocol bridge.
-Later member-ref work includes13250ee (per-call ledger),8e8b994 (provider budgets),
 549b260 (critic/trace),70c76bf (discovery/controlled rollback),04339cb (notes).

The all-refs log includes commits outside main and does NOT prove those later
member1 changes reached main. Current main runs157 tests, whereas the later
member snapshot ran207. Reconcile actual branch contents using human-supplied
outputs before merging/reverting/cherry-picking. No exact-main deployment, formal
review or submission is inferred from the main merge. Commit timestamps do not
measure hours, and a merge author is not automatically a reviewer.

## 4. Verified software and older runtime evidence

Current pulled source: assistant ran .venv/Scripts/python.exe -m pytest -q:
157 passed in25.73s, with one installed FastAPI/Starlette HTTP-client deprecation
warning. No model, provider, cluster or persistent migration was run.

Historical different member snapshot:207 backend tests and human Linux mypy113
passed for discovery/rollback source. Do not attribute that to current main.
Its checker image manifest-list SHA256 was
432763d8106a89f78c0c36ae11ca4b229a8347e226cf520fae04ad703c68617b.

Existing real owned Jenkins dev delivery receipt:
aae21b439d78b5de2352a5b10643fe5b5124cf98; PASS; mode owned-replay;
rollback NOT_REQUIRED; live_acceptance=false; six owned application images.
The authenticated replay/SSE smoke recorded6 simulated requests,0 tokens/pages,
6 steps and$0. Eight HTTP observations had median45.57ms and p95/max1828.76ms;
workflow elapsed2351.71ms. These are smoke observations, not load/model benchmarks.

Jenkins builds2/3/4 at052aba9 show green / expected red / green. The red build
intentionally passed invalid-sha to a pre-delivery guard, which stopped delivery.
That proves a stopped gate, not a restored post-deployment rollback. Twelve idle
CI samples per container recorded peaks: controller692.51MiB/14.16m CPU;
agent519.30MiB/22.64m; build daemon39.84MiB/18.42m. No build was running. These
cannot establish startup/build/inference peaks or final resource guarantees.

No runtime release of exact main26a430e is supplied. Pulling source does not
update existing containers. Full live U1-U10, paired policy enforcement, real
rollback, nightly evaluation and final main smoke remain unverified.

## 5. Data/model facts after pulling main

Saved retrieval sample:11 indexed cards (5 GitHub,5 Stack Exchange,1 Hacker News),
30 chunks,4 duplicates dropped from15 samples. Snapshot:
158be44db886d9ec748e9d52d04c4495ace922dcbc8a8a9aeb138a44166e5c60.
Twenty worksheet queries at k5: keyword Recall.80/nDCG.7815; hashed dense.75/.5948;
hybrid with reranker.75/.7500. Hybrid did not outperform keyword. No completed
full1,500-card corpus receipt exists in the inspected evidence.

Current retrieval uses deterministic64-dimensional hashed n-gram features, RRF
and coverage/title/phrase reranking. Do not describe this as a measured learned
embedding/cross-encoder or verified active pgvector search.

Data files were locally counted:356 training rows,59 validation,65 test =480.
Manifest claims80 ideas; human_checked=0. Chat-format rows omit idea_id and human
review metadata. Exact normalized idea-text and first60-character overlaps across
splits were0. This does not prove semantic independence or recover grouping IDs.
Retain original source grouping and signed reviews before quality claims.

GGUF manifest checksum:
ddf87f150e3f4f9cb1582719f5c1ee15fc9c7529a7fbfb4de6e9ecda3de38686.
The GGUF file is absent locally, so checksum/quantization were not independently
verified. Base revision is mutable main. The q4_k_m filename conflicts with
export.py requesting q8_0. Partner narrative reports a two-step smoke loss3.0856
and export, but raw training log and cited Colab image are absent here. Treat
that narrative as attributed, not independently verified full training.

No paired base/fine-tuned/hosted comparison, native validity metrics or actual
negative case is supplied. Independent human checks and verdict calibration
labels/matrices are also absent. Model artifact metadata is not model accuracy.

## 6. Report and submission artifacts created locally

Used installed bundled ReportLab, Pillow and pypdf, with Poppler renders. No
packages were installed. PDF skill used; pages were visually checked for layout.
The final core report is10 pages. The screenshot appendix is24 pages and contains
all21 original Member1 screenshots; it is outside the core limit. Construction
records are5 pages, including three one-page ADR summaries and an unsigned table.
The standalone signature PDF was removed at the user's explicit request. The
contribution table remains in the construction records.

Files under output/pdf/:
- fieldnote-final-report.pdf
- fieldnote-evidence-appendix.pdf
- fieldnote-construction-records.pdf

Editable prose: docs/report/final-report.md. Reproducible PDF content/layout:
docs/report/build_report.py. Editing Markdown alone does not rebuild the PDF.
Update genuine results in the builder and regenerate. Supporting audit files:
report-data-audit.json, report-build-checks.json, screenshot-index.json and
evidence-checklist.md. Three compact ADRs also exist under
 docs/decisions/report-summary-*.md, using Guide Section11 fields. The six detailed
ADRs and full chronological docs/ai-usage-log.md remain available. Contributions
now use supplied rolls,25-hour estimates and actual history examples.

The report covers logical architecture, workflows, deterministic gates and goal
weights, confidence, all14 sensitivity scenarios and the70.5 worked example;
actual sample retrieval results (including hybrid's negative result), data/config/
manifest limitations, explicitly unmeasured model/calibration tables, AgenticOps,
platform observations and accountable construction history. No metric, review,
signature or acceptance result is invented to fill a missing cell.

These are local report/document edits after the clean main pull, NOT assistant
commits or pushes. Preserve them. Do not claim the working folder is now clean.

## 7. Screenshots and missing evidence

SCD Project Pics Member 1/ now holds21 PNGs. All were visually inspected, left
unaltered and hash-indexed. Timestamp values come from filenames, not independent
verification. The preflight key is masked; no exposed credential was identified
in these selected images. Do not count images referenced only by a document name.

Available: saved profile (E12), Jenkins green/red history (E06/E07), partial owned
pods/rollout, replay budget approvals/verdict/history/comparison/challenge input.
Captions distinguish early defects and fixtures: one old history capture labels
both revisions Version1; scope-edit v2 is not proof of an applied minimum what-if;
UI activity is not a correlated M13 trace; the CPU-selected Colab menu proves
neither GPU allocation nor training; old PR screenshots show0 checks/no reviews.

See docs/report/evidence-checklist.md for missing/partial E01-E25 items: protected
main settings, required PR checks, resolved conflict PR, Actions green/red, all
full-module pods, exact rollout/restored rollback, paired NetworkPolicy, live
Discover/verdict/challenge/what-if v2/thin-evidence, trace/dashboard/drift,
retrieval-result screenshot and model comparison. Partner draft cites e4.png,
allcheckspassed.png,e21.png,training_evidence(colab).png; those files are absent.
If a genuine partner folder or raw results arrive, inspect and incorporate them,
update measured tables and captions, then regenerate. Never synthesize a screenshot
of an operational check that did not run.

## 8. Next actions and limits

Final visual inspection passed for all PDFs; source-image hashes and PDF page counts/checksums were rechecked. Share report links. Both humans
must review and sign the contribution sheet. The user performs Git workflow;
use an appropriate documentation branch/PR rather than direct protected-main push.
If more evidence arrives, update real results and this context. A formatted report
is not a declaration that every mandatory requirement is satisfied.

Before further deployment work, reconcile member1 integration commits with main.
Actual corpus/model provenance, signed checks, live acceptance, policy/rollback,
calibration/model evaluation and main-release evidence remain separate tasks.
No assistant infrastructure command or automatic submission is authorized.

## Report publishing checkpoint

The human created docs/final-report from the pulled main snapshot. Supplied git status shows the report/docs/context edits, screenshot folder and output PDFs awaiting staging. No commit, push or report PR merge has yet been confirmed. Next: targeted staging, whitespace check, commit/push this branch and a protected-main PR. No assistant Git commands were run.

PDF staging correction: Git classified text-like PDFs as text and reported PDF-format whitespace. Added *.pdf binary to .gitattributes; PDF bytes were not edited. Removed the extra trailing blank line from this context. Human must restage these files and repeat the staged whitespace check.

## Signature file removal

Member 1 requested removal of the standalone signature file. Deleted only
output/pdf/fieldnote-contributions-to-sign.pdf and stopped its generation in the
report builder. Updated active download references and checks. The three other
PDFs are unchanged; the contribution table remains. This is a user preference,
not a claim that the teacher changed the signed-contribution requirement.
Human Git staging/commit/push of this deletion remains unconfirmed.
## Latest human branch and Word report checkpoint

Human screenshot confirms current branch docs/final-report and only the two
new demo guides untracked at that checkpoint. It also confirms four commits in
origin/member-1 missing from origin/main: 13250ee, 8e8b994, 549b260, 70c76bf.
Report/signature-removal changes were pushed by the human earlier; a report PR
merge to main is not confirmed. Do not repeat the older claim that no push occurred.

Created output/docx/fieldnote-final-report.docx with native Word paragraphs and
tables, using docs/report/build_report_docx.py and the existing PDF content.
Word repagination reports ten pages; visual export/review remains pending.
No Git, installation, infrastructure or network operations were run by assistant.
The human answered "idk" about the actual GGUF location. This artifact and raw
training/evaluation evidence remain unavailable here; do not call the project complete.

## Historical detailed Member 1 integration handoff

The following record is retained for implementation detail. Its statements that
SHAs are unknown or main is still at the seed are historical; the active merge
checkpoint and newer report handoff above supersede those status statements.

# Project continuation context — Member 1

Last updated: **2026-12-06, Asia/Karachi**.

This is a living handoff for a new coding assistant opening this same repository.
The user explicitly requested an extensive context file because this conversation
may run out of tokens. Update it after every meaningful implementation,
verification, human command result, merge, artifact arrival or change of plan.
Keep current facts above historical details. Do not replace missing results with
optimistic assumptions. Never put passwords, API keys, cookies or tokens here.

## Latest checkpoint: discovery and controlled rollback, 2026-12-06

The human reported the critic/trace batch saved and pushed; its commit SHA and
subsequent dev merge have not been supplied. The discovery/rollback batch was then reported committed and pushed by the human.
Its exact commit SHA and dev PR merge are unconfirmed; deployment is still pending.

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
4. M9/M10/M5 provider wiring passed **177 offline tests**, Ruff and human Linux
   mypy on **112 source files**. The user subsequently reported commit/push done;
   the new SHA and dev merge have not been supplied. context.md was included.
5. Critic/trace batch connected M12 workflow screening, candidate-scoped abstentions,
   and M13 receipt replay/metrics: **188 backend tests in 33.37s**, Ruff,
   **19 UI tests in 4.31s**, UI TypeScript checking, and human Linux mypy on
   **113 source files** passed. Human subsequently reported commit/push done on
   `member-1`; exact SHA and `dev` merge unconfirmed.
6. Discovery/debate and controlled rollback batch passed **207 backend tests in 21.00s**,
   final-source Ruff, and human Linux mypy on **113 source files**
   (`scd/typecheck:discovery-rollback`). Human reported commit/push done on
   `member-1`; exact SHA and `dev` PR merge remain unconfirmed, and deployment is pending.
7. `context.md` and Phase 6 progress/handoff/demo notes were reconciled locally after
   that push (uncommitted doc updates).
8. The user requested independent work while Mahrukh finishes actual artifacts.
   Training, real corpus/labels and evaluations remain genuine dependencies.
   `context.md` is being maintained after each checkpoint.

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
| Provider wiring & `context.md` | Human reported committed/pushed after mypy112; SHA/dev merge unreported |
| Critic/trace batch | Human reported committed/pushed after 188 tests/mypy113; SHA/dev merge unreported |
| Discovery & controlled rollback batch | 207 tests/Ruff/mypy113 passed; human reported committed/pushed; SHA/dev merge unreported; local doc reconciliation pending |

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

### C. Provider wiring - checked; human reported commit/push done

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


### D. Independent critic/trace batch - human-reported pushed, not yet merged/deployed

- contracts/workflows.py adds WorkflowCriticReply and candidate-scoped RejectedScore.
- M12 /workflow/critic now uses the scoped parent claim and one-step receipt.
  It screens score reasons/citations and explicit challenges with the existing
  lexical verifier. Evidence containing model-directed instructions is rejected.
- M3 converts rejected candidate/dimensions to visible abstentions and clears
  rejected feasibility effort. Unknown candidate/dimension rejections and another
  run's assessment ID are refused. Rejection metadata and feedback are retained.
- User challenges need a dimension prefix and bracketed evidence IDs, e.g.
  competition: reason [evidence-id]. Unknown IDs cannot produce supported penalties;
  missing structure produces feedback rather than guessed dimensions/citations.
- This verifier checks citation validity and word overlap, NOT semantic truth.
  Its false accepts/rejects need real held-out evaluation. Do not call it a trained
  critic or claim that matching words prove a statement. UI displays the limitation.
- AgentOps history/replay/metrics now read the atomic workflow-event files as well
  as legacy JSONL. Same-run operation receipts take accounting precedence over child
  annotations so their spend is not counted twice. Live/replay receipt tokens are
  separated. Replay only reads recorded data; it does not invoke tools/providers.
- Unknown cost/quality measurements remain unknown. Per-verdict cost is null for
  workflow receipts because these events do not prove completed verdict counts.
  Metrics explicitly state that partial outbox delivery is possible and that
  latency/cache/fallback/injection observations come from legacy annotations only.
- Unsafe run IDs cannot escape the trace directory. Corrupt receipt identity fails
  rather than silently reporting zero. Tests use synthetic records and temporary DB/files.
- Actual checks:188backend tests/33.37s, RuffPASS,19UI tests/4.31s, UI TypeScript
  checkingPASS and human Linux mypy113PASS. Eleven new critic/trace tests passed.
- Files: services/critic/src/workflow.py and main/verifier; orchestrator engine;
  agentops store/main; contracts/workflows.py + generated schema; UI Workflows.tsx;
  tests/unit/test_critic_workflow.py and test_workflow_trace_metrics.py; updated docs.

### E. Discovery/debate & controlled rollback batch - human-reported pushed, SHA/merge unconfirmed

- Discovery debate bridge: `services/orchestrator/src/engine.py` passes full
  run/owner/profile/version/input/candidates context to M8; `services/ideation/src/main.py`
  implements `/workflow/{ideator,gap_analyst,skeptic}` calling M5 `/llm` and M12 `/check`,
  validates actual hosted `model_id` and known gap/evidence/proposal IDs, and settles
  observed usage even on invalid model JSON before M8 fails without blind retry or
  invented proposals. `services/tools/src/main.py` matches `task` against the reserved
  debate role. Covered by 9 offline tests in `tests/unit/test_live_debate_bridge.py`
  using mocked provider responses.
- Controlled rollback: `Jenkinsfile` adds default-false `ROLLBACK_DEMO`, restricted by
  `scd_shared/delivery.py` and `scripts/platform_delivery.py` to non-nightly,
  non-validation-only `dev` `owned-replay` deliveries with a verified prior release
  and a distinct full SHA/image set. Covered by 10 offline tests in
  `tests/unit/test_controlled_rollback.py` using a fake executor.
- Actual checks: **207 backend tests in 21.00s** (1 existing Starlette deprecation warning),
  Ruff PASS, human Linux mypy **113 source files** PASS (`scd/typecheck:discovery-rollback`,
  receipt `docs/evidence/phase-06-discovery-rollback-typecheck.json`). UI source was
  unchanged in this batch (prior 19 UI tests / TypeScript pass remain scoped to batch D).
- Not yet proven: actual `dev` PR merge, Jenkins Groovy parsing/execution, real hosted
  model debate calls, or live cluster rollback/recovery.

## 11. Still-open integration work: do not lose these gaps

Read `docs/handoffs/integration-remaining-work.md` and current source before acting.

1. Confirm exact `member-1` commit SHAs, commit the local doc reconciliation updates,
   merge the checked batches into `dev` via PR, and validate the updated `Jenkinsfile`
   with `VALIDATION_ONLY=true` and `ROLLBACK_DEMO=false` before any rollback exercise.
2. M9 `/capabilities` still needs genuine artifact/snapshot/rubric/prompt provenance
   and actual model readiness. M3 LiveProvider rejects missing or non-fine-tuned
   capabilities. **Do not invent fine_tuned=true to get around this gate.**
3. Critic adapter, candidate-scoped abstentions (batch D) and the M3/M8/M5/M12 debate
   bridge (batch E) are implemented and unit-tested locally with mocked providers.
   Deployment, live hosted/model calls, semantic accuracy and real quality acceptance
   remain open.
5. M5 source-fetch path has separate gaps: reservation currently unused there,
   buffering-before-size-check and declared but unenforced host throttling.
   Provisioning ingestion is not an excuse for unbudgeted runtime external calls.
6. M13 now reads both formats without duplicate spending (batchD). Verify actual
   outbox delivery completeness, persisted replay and measured quality data live.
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
| Provider wiring Linux typecheck |Human confirmed PASS on112source files |
| Current critic/trace batch |188backend tests33.37s; Ruff;19UI tests4.31s; UI TypeScriptPASS; human Linux mypy113PASS |
| Discovery/rollback batch | 207 backend tests 21.00s; Ruff PASS; human Linux mypy 113 PASS (`scd/typecheck:discovery-rollback`); UI unchanged |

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

The **last supplied output** is `Success: no issues found in 113 source files`
for `scd/typecheck:discovery-rollback` (receipt
`docs/evidence/phase-06-discovery-rollback-typecheck.json`), covering the discovery/debate
and controlled rollback batch (207 backend tests). Ask for the final line, not a whole
repeated install log. Don't disable Windows Application Control and don't run Docker on
the user's behalf.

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

Use the latest discovery/rollback checkpoint near the top as the current state.
Save the checked local batch using human-run Git, then request human branch/status
output as needed. Prior commit/push reports do not prove a dev merge. Validate
Jenkinsfile and run the optional controlled replay rollback only with its stated
preconditions and human operations; record actual red recovery then green delivery.
Continue capabilities/artifact readiness, source-fetch budgeting and full packaging
while Mahrukh supplies genuine artifacts. Prepare report/demo placeholders honestly.
Update this context after each result. No final main release approval exists.

Suggested message when switching assistants:

> I am Member1. Read context.md, the master guide, applicable AGENTS.md and the
> teacher PDFs. Continue the existing Phase6 integration from the current files.
> Respect the human-only command boundary, preserve our data/branches/queries,
> verify current edits before deployment and keep context.md updated. Do not
> claim the corpus, trained model, human labels or final release are complete
> without actual evidence. Explain next steps in simple English.

## Combined-source human type check confirmed

Human supplied the actual Docker build/run output: Linux mypy PASS on 114 source
files. Checker manifest-list hash and source scope are recorded in
docs/evidence/combined-source-typecheck.json. Combined offline suite remains
208 PASS and Ruff PASS. This is not application deployment or live acceptance.
Next: commit these documentation receipts through the human workflow, then run
the existing Jenkins dev job in validation-only mode on the integrated dev SHA
before considering application delivery. Model artifact/data/evaluation gaps
remain unresolved; no final-main promotion is inferred.

## Final report refresh with supplied Member 2 evidence - 2026-12-06

User supplied four missing screenshots and the actual GGUF, requested completed
report and restored signing sheet, and explicitly requested no more testing.
Copied unchanged screenshots into docs/evidence/member-2/. Static GGUF SHA-256
matches ddf87f150e3f4f9cb1582719f5c1ee15fc9c7529a7fbfb4de6e9ecda3de38686;
size 1,646,572,704 bytes; GGUF v3, 338 tensors, file_type 7. Model remains in
Downloads, not in Git or report ZIP. The screenshot records full training:
356 examples, 90 steps, 2 epochs, 426.9 seconds, train_loss 1.2826738251580132,
smoke=false. This supersedes earlier missing-file/training-screenshot statements;
held-out comparison, signed checks/calibration and full live acceptance remain
unmeasured. Actions captures show 19 failing/4 passing then 23 passing checks,
without an exact visible commit SHA. Retrieval screenshot confirms saved sample.
Regenerated 10-page core PDF, 28-page appendix (25 images), 5-page construction
records, one-page unsigned signing sheet and editable DOCX. PDF pages rendered
and visually reviewed. No application tests, inference or deployment ran during
this report refresh. Latest DOCX visual pagination is not independently reviewed.
User must personally sign with teammate and publish final docs via human Git.

## Added merge-conflict capture - 2026-12-06

Included unchanged docs/evidence/Screenshot 2026-12-06 213400.png as S26.
It shows four documentation conflicts and resolution staging, not the PR UI.
Human later output confirms merge commit 4904bc1 and synchronization at 2f8c41f.
Appendix now has 26 screenshots / 29 pages; report remains 10 pages.
Report ZIP refreshed; no new project tests or deployment. Publishing is human-run.
