# Evidence manifest

Status: IN_PROGRESS. **Setup screenshots were inspected in chat; no local screenshot files have been supplied.** Planned
filenames below are not files and are not proof. PDF page renders under ignored
tmp are source-reading aids, not product evidence. Humans fill timestamps in
Asia/Karachi, real SHA/run/PR IDs and captions after capture; assistant inspects
actual content before verification. Never include credentials/private data.

| ID | Requirement / planned filename | Owner | Timestamp / SHA or run | Actual result |
|---|---|---|---|---|
| P00-tools | phase-00-m1-tools.png, phase-00-m2-tools.png | Both | PENDING | Not captured |
| P00-repo | phase-00-repository.txt | M1 | 2026-12-03 / fa3bafa (short SHA) | Human screenshot confirms seed push; summary saved; local screenshot file pending |
| P00-hosted | phase-00-hosted.json, phase-00-hosted-quota.md; phase-00-hosted.png pending | M2 leads; M1 ran preflight | 2026-12-03 / provisioning, no app run | Human screenshot verifies gemini-3.5-flash-lite success, 4 input/2 output tokens, 11285ms; safe JSON transcribed. Quota screenshot inspected; local image pending |
| P00-gpu | phase-00-gpu.json; phase-00-gpu.png pending | M2 leads; M1 supplied probe | 2026-12-03 / allocation only | Chat screenshot: executed nvidia-smi returns Tesla T4, 15360MiB. Metadata transcribed; local image pending, no training |
| E01 setup | E01-main-provisional.png | M1 | 2026-12-03 / fa3bafa | Main rule listed in chat screenshot, detailed settings user-confirmed. Dev intentionally unprotected by user override; no dev screenshot required |
| E01 final | E01-main.png | Both | PENDING | Actual main required checks after Phase1 workflow; dev unprotected by user decision |
| E02 | E02-member-pr.png, E02-release-pr.png | Both | PR#2 / 13d62e8 short SHA | Chat screenshot verifies member-1 -> dev merged; 0 checks/No reviews, so not final checks/review evidence. Local image pending; release PR Phase7 |
| E03 | E03-conflict.png, E03-resolution.png | Both | PENDING | Real harmless conflict/resolution PR |
| E04-E05 | E04-actions-green.png, E05-actions-failure.png | M2 | PENDING | Real gate cause and green fix |
| E06-E07 | E06-jenkins-green.png, E07-jenkins-failure.png | M1 | PENDING | Real stages/stopped promotion or rollback |
| E08 | E08-pods-jobs.png | M1 | PENDING | All pods ready, jobs shown separately |
| E09-E10 | E09-rollout.png, E10-rollback.png | M1 | PENDING | Real SHA revisions and restored smoke |
| E11 | E11-egress.png | Both | PENDING | Same external destination blocked/allowed |
| E12 | E12-profile.png | M1 | PENDING | Saved profile survives reload/login |
| E13 | E13-discover.png | M1 | PENDING | Real ranked ideas with verdicts |
| E14 | E14-verdict.png | M1 | PENDING | Complete card, gates/scores/citations |
| E15 | E15-challenge.png | M1 | PENDING | Supported/unsupported claim outcome |
| E16 | E16-version2.png | M1 | PENDING | Rescored immutable version2/history |
| E17 | E17-insufficient.png | M1 | PENDING | Honest missing-evidence explanation |
| E18-E20 | E18-trace.png, E19-dashboard.png, E20-drift.png | M2 | PENDING | Correlated run/metrics/post-ingestion drift |
| E21-E22 | E21-retrieval.png, E22-model-comparison.png | M2 | PENDING | Measured retrieval and base/tuned/hosted results |
| E23 | E23-training.png | Both | PENDING | Real GPU/settings/loss/checkpoint |
| E24 | E24-resources-hpa.png | M1 | PENDING | Actual measured resources/HPA |
| E25 | E25-verdict-matrices.png | Both | PENDING | Actual before/after human calibration |

One-line captions above are capture targets. Replace with observed descriptions;
do not retroactively fabricate timestamps or claim provisional settings are final.


Phase1: human dependency installs and npm audits observed. Before/after JSON saved
(UTF16 redirection normalized to UTF8 with identical JSON values). Audit after0.
Offline code check summaries: docs/progress/phase-01-local-checks.json. No local
Phase1 image screenshots supplied; build/deploy/image-inspect artifacts pending.
Capture names/captions: docs/evidence/README.md. Phase1 not verified complete.

Phase1 Compose: terminal/browser screenshots inspected; migrationExited0, five
backend/infra containers healthy, UI starting at capture, real smoke+browser80-hour
fixture passed on tag1686f82d4e50. Metadata in phase-01-compose.json. Planned local
image filenames: phase-01-compose-health.png and phase-01-compose-ui.png. Image
files not yet supplied on disk. Restart/UID/K8s checks remain pending.

Phase2 checkpoint 2026-12-05: offline check metadata in ../progress/phase-02-local-checks.json;
implementation revision is uncommitted until human action. E12 profile refresh/
re-login image target phase-02-profile-relogin.png remains PENDING. HTTP smoke
and actual restart targets phase-02-http.json, phase-02-http.png and
phase-02-profile-restart.png remain NOT_RUN/PENDING. phase-02-ui-examples.png is
DEVELOPMENT_ONLY, not final E13?E17 evidence. No image timestamps/run IDs or
Phase2 image tag invented. Add actual source SHA and capture time after execution.

Human Compose checkpoint 2026-12-05: six images built at 2983d4366257;
Compose config passed, migrate-app Exited(0), all six thin services healthy.
Account smoke passed auth/ownership, CSRF, profile version2 and logout. Human
restart screenshot shows profile restarted and healthy; subsequent smoke read
retained profile and conversation with no intervening save. Actual safe result
is docs/evidence/phase-02-http.json (2026-12-05T11:49:02.1816927Z).
No model calls. Browser refresh/re-login E12, Phase2 K8s, Python type-check,
partner CI/review and Phase2 PR still pending. No Phase3 approval.

Browser follow-up 2026-12-05: corrected UI screenshot shows idea history
Version1 and Version2 with original/reduced-scope descriptions. Subsequent
Pending work screenshot shows stored clarification version2 and the supplied
80-hour-team/small-MVP reply. CLARIFYING/no execution and no pending approvals
are expected. Chat screenshots inspected; local image files not inferred.
Phase2 K8s update, Python type check and partner CI/review/PR remain pending.
Application history fix was committed/pushed as2ec7f49 per supplied terminal;
retain that source image tag when committing evidence-only documentation.

Screenshot storage preference confirmed by user: captures are being saved in a
separate local laptop folder and will be copied into repository evidence at
project completion. Mark saved externally per user / pending repository copy;
no need to request copies after every check. Original files/paths not inspected.
K8s resumed2026-12-05: node scd Ready on1.37.0; phase2 update not yet applied.

K8s Phase2 checkpoint2026-12-05: rendered/loaded source2ec7f4936360,
server dry-run and foundation apply passed; migration
migrate-app-2ec7f4936360-20261205170629 completed. All six thin podsReady,
existing2GiPVCBound. Real ingress smoke at127.0.0.1 passed auth/ownership,
CSRF/logout and reports profile/conversation version2 retained after the human
restart pause (separate restart rollout screenshot not supplied in this run).
Safe raw summary archived as phase-02-k8s-http.json; previous Compose result
transcribed to phase-02-compose-http.json with explicit provenance. Browser
K8s check, Phase2 issue/PR, blocked mypy and partner CI/review remain pending.
Screenshots saved in user's separate local folder per user, repo copy deferred.
No Phase3 approval or implementation.

Final scoped runtime checkpoint2026-12-05: human Kubernetes browser check
shows saved profile version1, Python/React, Education,10h/person/week,4weeks,
2people and80-hour capacity after refresh instructions. Compose and Kubernetes
account/persistence smoke, actual app migration/rollout and browser checks have
now been observed. This does not verify full retrieval/verdict cache producers,
real agent budget execution, Python type check or partner CI/review. Phase2
issue/PR and explicit gate disposition still pending; no Phase3 started.
See phase-02-gate-review.md. Screenshots remain externally saved per user.

Type-check resolution2026-12-05: human rebuilt infra/typecheck/Dockerfile and
ran the pinned Linux checker with no network/read-only root. Actual output:
Success: no issues found in39sourcefiles. Python type gate now PASS_LINUX_DOCKER;
Windows Application Control block remains historical and no security setting
was changed. One genuine annotation error was corrected without suppression;
17 account tests and lint rerun passed. Source fix/tooling/evidence still need
human commit/push into open PR7. Earlier 'mypy pending' entries are superseded
by this observed result. Partner batch reviews/live cache producers remain
pending; screenshot copying deferred per user; no Phase3 authorization.

Phase3 (2026-12-05): actual offline check metadata in
../progress/phase-03-local-checks.json; arithmetic results in
phase-03-engine-examples.json are SYNTHETIC UNIT TESTS, not real source/model
observations or measured accuracy. Human final Linux mypy49files pass after
an earlier6-error run. Application image/source SHA and actual HTTP smoke are
pending. Planned targets: phase-03-verdict-compose.json/png,
phase-03-verdict-k8s.json/png, phase-03-configmap.png. Screenshots are saved
outside the repository per user and copied at completion; do not invent paths,
capture times, reviews or raw independent labels.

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

## Phase4 checkpoint (2026-12-05)

Actual offline metadata: progress/phase-04-local-checks.json:107backend/19UI
tests, Ruff, UI build, PowerShell parser, offline PostgreSQL DDL and wheel checks.
Human Docker Linux mypy passed56sourcefiles after4annotation fixes. The checker
image is not an application deployment image. No Phase4 runtime source tag,
persistent migration, Compose/K8s workflow/browser or real model result supplied.
Expected future raw summaries: phase-04-workflow-compose.json and
phase-04-workflow-k8s.json, created only by successful human smoke runs. They use
synthetic replay and are not live U1-U10 acceptance. Screenshots remain separately
local per user. No screenshot copy/path or partner review is invented.

## Human Compose verification, 2026-12-05

Commit e38a4b0 was pushed on member-1; human fetch/merge reported already up to
date with origin/dev. Six owned images use tag e38a4b0e9e06. Compose migration
exited0 and all owned services plus PostgreSQL/Redis were healthy in supplied
screenshots. Actual workflow HTTP smoke passed after an orchestrator restart:
persisted clarification, ownership/CSRF, duplicate-start idempotency, approval
resume, zero-spend decline and rescored version2. Baseline70.5; mode=replay;
model_calls=0. Safe raw evidence: docs/evidence/phase-04-workflow-compose.json,
UTC2026-12-05T16:55:11.7616600Z. This is synthetic replay, not live acceptance.
Browser/SSE, Kubernetes and real partner integration remain pending.


Browser checkpoint2026-12-05 (supplied screenshots): zero-use WAITING_APPROVAL,
completed validation70.5GO/BORDERLINE with6simulated requests and ordered activity,
synthetic evidence links, revised idea v2 with immutable v1 visible after refresh,
six-dimension comparison, and completed Discover proposal70.5GO/BORDERLINE with
10simulated requests/0held/$0. Metadata: docs/evidence/phase-04-browser.json.
Equal revision/comparison scores are expected from fixed replay. Browser challenge
and independent SSE transport/reconnect verification remain pending; a rendered
activity panel alone cannot distinguish SSE from polling. Screenshots remain in
the separate local folder; no repository image/path is invented. K8s/live gates open.


Browser challenge checkpoint2026-12-05: supplied screenshots show completed
Coursework Deadline Planner challenge, workflow revision10,1simulated request,
0held/$0, unchanged70.5GO/BORDERLINE and objection text. Expected replay critic
has no supported objections; real M12 accuracy remains pending. An earlier
attempt on the discovery run correctly returned409 rather than revising it.
Metadata updated in phase-04-browser.json. All guided Compose browser interactions
have now been observed; independent SSE wire/reconnect, Kubernetes and live
partner acceptance remain open. Screenshots remain separately local.


Kubernetes checkpoint2026-12-05: human supplied staged application apply and all
owned rollouts successful, six owned pods1/1Running, PostgreSQLPVC Bound2Gi and
new app migration Completed. Images e38a4b0e9e06; migration job
migrate-app-e38a4b0e9e06-20261205221724. Actual ingress workflow smoke PASS after
orchestrator restart: clarification persistence, approval resume/decline,
idempotency, ownership/CSRF and rescored version2. Baseline70.5; model_calls0;
mode=replay. Raw phase-04-workflow-k8s.json at2026-12-05T17:20:24.6126549Z;
deployment metadata phase-04-k8s.json. Kubernetes browser observation, independent
SSE wire/reconnect and network-policy denial tests remain unverified. No real
source/model/critic/M5/M13 integration or Phase5 work is claimed.


Kubernetes browser checkpoint2026-12-05: supplied127.0.0.1 screenshot shows
Coursework Deadline Planner COMPLETED (workflow revision22),70.5GO/BORDERLINE,
6simulated requests,0held,24cap,$0 and explicit synthetic/no-model label. Metadata
updated in phase-04-k8s.json. Guided owned Compose and Kubernetes HTTP/restart/
browser replay checks are observed. Independent SSE wire/reconnect and explicit
network-policy denial tests remain open, alongside real partner integration and
agreed batch review. No Phase5 implementation or live model quality is claimed.

## Phase5 preparation (2026-12-06)

progress/phase-05-local-checks.json records actual offline checks and human mypy
checkpoint. No actual Jenkins build/instance/registry/policy/resource evidence
is supplied yet. scripts/sample-resources.ps1 writes actual metrics only when
human-run; resource advice is provisional and never auto-applied. Expected
future E06-E11/E24 must be captured at the real actions. Partner artifacts, live
nightly reports and baselines are deliberately absent until genuine handoff.

## Member 2 Saved Evidence Artifacts (2026-12-06)

- `docs/evidence/e4.png` & `docs/evidence/allcheckspassed.png`: GitHub Actions PR checks (`Required CI Gate`, `Python Lint & Types`, `Python Unit & Contract Tests`, `UI Tests & Build`, `Kubernetes Manifest Validate`, `Docker Build Matrix` 17 images + Trivy, `Behavior & Retrieval Baseline Gate`).
- `docs/evidence/e21.png` & `docs/evidence/phase-02-retrieval-sample.json`: 20-query worksheet retrieval evaluation on 15-card sample snapshot (`158be44db886`; Keyword Recall@5=0.80 / nDCG@5=0.7815, Dense Recall@5=0.75 / nDCG@5=0.5948, Hybrid Recall@5=0.75 / nDCG@5=0.7500).
- `docs/evidence/training_evidence(colab).png`, `data/finetune/manifest.json`, & `artifacts/model-manifest.json`: Colab T4 QLoRA training on `Qwen/Qwen2.5-1.5B-Instruct` (356 train / 124 held-out rows), exported GGUF SHA-256 `ddf87f150e3f4f9cb1582719f5c1ee15fc9c7529a7fbfb4de6e9ecda3de38686`.

## Phase5 observed delivery and Phase6 baseline (2026-12-06)

phase-05-delivery.json, phase-05-authenticated-smoke.json and
phase-05-image-manifest.json are downloaded real Jenkins receipts for
aae21b439d78b5de2352a5b10643fe5b5124cf98: owned-replay deliveryPASS, rollbacknotrequired,
authenticated workflow/SSE reconnectPASS and six matching image digests. The
green/fail/green validation sequence is builds2/3/4. Idle CI samples and their
summary are phase-05-resources-cicd*.json. This supersedes the earlier preparation
entry's then-current absence of runtime evidence; it does not prove full live work.

progress/phase-06-local-checks.json records merged-source offline tests and human
Linux typecheck108. New bridge tests use synthetic HTTP inputs and fake authoritative
receipts only. Real corpus/model/training/evaluation artifacts remain pending.

Phase6 first bridge batch:156offline tests and human Linux mypy109 passed. After
the human's PR23 merge/sync at1cee418, the call-budget ledger batch passed162tests
in31.97s and Ruff. Human Linux mypy109passed; sanitized result metadata is saved
in phase-06-budget-typecheck.json. These are synthetic offline
concurrency/HTTP/restart checks, not observed M5/M10/M9 live spending enforcement.

Latest provider-wiring human typecheck: phase-06-provider-typecheck.json records
112source files passed; earlier109file record remains historical. The subsequent
critic/trace source passes188backend tests/Ruff,19UI tests, UI TypeScript and
human Linux mypy113; sanitized human result: phase-06-critic-trace-typecheck.json.
These are source/contract checks, not deployed critic quality, complete live
outbox metrics, real ingestion/training or full acceptance evidence.

### Phase6 discovery/rollback checker

- phase-06-discovery-rollback-typecheck.json: actual human-pasted Docker/Linux
  mypy result,113 source files PASS; source image manifest-list hash retained.
-207 offline backend tests passed in21.00s, one dependency deprecation warning.
- Controlled rollback smoke/release artifacts remain PENDING_ACTUAL_JENKINS_RUN.
  No screenshot file is claimed to have been copied into the repository.

## Current report evidence audit - 2026-12-06

The user added21original screenshots under SCD Project Pics Member 1/.
All were visually reviewed, left unchanged and hash-indexed in
[the report screenshot index](../report/screenshot-index.json). Their one-line
captions, owner, filename timestamp and missing/partial E01-E25 coverage are in
[the evidence checklist](../report/evidence-checklist.md). The separate captioned
PDF is output/pdf/fieldnote-evidence-appendix.pdf.

The earlier partner entries cite e4.png, allcheckspassed.png, e21.png and
training_evidence(colab).png, but those images are absent in this checkout.
Do not count their names as supplied evidence. Model/data manifests are present;
they do not establish full training, independent human checks or evaluated quality.
No screenshot of a live comparison, drift dashboard or actual restored rollback
was supplied. Historical replay captures are labelled accordingly.

Current main26a430e was human-pulled; subsequent local offline suite157PASS,
25.73s,1dependency warning. Report source/audits in docs/report/; PDFs under
output/pdf/. Partial human history excerpt:report-history-excerpt.txt.
No exact-main deployment or formal review is inferred from the main merge.

## Documentation merge resolution - 2026-12-06

Preserved both the Member 1 integration batch records and the newer report
audit from dev. Human merge completion and combined-source validation remain
pending. Conflict resolution does not establish a new test or deployment pass.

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
