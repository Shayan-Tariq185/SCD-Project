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
