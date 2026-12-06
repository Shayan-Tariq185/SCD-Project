"""Build the report and evidence appendix from inspected local material only.

Requires already-installed reportlab, Pillow and pypdf. No network, Git or app calls.
Run from the repository root with an appropriate document Python environment.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    BaseDocTemplate, Flowable, Frame, Image, NextPageTemplate, PageBreak,
    PageTemplate, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/pdf"
OUT.mkdir(parents=True, exist_ok=True)
GREEN = colors.HexColor("#183E35")
MUTED = colors.HexColor("#52645D")
PALE = colors.HexColor("#EDF2EE")
GOLD = colors.HexColor("#8B611B")
RULE = colors.HexColor("#CFD9D2")
styles = getSampleStyleSheet()
styles.add(ParagraphStyle("BodyReport", fontName="Helvetica", fontSize=10.3,
                          leading=14.4, spaceAfter=9, textColor=GREEN))
styles.add(ParagraphStyle("SmallReport", parent=styles["BodyReport"], fontSize=8.4,
                          leading=11.2, spaceAfter=5))
styles.add(ParagraphStyle("CellReport", parent=styles["BodyReport"], fontSize=8.8,
                          leading=11.8, spaceAfter=0))
styles.add(ParagraphStyle("TitleReport", fontName="Helvetica-Bold", fontSize=27,
                          leading=31, textColor=GREEN, spaceAfter=15))
styles.add(ParagraphStyle("SectionReport", fontName="Helvetica-Bold", fontSize=19,
                          leading=24, textColor=GREEN, spaceAfter=16))
styles.add(ParagraphStyle("SubReport", fontName="Helvetica-Bold", fontSize=11.5,
                          leading=15, textColor=GREEN, spaceBefore=8, spaceAfter=7))
styles.add(ParagraphStyle("KickerReport", fontName="Helvetica-Bold", fontSize=8.2,
                          leading=11, textColor=GOLD, spaceAfter=10))
styles.add(ParagraphStyle("CaptionReport", parent=styles["SmallReport"], textColor=MUTED))


def p(text: str, style: str = "BodyReport") -> Paragraph:
    return Paragraph(escape(text).replace("\n", "<br/>"), styles[style])


def table(headers, rows, widths=None):
    items = [[p(str(x), "CellReport") for x in row] for row in [headers, *rows]]
    t = Table(items, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PALE),
        ("LINEBELOW", (0, 0), (-1, 0), .7, RULE),
        ("LINEBELOW", (0, 1), (-1, -1), .35, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def footer(canvas, doc):
    w, h = canvas._pagesize
    canvas.saveState()
    canvas.setStrokeColor(RULE)
    canvas.line(42, h - 36, w - 42, h - 36)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(42, h - 27, "FIELDNOTE  /  CS4032 SOFTWARE CONSTRUCTION AND DEVELOPMENT")
    canvas.drawString(42, 26, "Shayan Tariq 24I-3024  |  Mahrukh Masroor 24I-0778  |  06 Dec 2026")
    canvas.drawRightString(w - 42, 26, str(doc.page))
    canvas.restoreState()


class Architecture(Flowable):
    def __init__(self):
        super().__init__()
        self.width = 510
        self.height = 228

    def draw(self):
        c = self.canv
        def box(x, y, w, title, subtitle, fill=PALE):
            c.setFillColor(fill); c.setStrokeColor(RULE)
            c.roundRect(x, y, w, 40, 5, fill=1, stroke=1)
            c.setFillColor(GREEN); c.setFont("Helvetica-Bold", 8.5)
            c.drawCentredString(x + w / 2, y + 25, title)
            c.setFont("Helvetica", 7.3)
            c.drawCentredString(x + w / 2, y + 12, subtitle)
        def arrow(x1, y1, x2, y2):
            c.setStrokeColor(MUTED); c.setFillColor(MUTED)
            c.line(x1, y1, x2, y2)
            import math
            a = math.atan2(y2-y1, x2-x1)
            path = c.beginPath(); path.moveTo(x2, y2)
            path.lineTo(x2 - 5*math.cos(a-.45), y2 - 5*math.sin(a-.45))
            path.lineTo(x2 - 5*math.cos(a+.45), y2 - 5*math.sin(a+.45))
            path.close(); c.drawPath(path, fill=1, stroke=0)
        box(0,180,100,"M1 UI + Gateway","React / API boundary")
        box(130,180,105,"M3 Orchestrator","durable runs / budgets")
        box(267,180,105,"M2 Profile","accounts / app state")
        box(401,180,108,"M13 AgenticOps","trace / replay / metrics")
        arrow(100,200,130,200);arrow(235,200,267,200)
        c.setStrokeColor(MUTED)
        c.line(182,220,182,226);c.line(182,226,455,226);arrow(455,226,455,220)
        box(0,110,110,"M6 KB + M7 Analyst","retrieval / trends / gaps")
        box(132,110,110,"M8 Ideation","bounded debate")
        box(264,110,110,"M9 + M10","validators / scorer")
        box(396,110,113,"M12 + M11","critic / fixed verdict")
        for x in [55,187,319,452]:
            c.setStrokeColor(MUTED);c.line(182,180,182,163);c.line(55,163,452,163)
            arrow(x,163,x,150)
        box(0,40,110,"M4 Scouts + M6i","collect / ingest job")
        box(132,40,110,"M5 Tools","runtime egress control")
        box(264,40,110,"Public / hosted APIs","approved external calls")
        box(396,40,113,"Storage","Postgres / Redis / files")
        arrow(55,110,55,80);arrow(110,60,132,60);arrow(242,60,264,60)
        c.setFillColor(MUTED);c.setFont("Helvetica",7.2)
        c.drawString(0,19,"M14: Compose, Kubernetes, GitHub Actions and Jenkins. Training/evaluation are separate jobs.")
        c.drawString(0,6,"Figure 1. Logical source architecture; arrows group interactions, not proof of a full live deployment.")


# Each explicit entry produces one core report page. Screenshots are separate.
PAGES = [
    ("01", "Fieldnote", [
        ("k", "EVIDENCE-BASED STUDENT PROJECT IDEA GENERATOR AND VALIDATOR"),
        ("p", "CS4032 Software Construction and Development | FAST-NUCES\nShayan Tariq, 24I-3024 | Mahrukh Masroor, 24I-0778\nRepository: https://github.com/Shayan-Tariq185/SCD-Project"),
        ("h", "Summary"),
        ("p", "Fieldnote helps a student discover a feasible project or validate an existing idea against public evidence, skills, available person-hours and a stated goal. Models supply structured, cited dimension scores. A deterministic Python engine makes the final GO, PIVOT, NO-GO or INSUFFICIENT EVIDENCE decision. This separation makes the decision rules testable and explainable."),
        ("h", "What this report establishes"),
        ("t", ["Observed result", "Scope"], [
            ["208 offline tests passed", "Integrated dev 2f8c41f; 39.47 seconds, one dependency warning; Ruff and human Linux mypy (114 files) passed before report finalization."],
            ["Owned Jenkins delivery passed", "Six owned application images; dev SHA aae21b4; explicitly synthetic replay, not full live acceptance."],
            ["20-query retrieval result recorded", "11 indexed cards / 30 chunks; keyword outperformed hybrid on this small worksheet."],
            ["Training run + GGUF supplied", "356/59/65 rows; supplied Colab run: 2 epochs / 90 steps. GGUF checksum matches manifest. Held-out quality is not measured."],
        ], [180,330]),
        ("h", "Changes and evidence boundary"),
        ("p", "Persistent member branches integrate through dev; dev is intentionally unprotected and main protection was reported by Member 1. Human output confirms integration at dev/member-1 2f8c41f. Earlier main 26a430e and the older replay deployment are separate checkpoints. Supplied Actions screenshots show failing checks followed by 23 successful checks; they do not identify the latest dev SHA."),
        ("small", "Report date: 6 December 2026. Evidence is bounded to local files and supplied terminal output. Core report: 10 pages. Screenshot appendix and construction records are separate. Source keys [R1-R9] are listed on page 10."),
    ]),
    ("02", "Modules and architecture", [
        ("p", "The source uses Python 3.12, FastAPI/Pydantic, SQLAlchemy/Alembic and React/TypeScript. Each module has its own service or job image. Four logical validator agents run within M9; they are not four extra containers. [R2]"),
        ("diagram",),
        ("t", ["Work package", "Responsibility / owner"], [
            ["M1 / M2 / M3", "UI and gateway; accounts/profiles/versions; durable workflow and budgets. Member 1."],
            ["M4 / M5 / M6 / M6i / M7", "Scouts; controlled tools; retrieval; ingestion job; trends and gaps. Member 2."],
            ["M8 / M11", "Bounded ideation/debate; deterministic decisions, sensitivity and what-if. Member 1."],
            ["M9 / M10 / M10t / M12 / M13", "Validators; CPU scorer; training job; critic; AgenticOps. Member 2."],
            ["M14 / evaluation", "Central delivery/platform by Member 1; Actions and evaluation jobs by Member 2."],
        ], [175,335]),
        ("h", "Deployment versus intended topology"),
        ("p", "The repository contains 14 long-running application image definitions (UI plus 13 backends) and three primary job images: ingestion, fine-tuning and evaluation. The verified central Kubernetes receipt covers the six owned application services plus PostgreSQL and Redis. The base Kustomization does not establish deployment of every partner service. Full module readiness must be shown independently."),
        ("small", "Postgres app state and knowledge data use separate migration histories. Redis is a disposable cache, not the authority for accounts, workflow progress or approvals. Model and trace artifacts need durable storage and reproducible import paths."),
    ]),
    ("03", "User journeys and durable workflows", [
        ("h", "Discover"),
        ("p", "The student saves skills, interests, goal, compute and availability. Retrieval and trend analysis identify cited gaps; a bounded Ideator, Gap Analyst and Skeptic debate produces candidates. Surviving candidates take the same validation route as a directly submitted idea, then appear as ranked decisions. Source code provides this route; the saved screenshots do not demonstrate a complete live ranked Discover result."),
        ("h", "Validate"),
        ("p", "A student saves an idea and scope, answers decision-relevant clarification, and starts a persisted run. M9 maps four agents onto six dimensions: Demand/Pain; Competition plus Differentiation; Feasibility plus Learning; and Risk. M12 screens support, and M11 applies fixed gates. UI actions expose approval pauses, history, challenge and a new version after rescoring."),
        ("t", ["Construction choice", "Reason and observed behavior"], [
            ["Opaque sessions + CSRF + ownership", "Authenticated users only see and mutate their own records; scripted account tests include logout, ownership and CSRF."],
            ["Immutable idea/result versions", "Edits preserve prior scope. Saved profile, conversation and versions survived service restarts in the supplied replay smoke evidence."],
            ["Atomic dispatch reservations", "M3 reserves requests, tokens, pages, steps and cost before dispatch. Approval can extend a cap; decline cancels without dispatch."],
            ["Persisted events and SSE cursor", "A per-run sequence supports Last-Event-ID reconnect. The authenticated replay smoke verified resume after event 3 through event 22."],
            ["Cache version identity", "Profile, idea, model, prompt, rubric and snapshot versions belong in cache identity; a stale result must not survive a dependency change."],
        ], [174,336]),
        ("h", "Observed scope"),
        ("p", "Phase 4 Compose and Kubernetes replay checks exercised restart recovery, clarification, duplicate-start idempotency, approval resume/decline, ownership/CSRF and rescored version 2. Their scores and evidence are labelled synthetic. They validate transport and persistence, not model accuracy, evidence quality or all live U1-U10 acceptance criteria. [R3]"),
    ]),
    ("04", "Deterministic verdict design", [
        ("p", "All dimensions use a 0-5 scale where higher is better. Six versioned rubric files provide anchors and worked examples. M11 uses exact rational arithmetic internally, so display rounding cannot change a boundary decision. The LLM never selects the verdict. [R1, R2]"),
        ("t", ["Gate (checked in order)", "Rule / failure"], [
            ["Evidence and completeness", "At least 3 independent provenance groups on 2 platforms; all required scores and facts must exist. Otherwise abstain."],
            ["Feasibility", "Estimated person-hours must fit hours/person/week x weeks x team size. Failure is NO-GO with the gap stated."],
            ["Risk", "A named legal or safety blocker produces NO-GO."],
            ["Duplicate", "A same-user, same-core-feature product produces NO-GO unless differentiation is at least 3."],
            ["Confidence / score / floor", "Confidence below 0.5 abstains. Below 50 is NO-GO; at least 70 with first-five scores at least 1.5 is GO; otherwise PIVOT."],
        ], [160,350]),
        ("h", "Weights and confidence"),
        ("p", "Weighted total = sum(weight x score) / 5, with weights summing to 100. Confidence = 0.7 x mean dimension confidence + 0.3 x min(1, independent sources / 5). The learning dimension is excluded from the first-five floor."),
        ("t", ["Goal", "Demand", "Compet.", "Differ.", "Feasib.", "Risk", "Learn."], [
            ["Startup",25,20,20,15,15,5], ["Portfolio",15,15,15,25,10,20], ["Course",10,10,15,35,10,20],
        ], [108,67,67,67,67,67,67]),
        ("h", "Worked example and sensitivity"),
        ("p", "Portfolio scores 3.5 / 2 / 3 / 4 / 3.5 / 4.5 give (52.5 + 30 + 45 + 100 + 35 + 90) / 5 = 70.5. Lowering feasibility weight from 25 to 20 and proportionally redistributing the difference gives 69.8667, a PIVOT; therefore the baseline GO is BORDERLINE. Raising competition to 3 gives 73.5, but one passing perturbation cannot prove stability across all scenarios."),
        ("small", "Fourteen scenarios: each weight +/-20%, then the least-confident score +/-1 with clamping. ADR001/005 follow the teacher's prose where the figure says weakest. Accepted unique objections reduce the relevant score by 0.5, capped at 1, and confidence by 0.1 each. Bounded what-if projections require real rescoring before becoming version 2; they do not manufacture evidence or remove blockers."),
    ]),
    ("05", "Knowledge base and retrieval results", [
        ("p", "The selected public platforms are Hacker News, GitHub and Stack Exchange. Normalization preserves URL, record type, attribution, license and provenance group; unknown funding or maturity is left null. Canonical identity deduplication precedes chunking and snapshot hashing. Stack Exchange is a master-guide extension to the teacher's example source list and should be acknowledged as such. [R1, R2]"),
        ("h", "Actual corpus available to the measured worksheet"),
        ("t", ["Source / quantity", "Recorded result"], [
            ["GitHub", "5 indexed cards"], ["Stack Exchange", "5 indexed cards"], ["Hacker News", "1 indexed card"],
            ["Total", "11 deduplicated cards; 30 chunks; 4 duplicates dropped from the 15-card sample"],
            ["Required full corpus", "1,500 useful deduplicated cards: no completed full-corpus receipt supplied"],
        ], [210,300]),
        ("h", "Twenty-query comparison (k = 5)"),
        ("t", ["Retrieval mode", "Recall@5", "nDCG@5"], [
            ["Keyword", "0.8000", "0.7815"], ["Dense / hashed features", "0.7500", "0.5948"], ["Hybrid + reranker", "0.7500", "0.7500"],
        ], [270,120,120]),
        ("p", "On this small worksheet, hybrid did not outperform keyword retrieval: recall was 0.05 lower and nDCG was 0.0315 lower. This negative result is retained. These values describe the saved sample, not a 1,500-card benchmark or an independently signed human relevance study. Existing Member 1 queries were AI-assisted and then relevance-confirmed by the user. [R4]"),
        ("h", "Implementation and limitation"),
        ("p", "Current retrieval combines lexical scoring with cosine similarity over deterministic 64-dimensional hashed n-gram features, reciprocal-rank fusion and a coverage/title/phrase reranker. It is not a measured learned embedding or cross-encoder pipeline. The active implementation is backed by a versioned JSON snapshot; pgvector schema presence alone does not establish that the running search uses it."),
        ("small", "Snapshot: 158be44db886d9ec748e9d52d04c4495ace922dcbc8a8a9aeb138a44166e5c60. Source: docs/evidence/phase-02-retrieval-sample.json. Re-run all modes on a frozen full corpus and independently reviewed relevance labels before claiming generalization."),
    ]),
    ("06", "Fine-tuning and model comparison", [
        ("p", "The configured base is Qwen/Qwen2.5-1.5B-Instruct (license recorded as Apache-2.0). The pipeline supplies QLoRA training, adapter merge, GGUF export and CPU serving with one inference at a time. Model calls validate JSON and evidence IDs, retry once, then fall back through M5 or abstain. Source code is distinct from a successful serving run. [R5]"),
        ("t", ["Dataset / settings", "Recorded value"], [
            ["Chat rows (locally counted)", "356 train + 59 validation + 65 test = 480"],
            ["Held-out review", "124 held-out rows; manifest human_checked = 0; 30 checks per member still require signed records"],
            ["Training configuration", "seed 42; sequence 1,024; LoRA rank 16 / alpha 32 / dropout 0.05; learning rate 2e-4; 2 epochs; batch 1; accumulation 8"],
            ["Provenance limitation", "base_revision is mutable main; chat rows omit idea_id. The manifest claims 80 ideas, but source grouping/review records are not retained in these rows."],
        ], [175,335]),
        ("p", "The supplied Colab screenshot shows 356 training examples, 90/90 steps, epoch 2, runtime 426.9 seconds and train_loss 1.2826738251580132 (smoke=false). The supplied 1,646,572,704-byte GGUF matches the manifest SHA-256. Its header is GGUF v3 with 338 tensors and file_type 7, consistent with the exporter requesting Q8_0 despite the q4_k_m filename. These are training/artifact observations, not held-out accuracy or a serving demonstration. [R5, R9]"),
        ("h", "Required comparison on identical human-checked holdout"),
        ("t", ["Model", "MAE / within 1", "Native JSON / IDs", "Latency / cost"], [
            ["Base", "Not measured", "Not measured", "Not measured"],
            ["Fine-tuned", "Not measured", "Not measured", "Not measured"],
            ["Hosted", "Not measured", "Not measured", "Not measured"],
        ], [100,137,137,136]),
        ("p", "No genuine case where tuning underperformed the base model can be reported without paired raw predictions. eval/models/compare.py computes that negative-case list and keeps native JSON validity separate from fallback-assisted validity. The local split audit found no exact normalized idea-text overlap; this does not establish semantic independence or recover missing idea IDs."),
        ("small", "Manifest GGUF SHA-256: ddf87f150e3f4f9cb1582719f5c1ee15fc9c7529a7fbfb4de6e9ecda3de38686. Artifact: scorer-q4_k_m.gguf supplied separately; static receipt: docs/evidence/member-2/model-file-receipt.json. Immutable base revision, reviewed labels and paired held-out predictions remain unverified."),
    ]),
    ("07", "AgenticOps, safety and traceability", [
        ("h", "Agent operations"),
        ("p", "M13 provides trace write/read APIs, recorded replay, aggregate metrics and drift reports. M3 emits operation receipts through an outbox; duplicate trace content is acknowledged and conflicting content rejected. Versioned prompts, rubrics, model identity and snapshot identity allow an assessment to be explained after a later update. [R2]"),
        ("t", ["Measure / behavior", "Evidence boundary"], [
            ["Trace + replay", "Source endpoints exist. No correlated live trace screenshot or exported run trace is supplied in this report's evidence folder."],
            ["Dashboard metrics", "Token/cost/latency/cache/fallback/approval/injection counters are implemented. A real full-run dashboard measurement is not supplied."],
            ["Drift", "GET /drift returns NO_BASELINE_YET when no baseline exists. No observed baseline-versus-current drift report is present."],
            ["Recorded workflow usage", "Owned replay smoke: 6 simulated requests, 0 tokens, 0 pages, 6 steps and $0. These are replay accounting values, not live inference cost."],
        ], [175,335]),
        ("h", "Security boundaries"),
        ("p", "M5 is intended to be the only runtime internet exit. Its source applies HTTPS/domain checks, private-IP and metadata defenses, redirect validation, payload constraints and sanitization. Retrieved text is data and must not change system instructions, invoke tools or decide the verdict. M12 checks evidence IDs, quote support and injection markers; lexical overlap is a heuristic, not proof of semantic truth."),
        ("p", "Calico and default-deny policies are configured for the owned deployment. An enforceable proof requires the same external destination to fail from a non-M5 pod and succeed from M5, with DNS and necessary internal flows shown working. Merely listing policies, or two failed requests, is insufficient; that paired test screenshot remains missing."),
        ("h", "Behavior verification"),
        ("p", "The offline test suite includes invalid scorer JSON/retry/fallback, timeout or unavailable dependencies, empty retrieval, poisoned text, claims, ownership, budgets and replay mechanics. These are repeatable software checks. They do not replace native model-output measurements, actual network enforcement or recovery from an observed production failure."),
    ]),
    ("08", "Platform and continuous delivery", [
        ("p", "GitHub Actions defines lint/types, backend tests, UI tests/build, manifest validation, image builds/scans and a behavior/retrieval gate. Jenkins uses a trusted Linux agent, exact SCM revision, validation guards, scan-before-push, SHA/digest image identity, staged migrations/rollout and authenticated smoke. [R2, R3]"),
        ("t", ["Actual Jenkins evidence", "Result / interpretation"], [
            ["Builds 2 / 3 / 4", "SUCCESS / expected FAILURE / SUCCESS at 052aba9; build 3 rejected invalid-sha before delivery. Not a rollback demonstration."],
            ["Delivery at aae21b4", "PASS; mode owned-replay; rollback NOT_REQUIRED; six owned images and matching digests recorded."],
            ["Authenticated smoke", "SSE resume PASS; 8 HTTP observations: median 45.57 ms, nearest-rank p95/max 1,828.76 ms; workflow 2,351.71 ms."],
        ], [175,335]),
        ("h", "Kubernetes design and recovery"),
        ("p", "Minikube uses the Docker driver and Calico. Owned workloads have Deployments/Services, readiness/liveness probes, resource settings, gateway HPA and ingress. PostgreSQL uses a StatefulSet with a 2 Gi PVC; migration Jobs are distinct from serving pods. A saved profile remained readable after a PostgreSQL restart using the same claim. This is persistence evidence, not database backup/restore."),
        ("p", "Delivery code can restore a previous release after post-deployment failure. The current receipt reports rollback NOT_REQUIRED; an actual controlled restored rollback, full partner rollout and final exact-main-SHA smoke are not established. The new main merge 26a430e does not supersede the older dev runtime receipt."),
        ("h", "Resource measurement, not guessed guarantees"),
        ("t", ["Container (12 idle samples each)", "Peak CPU (m)", "Peak RAM (MiB)"], [
            ["Jenkins controller", "14.16", "692.51"], ["Jenkins agent", "22.64", "519.30"], ["Build daemon", "18.42", "39.84"],
        ], [290,110,110]),
        ("small", "Measurements were taken idle after validation, with no build running. Provisional requests/limits in the sampler were not auto-applied. Repeat during startup, builds and CPU inference and include node headroom; idle peaks cannot justify production limits. The smoke's eight requests are not a load benchmark. Nightly real evaluation and a frozen baseline report remain pending. [R6]"),
    ]),
    ("09", "Evaluation and remaining acceptance", [
        ("h", "Verdict calibration protocol"),
        ("p", "Both members must label separate ideas independently, reconcile disagreements with reasons, then freeze tuning and untouched holdout splits. Scorer-training ideas must not leak into this set. Tune only thresholds, floors and weights on the tuning split; report baseline and selected settings on the holdout. No signed verdict-label set or actual calibration output is present. NR below means not run, never zero."),
        ("matrices",),
        ("p", "Both harmful human-NO-GO to system-GO counts are unmeasured. There is no before/after accuracy improvement to claim. The 70.5 worked example tests deterministic mechanics only; it is not a human agreement benchmark."),
        ("h", "Acceptance ledger"),
        ("t", ["Requirement", "Current evidence / next action"], [
            ["Source verification", "Integrated dev 2f8c41f: 208 offline tests PASS; Ruff PASS; human Docker/Linux mypy PASS on 114 files. No new project tests ran during final report preparation."],
            ["Real data and model", "Sample retrieval, two-epoch training screenshot and checksum-matched GGUF supplied. Full corpus, signed checks and native holdout comparison remain unverified."],
            ["Full live U1-U10", "Owned replay flows observed. Still need live Discover, cited scoring/challenge, actual rescored what-if and thin-evidence output."],
            ["Operations and release", "Owned dev delivery observed. Need full pods, paired policy proof, actual rollback, trace/dashboard/drift and exact-main release verification."],
        ], [164,346]),
        ("h", "Known limits and priority"),
        ("p", "Small-sample retrieval is not representative, hashed features are not learned embeddings, and free-tier CPU/GPU/API limits constrain throughput. Keep uncertain claims explicit. Prioritize artifact and label integrity, paired evaluation, complete service wiring and final release smoke before cosmetic improvements. Missing mandatory evidence remains a submission limitation even when the report is formatted."),
    ]),
    ("10", "Construction record and references", [
        ("h", "Ownership and accountable use of AI"),
        ("p", "Member 1 owns product/accounts, orchestration/ideation, deterministic verdict and central delivery. Member 2 owns sources/RAG, validators/model training, critic/AgenticOps, Actions and evaluation. Both report approximately 25 hours. This is a human-reported estimate, not a duration derived from commit timestamps. Both must sign the separate contribution sheet."),
        ("t", ["Human history evidence", "Examples from supplied all-refs log"], [
            ["Shayan Tariq / Shayan-Tariq185", "3f89dff platform; 8a174a1 Jenkins checkout guard; 3829e67 Kustomize; a3ba728 smoke DNS; c87ecf8 receipts; 8e05c96 bridge. PRs 12-21 and 23 recorded."],
            ["Mahrukh Masroor / mahrukh-m", "c243241 validators/AgenticOps/eval; 8805294 CI/audit; b11b50e CI fixes; 5de3c1a retrieval; 325f1b4/0ddb647 training fixes; 4e2c593 model manifest; 69e976b report. PRs 22,24,26,27 recorded."],
        ], [175,335]),
        ("p", "Human synchronization output confirms Member 1 commits 13250ee, 8e8b994, 549b260 and 70c76bf integrated into dev 2f8c41f; final main promotion is not established. Merge authorship does not prove partner review. No review/signature is fabricated. AI drafted implementation, tests and prose, helped diagnose errors, and consolidated evidence. Humans ran Git, installs, infrastructure, hosted/training commands and reviewed outputs. Full chronological disclosure remains in docs/ai-usage-log.md."),
        ("h", "Design decisions"),
        ("p", "ADR001/005: deterministic rules and exact arithmetic; ADR002: shared contracts and separate persistence ownership; ADR006: durable workflows and atomic budget reservations. The separate construction-records PDF provides three concise records using the teacher's template. It records implementation status without inventing acceptance signatures."),
        ("h", "Local source and evidence key"),
        ("small", "[R1] reference/Project (2).pdf, pp. 5-6; reference/Project_Guide (1).pdf, pp. 7-8; SCD_Member_1_Master_Guide.md.\n[R2] contracts/; services/; jobs/; rubrics/v1/; .github/workflows/ci.yml; Jenkinsfile; k8s/base/; docs/decisions/.\n[R3] docs/evidence/phase-04-workflow-*.json; phase-05-jenkins-{validation,negative,delivery-success}.json; phase-05-{delivery,image-manifest,authenticated-smoke}.json.\n[R4] docs/evidence/phase-02-retrieval-sample.json; services/kb/src/retrieval.py; docs/handoffs/retrieval-query-worksheet.csv.\n[R5] data/finetune/manifest.json and JSONL; jobs/finetune/configs/qlora.yaml; artifacts/model-manifest.json; docs/report/member-2-sections.md. Supplied training screenshot and checksum-matched GGUF receipt are included.\n[R6] docs/evidence/phase-05-resources-cicd-summary.json and raw samples.\n[R7] docs/report/report-data-audit.json; report-build-checks.json (current local tests and PDF verification).\n[R8] docs/evidence/report-history-excerpt.txt (47 unique supplied entries, pager repetitions removed; partial all-refs log).\n[R9] docs/report/screenshot-index.json and evidence-checklist.md; original images retained in SCD Project Pics Member 1/ and docs/evidence/member-2/."),
    ]),
]


def matrix_block():
    order = ["GO", "P", "NO", "IE"]
    cells = [["Human", *order], *[[x, "NR", "NR", "NR", "NR"] for x in order]]
    def one(label):
        t = table(cells[0], cells[1:], [78,40,40,40,40])
        return [p(label, "SubReport"), t]
    left, right = one("Holdout before tuning"), one("Holdout after tuning")
    return Table([[left,right]], colWidths=[255,255], style=TableStyle([
        ("VALIGN",(0,0),(-1,-1),"TOP"), ("LEFTPADDING",(0,0),(-1,-1),0),
        ("RIGHTPADDING",(0,0),(-1,-1),5),
    ]))


def report():
    story=[]; md=["# Fieldnote - Final project report", "", "Core report: 10 pages; screenshots are separate.", ""]
    for i,(num,title,blocks) in enumerate(PAGES):
        if i: story.append(PageBreak())
        story += [p(f"{num} / PROJECT REPORT", "KickerReport"), p(title, "TitleReport" if i==0 else "SectionReport")]
        md += [f"## {num}. {title}", ""]
        for b in blocks:
            kind=b[0]
            if kind in ("p","small","h","k"):
                style={"p":"BodyReport","small":"SmallReport","h":"SubReport","k":"KickerReport"}[kind]
                story.append(p(b[1],style));md += [("### " if kind=="h" else "")+b[1],""]
            elif kind=="t":
                story.extend([table(b[1],b[2],b[3]),Spacer(1,10)])
                md += ["| "+" | ".join(map(str,b[1]))+" |", "|"+"---|"*len(b[1])]
                md += ["| "+" | ".join(map(str,row))+" |" for row in b[2]];md.append("")
            elif kind=="diagram":
                story.extend([Architecture(),Spacer(1,8)])
                md += ["```mermaid", "flowchart TD", "  UI[M1 UI + gateway] --> M3[M3 durable workflow]", "  M3 --> M2[M2 accounts and app state]", "  M3 --> M6[M6 retrieval + M7 analysis]", "  M3 --> M8[M8 bounded debate]", "  M3 --> M9[M9 validators + M10 scorer]", "  M3 --> M12[M12 critic + M11 deterministic verdict]", "  M3 --> M13[M13 trace and metrics]", "  M6 --> M4[M4 scouts + M6i ingestion]", "  M4 --> M5[M5 controlled egress]", "  M5 --> APIs[Approved public and hosted APIs]", "```", "Logical source architecture; full live deployment is unverified.", ""]
            elif kind=="matrices":
                story.extend([matrix_block(),Spacer(1,10)])
                story.append(p("Rows: human; columns: system. P = PIVOT; NO = NO-GO; IE = INSUFFICIENT EVIDENCE. NR = not run.", "SmallReport"))
                md += ["Before and after holdout matrices: rows human, columns system; GO/PIVOT/NO-GO/IE. All 16 cells in each matrix are NR (not run). No human label set or measured matrices supplied.", ""]
    SimpleDocTemplate(str(OUT/"fieldnote-final-report.pdf"),pagesize=A4,
        leftMargin=42,rightMargin=42,topMargin=53,bottomMargin=43,
        title="Fieldnote - CS4032 project report",author="Shayan Tariq and Mahrukh Masroor").build(story,onFirstPage=footer,onLaterPages=footer)
    (ROOT/"docs/report/final-report.md").write_text("\n".join(md),encoding="utf-8")


CAPTURES = [
    ("2026-12-03 212112", "Supplement", "Phase 0 issue", "The Phase 0 architecture/contracts task is recorded as GitHub issue #1; this is not a required-checks or review screenshot."),
    ("2026-12-03 213836", "Supplement", "Hosted provisioning probe", "The human-run Gemini provisioning preflight succeeded with masked input; this is not an integrated M5 live inference run."),
    ("2026-12-03 214130", "Supplement", "Colab runtime selection", "The Colab runtime menu offers a T4 option while CPU is selected; the menu alone proves neither GPU allocation nor training."),
    ("2026-12-03 214839", "E02 partial", "Architecture pull request", "PR #2 is merged into dev with architecture/contracts documentation; the screen shows zero checks and no reviews, so required-check evidence is absent."),
    ("2026-12-03 221520", "E02 partial", "Phase 0 evidence pull request", "PR #3 records access checks and query review merged into dev; it is not the final release PR or proof of partner approval."),
    ("2026-12-03 232550", "Supplement", "Compose persistence and image users", "A saved development profile survives the profile-service restart, and six owned images report non-root users in the Compose check."),
    ("2026-12-04 205948", "E08 partial / E09", "Owned Kubernetes persistence", "Six owned application pods are Ready and the profile survives PostgreSQL restart with a Bound 2 Gi PVC; this is a restart rollout, not rollback or full-module readiness."),
    ("2026-12-05 164845", "Supplement", "Account-service restart", "The profile container returns healthy after a Compose restart; the migration exits 0 and the owned stack remains healthy."),
    ("2026-12-05 164906", "Supplement", "Account integration smoke", "The Phase 2 HTTP smoke passes ownership, CSRF, logout and profile/conversation persistence after restart with zero model calls."),
    ("2026-12-05 165211", "E12", "Saved profile", "The signed-in profile shows saved version 2 and an 80-person-hour capacity, demonstrating the saved profile interface."),
    ("2026-12-05 165937", "Supplement", "Historical version-label defect", "An early history screen shows two revisions both labelled Version 1; retain as historical development evidence, not the corrected final interface."),
    ("2026-12-05 170032", "Supplement", "Saved clarification", "A version-2 clarification stores the student's two-person, four-week MVP scope; agent execution is still marked pending."),
    ("2026-12-05 215821", "Supplement", "Budget approval pause", "A synthetic replay run with request cap 0 pauses at WAITING_APPROVAL before dispatch and offers explicit approve or decline actions."),
    ("2026-12-05 220014", "Supplement", "Workflow activity", "The replay operational activity lists clarification, approvals, reservations, receipts, scoring and saved decisions; it is not a live M13 trace."),
    ("2026-12-05 220030", "E14 replay", "Verdict and quoted fixtures", "A completed replay produces GO 70.5 / BORDERLINE with six dimension scores and explicitly synthetic quoted evidence."),
    ("2026-12-05 220450", "E16 partial", "Revised scope history", "History preserves original and revised Coursework Deadline Planner scope with versions 1 and 2; this alone does not prove an applied minimum what-if rescore."),
    ("2026-12-05 220604", "Supplement", "Run comparison", "The interface compares all six dimensions across two replay runs; equal fixture scores are not a measured model improvement."),
    ("2026-12-05 220720", "E14 replay", "Synthetic discovery decision", "The selected synthetic deadline-planner replay is completed with GO 70.5 and an explicit no-model-calls label; it is not a live ranked Discover list."),
    ("2026-12-05 221200", "E15 partial", "Challenge input", "The completed replay card contains a competition objection and a Challenge decision button; the image does not establish an accepted evidence-backed score adjustment."),
    ("2026-12-06 120423", "E06 / E07", "Jenkins green and failing builds", "Jenkins history shows successful builds 2 and 4 around failing build 3; saved console metadata identifies the deliberate pre-delivery SHA gate failure."),
    ("2026-12-06 132721", "E06 partial", "Jenkins console and checkout", "The scd-dev build 14 console shows SCM checkout under a green build header; separate delivery/smoke JSON supplies the bounded replay result."),
]

REQUIREMENTS = [
    ("E01","Protected main settings","MISSING","No branch-protection settings image in the supplied folder."),
    ("E02","PR with required checks / final release","PARTIAL","S04/S05 show older merged PRs with zero checks; supplied history records final PR27, but no checks/approval image."),
    ("E03","Resolved merge-conflict PR","PARTIAL","S26 shows four terminal conflicts and resolution staging; the PR itself is not visible. Later human output confirms commit 4904bc1."),
    ("E04-E05","Green and failing GitHub Actions","AVAILABLE","Supplied e4.png shows 19 failing / 4 passing checks; allcheckspassed.png shows 23 passing checks. SHA not visible."),
    ("E06-E07","Green and failing Jenkins","AVAILABLE","S20 shows pass/fail history; raw build2/3/4 JSON records the expected failure cause."),
    ("E08","All application pods Ready","PARTIAL","S07 covers six owned applications plus storage, not all partner modules/jobs."),
    ("E09","Rollout","PARTIAL","S07 shows a PostgreSQL restart rollout; exact new application release identity needs capture."),
    ("E10","Rollback restoring previous release","MISSING","Saved delivery says rollback NOT_REQUIRED; restart is not rollback."),
    ("E11","Paired NetworkPolicy test","MISSING","Need same destination blocked from non-M5, allowed from M5, with DNS/internal checks."),
    ("E12","Saved profile UI","AVAILABLE","S10 shows signed-in saved version 2 and capacity."),
    ("E13","Ranked Discover results","MISSING","No complete live ranked candidate list provided; synthetic card does not establish this."),
    ("E14","Verdict card","REPLAY ONLY","S15/S18 show labelled fixtures, not real retrieved/model-scored evidence."),
    ("E15","Challenge result","PARTIAL","S19 shows typed objection, not the accepted/rejected supported outcome."),
    ("E16","What-if applied as version 2","PARTIAL","S16 shows scope-history v2; actual minimum-change action and rescored result not shown."),
    ("E17","INSUFFICIENT EVIDENCE explanation","MISSING","No such interface capture in the supplied folder."),
    ("E18","Correlated live trace","MISSING","UI activity list S14 is not a correlated M13 trace export."),
    ("E19","Metrics/dashboard","MISSING","No observed dashboard capture supplied."),
    ("E20","Post-ingestion drift report","MISSING","No observed baseline/current drift capture supplied."),
    ("E21","Retrieval result screenshot","AVAILABLE","Supplied e21.png shows 11 cards / 30 chunks and the measured 20-query retrieval results."),
    ("E22","Base/tuned/hosted comparison","MISSING","No raw paired result table or screenshot supplied."),
    ("E23 optional","Training settings/loss","AVAILABLE","Supplied Colab image shows 2 epochs / 90 steps, 426.9 seconds, loss 1.28267; GGUF hash matches."),
    ("E24 optional","Resources/HPA","RAW JSON ONLY","12 idle CI samples exist; not full application/build/inference peak evidence."),
    ("E25 optional","Calibration matrices","MISSING","Independent signed verdict labels and measured matrices absent."),
]


def evidence():
    items=[]
    for i,(stamp,req,title,caption) in enumerate(CAPTURES,1):
        src=ROOT/"SCD Project Pics Member 1"/f"Screenshot {stamp}.png"
        with PILImage.open(src) as im: size=im.size
        items.append({"id":f"S{i:02}","requirement":req,"title":title,"caption":caption,
                      "owner":"Member 1","timestamp_from_filename":stamp,
                      "timestamp_verified_independently":False,
                      "path":src.relative_to(ROOT).as_posix(),"pixels":list(size),
                      "sha256":hashlib.sha256(src.read_bytes()).hexdigest()})
    partner_captures = [
        ("e4.png", "E05 / E03 partial", "Failing GitHub Actions checks", "The supplied PR capture shows 19 failing and four successful checks, plus a Copilot conflict-resolution notice; the earlier conflict and exact SHA are not visible."),
        ("allcheckspassed.png", "E04 / E02 partial", "Successful GitHub Actions checks", "The supplied PR capture shows 23 successful checks and no base-branch conflicts; it does not display main protection settings or the exact commit SHA."),
        ("e21.png", "E21", "Measured sample retrieval", "Mahrukh's terminal shows 11 indexed cards, 30 chunks and 20 queries: keyword Recall@5 0.80 / nDCG@5 0.7815; hybrid 0.75 / 0.75."),
        ("training-evidence-colab.png", "E23", "Two-epoch Colab training run", "The supplied Colab output shows 356 examples, 90/90 steps, epoch 2, runtime 426.9 seconds and training loss 1.28267 with smoke=false; training loss is not held-out accuracy."),
    ]
    for name, req, title, caption in partner_captures:
        src = ROOT/"docs/evidence/member-2"/name
        with PILImage.open(src) as im: size = im.size
        items.append({"id": f"S{len(items)+1:02}", "requirement": req, "title": title,
                      "caption": caption, "owner": "Member 2", "timestamp_from_filename": "Not supplied",
                      "timestamp_verified_independently": False, "path": src.relative_to(ROOT).as_posix(),
                      "pixels": list(size), "sha256": hashlib.sha256(src.read_bytes()).hexdigest()})
    src = ROOT/"docs/evidence/Screenshot 2026-12-06 213400.png"
    with PILImage.open(src) as im: size = im.size
    items.append({"id": "S26", "requirement": "E03 partial", "title": "Documentation merge conflicts and resolution staging",
                  "caption": "Merging dev into member-1 produces four documentation conflicts; the resolved files are staged and a merge-commit command entered. The later human output confirms commit 4904bc1, but this capture alone does not show a PR or completed commit.",
                  "owner": "Member 1", "timestamp_from_filename": "2026-12-06 213400", "timestamp_verified_independently": False,
                  "path": src.relative_to(ROOT).as_posix(), "pixels": list(size), "sha256": hashlib.sha256(src.read_bytes()).hexdigest()})
    (ROOT/"docs/report/screenshot-index.json").write_text(json.dumps(items,indent=2)+"\n",encoding="utf-8")
    md=["# Captioned evidence index", "", "Original images are unchanged. Filename timestamps are not independently verified. No exposed credential was identified during visual review; the preflight masks its key. Historical replay and partial captures are explicitly labelled.", "", "## Required evidence coverage", "", "| ID | Requirement | Status | Interpretation |", "|---|---|---|---|"]
    md += ["| "+" | ".join(row)+" |" for row in REQUIREMENTS]
    md += ["", "## One-line captions", ""]
    for item in items:
        md += [f"### {item['id']} - {item['title']} ({item['requirement']})", f"![{item['id']}](../../{item['path'].replace(' ', '%20')})", item['caption'], f"Owner: {item['owner']}. Filename timestamp: {item['timestamp_from_filename']}. Original SHA-256: `{item['sha256']}`.", ""]
    (ROOT/"docs/report/evidence-checklist.md").write_text("\n".join(md),encoding="utf-8")
    story=[p("Evidence appendix", "TitleReport"),p("26 original screenshots from both members with one-line captions", "SubReport"),p("This appendix is excluded from the ten-page core report. Images remain unaltered. Some captures document early synthetic replay or incomplete features; captions state what they actually show. Page 2 gives the missing-evidence checklist. Screenshot dates come from filenames and are not independently verified."), table(["Range", "Contents"], [["S26","Documentation merge conflict and staging"],["S22-S25","Member 2 Actions, retrieval and full training captures"],["S01-S05","Planning, provisioning and early PRs"],["S06-S12","Persistence, profile and saved conversation"],["S13-S19","Replay approval, verdict, history, comparison and challenge input"],["S20-S21","Jenkins build history and console checkout"]],[100,650]), PageBreak(),p("Required evidence coverage", "SectionReport"),table(["ID","Requirement","Status","What remains"],REQUIREMENTS,[70,180,95,405])]
    for item in items:
        w,h=item['pixels']
        orientation="portrait" if w/h < 1.45 else "landscape"
        story += [NextPageTemplate(orientation),PageBreak(),p(f"{item['id']} / {item['requirement']}","KickerReport"),p(item['title'],"SectionReport")]
        max_w,max_h=(498,555) if orientation=="portrait" else (748,350)
        scale=min(max_w/w,max_h/h, .85)
        story.append(Image(str(ROOT/item['path']),width=w*scale,height=h*scale,hAlign="LEFT"))
        story += [Spacer(1,14),p(item['caption']),p(f"Original: {item['path']} | Owner: {item['owner']} | Filename time: {item['timestamp_from_filename']}","SmallReport")]
    doc=BaseDocTemplate(str(OUT/"fieldnote-evidence-appendix.pdf"),pagesize=landscape(A4),
        title="Fieldnote - captioned evidence appendix")
    templates=[]
    for name,size in [("landscape",landscape(A4)),("portrait",A4)]:
        width,height=size
        templates.append(PageTemplate(id=name,pagesize=size,onPage=footer,
            frames=[Frame(42,43,width-84,height-96,id=name+"-frame",leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)]))
    doc.addPageTemplates(templates);doc.build(story)


def construction():
    records = [
        ("Record A - Deterministic decisions", [
            ("Status","Implemented in M11; human batch acceptance is not recorded as a signature."),
            ("Context","Model responses can be inconsistent and cannot safely own hard gates, thresholds or resource constraints."),
            ("Options","Let an LLM choose the verdict; implement only a weighted score; use ordered deterministic gates plus tested scoring."),
            ("Decision","Use fixed Python gates, exact Fraction arithmetic, versioned goal presets, confidence, sensitivity and bounded what-if."),
            ("Why","Boundary cases and the 70.5 worked example are reproducible. Missing facts cause explicit abstention instead of fabricated zeros."),
            ("Cost","More contracts and tests; exact rules still require independent human calibration and do not prove model accuracy."),
            ("AI use","AI drafted implementation and tests. Humans executed runtime checks; no human labels or accepted-design signature invented."),
            ("References","docs/decisions/001-verdict.md and 005-verdict-engine.md; services/verdict/src/engine.py."),
        ]),
        ("Record B - Shared contracts, separate data ownership", [
            ("Status","Shared contracts and separate migration histories implemented; full runtime isolation needs acceptance evidence."),
            ("Context","Two members build many independently deployable modules; copied schemas and competing migrations drift."),
            ("Options","Duplicate JSON structures; one monolithic shared database writer; packaged typed contracts with separate app/knowledge owners."),
            ("Decision","Keep Pydantic records and generated JSON Schema in contracts/. Separate application and KB migration histories, credentials and APIs."),
            ("Why","Contract validation catches incompatible payloads while clear ownership prevents two modules from changing the same tables."),
            ("Cost","Interface coordination, schema versioning and explicit integration tests. File presence alone does not prove least-privilege runtime isolation."),
            ("AI use","AI drafted contracts and integration checks; partner acceptance is not inferred from a merge or a generated schema."),
            ("References","docs/decisions/002-contracts.md; contracts/; services/profile/migrations/; services/kb/migrations/."),
        ]),
        ("Record C - Durable workflow and budget reservations", [
            ("Status","Persisted workflow/replay implemented and exercised in owned Compose/Kubernetes smoke; full live call accounting remains separately scoped."),
            ("Context","Parallel validators, approvals and restarts can lose progress or spend the same resource allowance twice."),
            ("Options","In-memory task state and optimistic cost estimates; sequential one-shot requests; durable state transitions and atomic reservation/settlement."),
            ("Decision","Persist runs, revisions and event cursors. Reserve before dispatch, claim once, settle known usage and wait for explicit approval before exceeding caps."),
            ("Why","Observed replay restart tests retain pending state, resume approvals and preserve idempotency; SSE can reconnect using a sequence cursor."),
            ("Cost","More state, reconciliation paths and concurrency tests. Unknown external outcomes must not be silently refunded or retried."),
            ("AI use","AI drafted state machine, tests and explanatory notes. Humans ran the deployment checks; replay usage remains labelled synthetic."),
            ("References","docs/decisions/006-persisted-workflows.md; services/orchestrator/; phase-04-workflow-*.json."),
        ]),
    ]
    md=["# Three short design decision records", "", "These summarize implemented choices using Guide Section 11.1. They do not forge team acceptance or replace the six detailed ADRs in docs/decisions/.", ""]
    story=[p("Construction records", "TitleReport"),p("AI usage, design decisions and contribution declaration", "SubReport"),p("This supplement accompanies the core report. The full chronological AI log remains docs/ai-usage-log.md. The next three pages give short decision records using the teacher's fields. The last page is an unsigned human contribution declaration."),table(["Date / tool", "Request and generated work", "Review / reason"], [
        ["3 Dec / Codex","Read requirements; propose architecture, contracts and plan.","Source ambiguities and pending human agreement recorded."],
        ["3-5 Dec / Codex","Accounts/UI, verdict/workflows, tests, deployment scripts and teaching notes.","Humans ran commands; AI fixed reported failures and kept replay scope explicit."],
        ["6 Dec / Codex","Jenkins diagnosis, source integration and type fixes.","Known dev receipt retained; Windows security unchanged; real model/data acceptance not inferred."],
        ["6 Dec / Codex","Report, captioned appendix and contribution sheet.","Source claims cross-checked; previous combined-source 208-test pass retained; no new project tests during finalization; hours supplied by user."],
    ],[95,210,205]),Spacer(1,18),p("Attribution and review", "SubReport"),p("AI-assisted drafts are disclosed, including Member 1 retrieval queries. The AI did not independently author human gold labels, sign contributions, invent training/quality numbers or run Git/cluster/provider operations. The partner report draft is retained separately; this report corrects unsupported claims and attributes manifest-only results."),p("Signatures and partner review are human actions. Both members should read this report and the contribution sheet before submission. A signature is not generated automatically.")]
    for title,fields in records:
        story += [PageBreak(),p(title,"SectionReport")]
        md += [f"## {title}", ""]
        for label,value in fields:
            story += [p(label,"SubReport"),p(value)]
            md += [f"**{label}:** {value}", ""]
        slug={"Record A - Deterministic decisions":"deterministic", "Record B - Shared contracts, separate data ownership":"contracts", "Record C - Durable workflow and budget reservations":"workflows"}[title]
        single=[f"# {title}", "", "Submission summary of the detailed ADRs; human acceptance is not fabricated.", ""]
        for label,value in fields:
            single += [f"**{label}:** {value}", ""]
        (ROOT/f"docs/decisions/report-summary-{slug}.md").write_text("\n".join(single),encoding="utf-8")
    (ROOT/"docs/report/design-decisions-summary.md").write_text("\n".join(md),encoding="utf-8")
    story += [PageBreak(),*contribution_story()]
    SimpleDocTemplate(str(OUT/"fieldnote-construction-records.pdf"),pagesize=A4,leftMargin=42,rightMargin=42,topMargin=53,bottomMargin=43,title="Fieldnote - AI and design/contribution records").build(story,onFirstPage=footer,onLaterPages=footer)


def contribution_story():
    return [p("Human contribution declaration","SectionReport"),p("UNSIGNED - BOTH MEMBERS MUST REVIEW AND SIGN", "KickerReport"),table(["Area","Member 1","Member 2"],[
        ["Identity","Shayan Tariq\n24I-3024\nShayan-Tariq185","Mahrukh Masroor\n24I-0778\nmahrukh-m"],
        ["Ownership","M1 UI/gateway; M2 accounts/cache; M3 workflows; M8 ideation; M11 verdict; central Compose/K8s/Jenkins.","M4/M5 sources/tools; M6/M6i KB/ingestion; M7 analysis; M9 validators; M10/M10t scorer/training; M12/M13 critic/ops; Actions/eval."],
        ["History examples","3f89dff, 8a174a1, 3829e67, a3ba728, c87ecf8, 8e05c96; later member-ref work: 13250ee, 8e8b994, 549b260, 70c76bf.","c243241, 8805294, b11b50e, 5de3c1a, 325f1b4, 0ddb647, 4e2c593, 69e976b."],
        ["PR evidence","Supplied history records member PR merges 12-21 and 23; earlier observed UI shows PR2/3.","Supplied history records member PR merges22/24/26 and dev-to-main release PR27."],
        ["Partner reviews","No formal review record provided; enter actual reviewed PRs before signing.","No formal review record provided; enter actual reviewed PRs before signing."],
        ["Approximate hours","25 hours (reported by Member 1)","25 hours (reported by Member 1 for teammate; Member 2 must confirm)"],
        ["Human labels/checks","Ten AI-assisted user-submitted relevance-confirmed queries; signed model/verdict checks not supplied.","Retrieval worksheet work recorded; signed model/verdict checks not supplied."],
        ["Signature","\n________________________\n\nDate: __________________","\n________________________\n\nDate: __________________"],
    ],[91,209.5,209.5]),Spacer(1,12),p("We confirm that our stated work and approximate hours are accurate, that AI assistance is disclosed, and that any outstanding checks or missing evidence are not represented as completed.","SmallReport"),p("Basis: user-supplied 47-entry partial git log --all excerpt, deduplicated without running Git. Author aliases were mapped to the named humans by the user context. Commit authorship is not proof of a formal review, current main reachability or hours. Retain the full history/PR access for graders.","SmallReport")]


def signing_report():
    story = contribution_story()
    grid = story[2]
    grid._cellvalues = grid._cellvalues[:-1]
    grid._nrows -= 1
    grid._argH = grid._argH[:-1]
    grid._rowHeights = grid._rowHeights[:-1]
    story += [Spacer(1, 45), table(["Shayan Tariq - 24I-3024", "Mahrukh Masroor - 24I-0778"],
        [["Signature: _________________________\nDate: _____________________________", "Signature: _________________________\nDate: _____________________________"]], [255,255])]
    SimpleDocTemplate(str(OUT/"fieldnote-contributions-to-sign.pdf"), pagesize=A4,
        leftMargin=42,rightMargin=42,topMargin=53,bottomMargin=43,
        title="Fieldnote - human contribution declaration").build(story,onFirstPage=footer,onLaterPages=footer)


def main():
    report(); evidence(); construction(); signing_report()
    checks={"date":"2026-12-06","source_dev":"2f8c41f (human synchronization output)",
            "offline_test_run":{"command":".venv/Scripts/python.exe -m pytest -q","passed":208,"warnings":1,"seconds":39.47,"scope":"Previously run combined source; no new tests during report finalization"},
            "pdfs":{},"visual_review":"PENDING_RENDER_INSPECTION"}
    for f in OUT.glob("fieldnote-*.pdf"):
        r=PdfReader(f)
        checks["pdfs"][f.name]={"pages":len(r.pages),"bytes":f.stat().st_size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest(),"all_pages_have_text":all(bool(x.extract_text()) for x in r.pages)}
    assert checks["pdfs"]["fieldnote-final-report.pdf"]["pages"]==10, checks["pdfs"]
    (ROOT/"docs/report/report-build-checks.json").write_text(json.dumps(checks,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(checks,indent=2))


if __name__=="__main__":
    main()
