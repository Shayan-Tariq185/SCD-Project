# Member 1: SCD project context, master prompt and phase guide

**Read this file in full before implementation.** It is a self-contained guide for one of two teammates. It contains the project explanation, shared contracts/rules, your eight gated phases (0–7), and human-run Windows/Colab command playbooks. It does not contain a completed implementation.

**How to use:** Choose your role with your partner, give this entire file and the teacher's two PDFs to your coding assistant, open the repository locally, and use the start-up instruction in the role-specific phase section. Start Phase 0 only. Keep the file as project context and preserve progress/demo notes in the repository.

**Navigation:** [Project and master prompt](#scd-project--shared-context-and-operating-contract) · [Your phase plan](#member-1--role-specific-phase-plan) · [Commands](#shared-command-playbook--humans-run-these-commands).

# SCD PROJECT — SHARED CONTEXT AND OPERATING CONTRACT

Prepared for CS4032 Software Construction and Development, FAST-NUCES. Repository: https://github.com/Shayan-Tariq185/SCD-Project

Source of truth: `Project (2).pdf` (Description, 6 pages) and `Project_Guide (1).pdf` (Guide, 8 pages). The assignment permits AI assistance but makes both students responsible for understanding the code and recording AI use. These instructions are an implementation plan, not a claim that the project already works. Keep copies of the teacher's PDFs available to the coding assistant. If a rule conflicts, quote the PDF and reconcile it explicitly; never silently drop requirements.

Target: finish implementation and evidence by Saturday **5 December 2026**, rehearse then, submit Sunday **6 December 2026**. Both students use Windows, 16 GB RAM, no GPU. Use free tools only. Training takes place on a free Colab GPU, with Kaggle as a backup; availability is not guaranteed. No paid API, billing upgrade, paid cloud, or paid GPU is authorized.

## 1. Understand the project before writing code

We are building **an evidence-based project idea generator and validator for students**. It is a complete web product, not simply a chat box around a language model.

A student first signs up and saves a profile: skills, hours per week, weeks available, team size, computing resources, interests, and goal (startup, portfolio, or course project). The application uses those constraints when judging ideas. The same idea may fit a team with 200 available hours but fail for a solo student with 20 hours.

There are two user journeys:

1. **Discover:** The student asks for ideas, either generally or in a niche. The system searches a knowledge base of real public products and problems, studies niches and trends, and uses an Ideator, Gap Analyst and Skeptic in a bounded debate. It returns ranked ideas with evidence, verdicts and short explanations. Proposed ideas must go through the same validator used for submitted ideas.
2. **Validate:** The student submits an idea. The system asks only useful clarifying questions, retrieves evidence, calculates features, runs four scoring agents concurrently, checks claims, and computes GO, PIVOT, NO-GO or INSUFFICIENT_EVIDENCE. A verdict card explains every gate, all six scores, citations, confidence, weights, stability, and changes that could help.

The student watches live progress, tool calls and spend; approves or declines expensive work; challenges claims; applies a what-if change to obtain version 2; and compares ideas and previous versions. An unsupported claim must be removed or explicitly marked unsupported. A lack of evidence must cause abstention, never an invented citation.

The **LLM does not decide the verdict**. It provides evidence-backed scores. A deterministic Python program decides the verdict by fixed, tested rules. RAG means retrieving relevant material before generating or scoring. Fine-tuning means actually updating a small model's weights with a real training run; a different prompt or a downloaded base model is not fine-tuning. AgenticOps means recording agent steps, limiting resources, replaying runs, measuring behavior, and reporting drift.

The product must run as separate containerized modules on Kubernetes. Docker Compose is for local development. GitHub Actions checks pull requests; Jenkins builds and delivers merged code and runs nightly evaluation. Tests, measured results, real screenshots and an honest report are part of the assignment.

## 2. Mandatory behavior of the coding assistant — MASTER PROMPT

Act as my senior SCD implementation mentor and coding partner. Read this whole file, inspect the existing repository and any AGENTS.md instructions, and work only on my assigned ownership. Treat this file as persistent context across sessions. Do not generate the entire project in a single uncontrolled action.

### Execution permissions

- You may inspect files, write code/documentation, and run **local, bounded, offline tests, lint and type checks** using already installed dependencies. Temporary local test servers are allowed only for those checks, with no external calls, then stop them.
- **Show commands; do not execute** Git/GitHub commands (including commits, branch changes, pushes, merges and gh commands), Docker/Compose, kubectl, Minikube, Jenkins operations, installations, migrations against persistent databases, ingestion, downloads of models/data, training, hosted API requests, or infrastructure-changing commands. This includes wrappers, terminals, subprocesses, MCP tools and scripts that indirectly do those things. No “I ran it for convenience.”
- If a local check requires infrastructure or packages, provide the exact human-run command and wait for the result. Do not mark it passed by reading the code. Existing test fixtures must run offline. No credentials in commands, logs, screenshots or git.
- Provide commands in **PowerShell** for Windows, from the repository root unless stated otherwise. Provide **separate labelled Linux/Colab cells** only where required. Never mix Bash quoting, `export`, or line-continuation backslashes into PowerShell instructions. Use `curl.exe` rather than the PowerShell `curl` alias if giving curl commands.
- Explain what each command does, the working directory, expected result, screenshot to take now, and the next verification. Stop on the first failure. For PowerShell native commands, check `$LASTEXITCODE`; do not continue after a failed build/apply/test. Never silently delete a cluster, volumes or data, force-push, reset work, bypass protection, or fabricate a human's review.

### Strict phase gate

Start at Phase 0. Do not implement a later phase until I explicitly say **“Approve phase N. Proceed to phase N+1.”** Approval is for one transition only. “Looks good” may be clarified if ambiguous; it is not blanket permission for all future phases. Correcting a failed check stays inside the current phase. A dependency placeholder does not make integration complete.

At every gate create/update `docs/progress/member-N.md` and a phase checklist. Use these exact statuses: `NOT_STARTED`, `IN_PROGRESS`, `BLOCKED`, `AWAITING_USER_VERIFICATION`, `VERIFIED_AWAITING_APPROVAL`, `APPROVED`. “Verified” means the required checks actually ran, evidence exists, and dependencies are integrated. A PR not yet reviewed/merged must be shown as pending when that is a phase requirement.

Maintain a table with requirement, owning file, verification method, actual result/evidence path and status. Do not infer success from a command being suggested. For human-run commands, ask me for the relevant output, inspect it, and check that the screenshot/artifact actually exists. If you can inspect my local artifacts, do so. Avoid requesting secrets or huge logs. You may say “implementation finished, waiting for verification”; you may not say “phase completed” while required work is missing.

At the end of **every phase**, create `docs/demo/member-N/phase-XX.md` in simple English with:

1. What this phase adds to the real product and why it was needed.
2. Starting situation → exact steps → final behavior, in chronological order.
3. Files/functions with links and the important lines or concepts a teacher may ask about.
4. A concrete example input and output, following the request through each component.
5. Commands used, checks that really ran, their results, and remaining blockers.
6. New vocabulary explained simply, plus at least five demo/viva questions with short answers.
7. A 60–90 second spoken explanation and a short live-demo sequence.
8. Screenshots captured in this phase, with filenames and one-line captions.
9. My work versus partner dependencies; record AI suggestions and what we reviewed/changed.

After a substantial function (for example hybrid retrieval, gate calculation, approval resume, or schema validation), add a short function walkthrough to that phase note: inputs, algorithm, output, errors and how it was tested. Do not leave all teaching material until the final day. Also explain the phase in chat in easy English, list tests and pending commands, then stop at the approval gate. Final output at a gate: “Status: ...; verified ...; pending ...; demo note ...; commands for you ...; awaiting phase approval.”

Never fabricate data provenance, human labels, training, tokens, costs, evaluation numbers, pipeline runs, screenshot results or contribution history. Recorded fixtures are useful for tests but must be labelled; they cannot satisfy live-training, live-source or deployment evidence. If a hard requirement cannot be met, record the blocker and explain it rather than claiming completion.

## 3. Fair ownership and collaboration

Roles are choices, not assignments to a particular person. Member 1 owns the application, workflows, verdict and delivery. Member 2 owns evidence, scoring, guardrails, observability and PR quality. Avoid splitting a single page halfway between students.

| Work package | Member 1 | Member 2 |
|---|---|---|
| Product and accounts | M1 UI + API gateway; M2 profile/session/cache and application migrations | Review contracts, privacy and evidence display |
| Agent workflows | M3 orchestrator; M8 Ideator/Gap Analyst/Skeptic and Discover | M4 scouts; M7 niche/trend analysis; M9 four validation agents |
| Evidence | Integrate evidence in UI and workflow | M5 controlled tools; M6 RAG; M6i ingestion, snapshots, retrieval evaluation |
| Decision and models | M11 deterministic verdict, sensitivity, what-if and tuning | M10 scorer/model service; M10t real fine-tuning and model comparison; M12 critic |
| Operations | Budget reservation and approval state in M3; client dashboard integration | M13 traces, replay, evaluation harness, drift and metrics/dashboard data |
| Platform M14 | Compose, central Kubernetes objects/policies, Jenkins and deployment/rollback | GitHub Actions, retrieval/behavior/image-scan gates; module Dockerfiles and deployment specifications for own services |
| Human work | 30+ fine-tuning hand-checks, independent verdict labels, partner PR reviews, own screenshots and report sections | 30+ fine-tuning hand-checks, independent verdict labels, partner PR reviews, own screenshots and report sections |

Indicative effort points (relative sizing, **not guaranteed hours**): Member 1 product/accounts 14, orchestration/ideation 13, verdict/tuning 11, Compose/Kubernetes 13, Jenkins/evidence/report 9 = **60**. Member 2 scouts/tools 8, RAG/ingestion 13, trends/validators/critic 10, fine-tuning/model 13, AgenticOps/evaluation 10, Actions/evidence/report 6 = **60**. Re-estimate after Phase 1 and move an intact task by agreement if one side is materially overloaded. Equal work means meaningful engineering/review, not manufactured equal commit counts.

Both members author and review real PRs and must explain the whole system. Each author writes their own service Dockerfiles, unit tests, API examples and deployment resource recommendations. Member 1 integrates those into the shared platform. Member 2 must hand over runnable job images, schemas, commands, seeds and resource measurements, rather than leaving platform discovery to Member 1.

### Ownership boundaries

- Member 1: `services/ui`, `services/gateway`, `services/profile`, `services/orchestrator`, `services/ideation`, `services/verdict`; `docker-compose.yml`; `k8s/`; `Jenkinsfile`; `infra/jenkins/`; deployment/health/smoke scripts; application DB migrations; own docs and tests.
- Member 2: `services/scouts`, `services/tools`, `services/kb`, `services/analyst`, `services/validators`, `services/scorer`, `services/critic`, `services/agentops`; `jobs/ingestion`, `jobs/finetune`, `jobs/evaluation`; `rubrics/`, `prompts/`, data/evaluation assets, knowledge DB migrations; `.github/workflows/`; own docs and tests.
- Shared through reviewed contract PRs: `contracts/`, root dependency/tool configuration, `.env.example`, root README, `config/`, integration tests and final report. Member 1 bootstraps these; Member 2 extends them through focused PRs. Keep application and knowledge Alembic histories separate. Do not have two migrations race to own the same tables.
- Root Compose, Kubernetes and Jenkins files have one integration owner. Member 2 supplies per-service requirements in `docs/handoffs/member-2-services.md`; request a change rather than editing those files concurrently. Each member keeps a separate persistent branch (`member-1` or `member-2`), opens small phase/task PRs into `dev`, and merges the latest `dev` back into their branch before the next task. Keep one active PR per member branch; do not delete these branches after merging.

### Required branch flow — member branches → dev → main

| Branch | Purpose | Allowed updates |
|---|---|---|
| `member-1` | Member 1 implementation and phase notes | Member 1 commits/pushes; merge `origin/dev` into it to synchronize |
| `member-2` | Member 2 implementation and phase notes | Member 2 commits/pushes; merge `origin/dev` into it to synchronize |
| `dev` | Shared integration, testing and ongoing Kubernetes delivery | Reviewed PRs from the two member branches only, after one-time branch creation |
| `main` | Final submission/release | One final reviewed `dev` → `main` release PR after both members approve release readiness |

Use this team-selected workflow consistently even though the teacher's guide illustrates short-lived task branches. Preserve its underlying protections: small changes, linked issues, partner reviews, required checks, meaningful history and no direct pushes to protected branches. Only the minimal empty-repository seed commit and initial creation of `dev` are bootstrap exceptions. No implementation-phase PR targets `main`. Do not merge member branches directly into `main` or merge `dev` into `main` after every phase.

Protect **both `dev` and `main`**, require one partner review and the actual Actions checks, and disable automatic branch deletion so persistent member branches (and `dev` after release) survive. Use **merge commits**, not squash/rebase merges, for repeat PRs from these persistent branches and for the final release; this preserves ancestry and avoids repeated old changes. Synchronization uses ordinary merges, never force-pushes/rebases. Close and merge the current phase PR before adding the next task to that same branch, then synchronize from `dev`.

GitHub Actions runs on PRs targeting `dev` and `main`; integration push checks may also run on both. Jenkins deploys merged **`dev`** commits to the test Kubernetes environment and runs nightly evaluation from `dev`. The final `dev` → `main` PR runs full required checks and receives partner approval; after its merge Jenkins verifies/builds/releases the exact new **main SHA**, whose merge commit may differ from the tested dev SHA. Do not require a post-merge main Jenkins status as a pre-merge check that could never exist. Final release waits, smoke checks and evidence audit must pass before submission. Ongoing progress/handoffs are merged into `dev`; `main` stays at its seed until the final release stage.

## 4. Common implementation decisions to freeze in Phase 0

Use Python 3.12 + FastAPI/Pydantic for backend services, TypeScript + React/Vite for UI, SQLAlchemy/Alembic for persistence, Postgres with pgvector for both SQL and vector storage, Redis for TTL caches, and HTTP JSON between services. Postgres full-text search + vector similarity + reciprocal-rank fusion + a real second-stage reranker provide hybrid retrieval. A small local cross-encoder can rerank the top 10–20 results; cache/batch it and measure CPU RAM. If a deterministic reranker is chosen instead, document its features and evaluate it against a baseline rather than calling RRF alone “reranking.”

The vector store can share the Postgres instance; it does not need its own process. Separate schemas/credentials protect ownership. Set service URLs through environment variables and Kubernetes DNS. Browser requests go through a relative `/api` reverse proxy; UI API base must be configurable at runtime. Never bake a laptop's localhost into an image. SSE is sufficient for live events. Redis is a cache, not the source of truth.

Deploy **every module as a separate unit**, including M2's backend and M4's scout service. M1 uses UI and gateway images. Keep M4, M7, M8, M9 and M12 distinct even if all use a shared Python library. M6i ingestion and M10t fine-tuning have their own job Dockerfiles; M10t's reproducible notebook is run on Colab GPU, not forced onto a laptop's CPU. CPU evaluation/import jobs run in Kubernetes. This exceeds the guide's six-image floor and honors the stronger one-module-per-container requirement. Add `/health` and `/ready` to each long-running service, probes, measured requests/limits, and internal Services. Jobs need successful termination/backoff/resource limits rather than HTTP health endpoints.

Shared code is a versioned local package installed at build time from the repository root build context. Do not copy incompatible schema implementations into each service. Every image is multi-stage, non-root, version/digest-pinned where feasible, has a `.dockerignore`, and is tagged by commit SHA. Freeze exact compatible package/model/action revisions after the initial smoke check; do not treat old example versions in the PDFs as current installation instructions.

### Free sources and hosted model

- Sources: Hacker News official Firebase API (`hacker-news.firebaseio.com`), GitHub REST (`api.github.com`), Stack Exchange public questions API (`api.stackexchange.com`, e.g. Stack Overflow product/tool pain). These three are a documented design choice under the description's public-source examples, not a claim that Stack Exchange is named in the PDF. Treat Q&A as problem evidence, not fictional launched startups. Preserve record type and unknown fields. If the teacher restricts sources to named examples, record this choice for clarification; do not invent Reddit/Product Hunt access.
- Collect **at least 1,500 real, useful, deduplicated cards** across three source platforms; aim initially for about 500 each, replace unusable cards and report actual per-source counts. HN Show/Ask items, GitHub repository descriptions/selected public issues, and relevant Stack Exchange questions can form different card types. A platform count is not the same as independent-source count. Copies of one announcement do not count as independent evidence.
- Use official APIs, allowlists, per-host throttling, caching, backoff, timeouts, robots/terms where applicable, and a clear User-Agent. Retain only needed public text, URLs and provenance. Keep attribution/license metadata, especially for Stack Exchange text. Do not retain author email, private data, or scrape logged-in pages. No broad GitHub repository crawling without a budget. Snapshot permitted data for reproducible demos.
- Free hosted fallback/label-drafting/comparison: try a **currently free-tier Gemini API model**, selected only after checking current availability and an actual minimal human-run request. Put its ID in `HOSTED_MODEL_ID`, never assume a model name or quota. Phase 0 may use a standalone human-run host request as a provisioning preflight before M5 exists; repeat it through M5 once deployed. ChatGPT Plus does not provide an API key for this project. No billing enablement. Inspect free-tier limits before creating the dataset; schedule/cache batches over remaining days. If unavailable, try another genuinely free hosted provider under its terms and document the change; do not equate a local model with the required hosted comparison.
- External runtime requests, including hosted fallback, go through M5. Use a typed `/llm` operation in addition to `/fetch`, with credentials only in M5 and safe operation-specific payloads. Never offer an arbitrary authenticated proxy. Colab training/downloads and CI image pulls are explicitly build/offline tooling, not runtime agent egress. Preload embedding/reranker/model artifacts through a documented import process; runtime services remain offline except M5.
- Budget requests/tokens/pages/steps as well as dollars. A free request can consume quota even with actual billed cost $0. Record actual tokens/elapsed time and a versioned pricing assumption; do not invent a dollar value or confuse an estimate with an invoice.

### Small-model plan on your hardware

Use `Qwen/Qwen2.5-1.5B-Instruct` as the initial candidate (1.5B, Apache 2.0 model card), QLoRA/LoRA using PEFT/TRL or Unsloth on Colab. Pin the selected model commit and compatible dependencies after a minimal training smoke test. Suggested starting parameters, to measure and adjust: sequence length 1024, LoRA rank 8 or 16, micro-batch 1–2, gradient accumulation 8, 1–2 epochs, learning rate around 2e-4, fixed seed. These are proposed settings, not measured outcomes.

Keep **at least 300 training examples after splitting**, plus at least 60 human-checked held-out examples. A practical starting dataset is 420+ usable examples, split by idea into training/validation/test, then assert the final train count remains >=300. Have 60+ human-reviewed evaluation rows cover all six dimensions and score levels; all rows of a held-out idea stay out of training. If grouped splitting changes counts, collect more. Both members hand-check >=30 and record names/corrections; an LLM must not impersonate them. The separate verdict tuning/holdout idea set must never enter scorer training, including indirect duplicated variants.

Train for real, save logs/config/checkpoints, merge the adapter, export a CPU-friendly quantized GGUF if supported and tested, and serve your **own fine-tuned artifact**, not the publisher's prequantized base. A FastAPI scorer can load llama.cpp through a pinned CPU binding. Store weights outside git (free Hugging Face model repo or permitted release asset), record URLs/checksums/license, and mount/import them into a PVC. Runtime readiness fails when the required artifact is missing. Compare base, fine-tuned and hosted models on exactly the same held-out cases. If GPU/quota is unavailable, leave that phase blocked with saved work; a placeholder table is not completion.

On 16 GB RAM, avoid running Compose, the full Kubernetes stack and notebook kernels together. Start Minikube with a measured allocation (initial suggestion 4 CPUs/8 GB, only if available), one replica per service except the demonstrated rolling-update case, small model context and serialized CPU model inference. Four validation agents are logically concurrent; the CPU scorer may queue their requests. Record this distinction. Use lightweight AgenticOps JSON dashboard instead of a separate Grafana stack if resources require it. Set final requests and limits from actual `kubectl top`/load measurements. The model may need a larger share; if 8 GB is insufficient, adjust within the laptop's capacity and re-measure. The other laptop can host Jenkins with a securely configured connection to the deployment cluster; never pretend two independent Minikube clusters are one cluster.

## 5. Contracts all services must share

Create JSON Schema/Pydantic definitions under `contracts/`, example valid/invalid payloads, contract tests, request IDs, run IDs, errors, timeouts and idempotency rules. Service-to-service JSON is validated on input and output.

| Record | Required content |
|---|---|
| Profile | user_id, skills, hours_per_week, weeks_available, team_size, compute, goal, interests, version; define whether hours are per member and store that assumption |
| Idea card | stable id, name/title, summary, problem, customer, niche_tags, stage/funding nullable or unknown, source/platform, public URL, published_at, fetched_at, cleaned text, record_type, source identity/license |
| Evidence | evidence_id = card_id#chunk_id, card_id, exact supporting quote, source/platform, URL, retrieved_at; independent provenance group |
| DimensionScore | dimension, score 0–5, confidence 0–1, evidence_ids, computed features, reason, rubric_version, model ID/version; explicit abstention if unsupported |
| Gate facts | independent-source count, platform count, estimated effort, available hours, named risk blocker, duplicate product ID/name and same-user/core-feature match; traceable evidence |
| Verdict | idea_id/version/run_id, verdict, stability, score, confidence, gates/reasons, weights, thresholds/floor, six scores, weakest dimension, what_would_make_go, sensitivity scenarios, engine/rubric/profile/config/model versions |
| Trace | run_id, step_id/parent_step, agent, kind/tool, sanitized input/output, tokens_in/out, cost_usd and pricing metadata, latency_ms, retries, model, cache_hit, error, timestamp |
| Run/events | state, monotonic event sequence, actor/owner, budget/reservations/spend, approvals/clarifications, timestamps, result/error; SSE reconnect cursor |

Gateway API capabilities: `POST /auth/register`, `POST /auth/login`; `GET/PUT /profile`; `POST /discover`, `POST /validate` return run IDs; `GET /runs/{id}` and `/runs/{id}/events`; `POST /runs/{id}/answer`, `/runs/{id}/approve`; `POST /ideas/{id}/challenge`, `/ideas/{id}/whatif`; `GET /ideas`, `/ideas/{id}/versions`, `/compare`; metrics/dashboard endpoints. Document any naming differences. Enforce ownership on all run/idea/approval/history endpoints; a second user must not read or approve another user's run.

Internal required operations: M5 `POST /fetch` plus controlled hosted inference; M6 `POST /search`; M10 `POST /score`; M11 `POST /verdict` and `/whatif`; M12 `POST /check`; M13 `POST /trace` and `GET /runs/{id}/trace`. Add documented internal endpoints for profiles/persistence, scout jobs, trends, generation, validation and orchestrator runs. Browser only accesses M1; no direct model/scout calls.

Data includes application tables for users, profiles, ideas, versions, verdicts, dimension scores, approvals, traces index and conversations. Knowledge tables include cards, source provenance, chunks/vectors, niches, monthly niche_stats and ingestion_runs. Store model/prompt/rubric/config versions with results. Do not cache without user/profile/idea version, rubric/config/model version and evidence snapshot/version; give caches TTLs and surface hits.

## 6. Exact verdict behavior and ambiguities to resolve honestly

Six dimensions are demand_pain, competition, differentiation, feasibility, risk and learning; higher always means better. Four parallel M9 agents produce six outputs: Demand/Pain → demand_pain; Competition/Differentiation → two scores; Feasibility → feasibility and learning; Risk → risk. This mapping is our documented implementation choice to supply the required learning dimension. Every score has features, a locked rubric and real evidence. Missing required scores must cause abstention, never score zero disguised as a valid assessment.

Hard gates, evaluated in this order:

1. Evidence: >=3 independent sources across >=2 platforms, otherwise INSUFFICIENT_EVIDENCE. Multiple chunks from one card are one source. Correlated copies are one provenance group. Count only valid relevant evidence used, not all cards in the database.
2. Feasibility: estimated effort fits available hours; otherwise NO-GO with hours gap. Define profile hours semantics in an ADR. If hours are per person/week, capacity = hours_per_week × weeks_available × team_size; do not multiply a team-total input twice.
3. Risk: no named legal/safety blocker; otherwise NO-GO with blocker.
4. Duplicate: same core product for same user fails unless differentiation >=3; otherwise NO-GO with actual existing product ID/name.

Then weighted total = sum(weight × score)/5, with weights summing to 100:

| Goal | Demand | Competition | Differentiation | Feasibility | Risk | Learning |
|---|---:|---:|---:|---:|---:|---:|
| Startup |25|20|20|15|15|5|
| Portfolio |15|15|15|25|10|20|
| Course project |10|10|15|35|10|20|

Confidence = `0.7 * mean(six confidences) + 0.3 * min(1, independent_sources/5)`. Below 0.5 → INSUFFICIENT_EVIDENCE; exactly 0.5 proceeds. Default T_go=70, T_no=50, floor=1.5. If score <50 → NO-GO. Else if score >=70 AND all first five dimensions >=1.5 → GO. Else → PIVOT and name the weakest dimension. Learning is excluded from the floor. A floor breach must not turn a below-50 NO-GO into PIVOT; this precedence follows Description §5.3. Keep enum names consistent, displaying readable spaces in the UI.

Challenges: each accepted, supported objection lowers its matching score by 0.5, capped at a total score reduction of 1.0 per dimension for a challenge assessment; confidence falls 0.1 per accepted objection, clamped to [0,1]. Deduplicate objection IDs and make retries idempotent; unsupported objections change nothing. Record original/adjusted values. Resolve any repeated-challenge semantics in an ADR and test them; do not let retries keep subtracting scores.

Sensitivity: **Description §5.3 says least-confident score**, while a figure says weakest score. Follow the explicit text, record the discrepancy. Run 12 weight scenarios (each of six weights ±20% relative), share the balancing difference among the other weights proportionally so total remains 100; also run the least-confident dimension ±1, clamped to [0,5], with deterministic tie-breaking. Recompute all affected rules, including the duplicate exception. Any verdict change → same baseline verdict with `stability=BORDERLINE`, and show actual flipping scenarios; BORDERLINE is not a fifth verdict. Keep baseline plus 14 documented scenarios.

What-if: compute the smallest change **under an explicit search space and cost metric**, not an unsupported universal promise. Start with a finite grid of 0.5-point score improvements and specific profile/scope changes, deterministic tie-breaking, no evidence fabrication. Distinguish provisional score scenarios from feasible user changes. Blockers and insufficient evidence require real evidence/effort changes, not cosmetic score adjustment. Applying a change re-runs affected retrieval/scorers/gates, creates immutable version 2, and preserves version 1. A suggested GO is not guaranteed after real rescoring.

Worked example from Description: Portfolio scores 3.5,2,3,4,3.5,4.5 → 70.5. Lower feasibility weight from 25 to 20, redistribute 5 points proportionally → approximately 69.87, so baseline GO is BORDERLINE. Raise competition from 2 to 3 →73.5, approximately73.07 in that same feasibility scenario. **That one scenario does not prove stability across all 14 scenarios:** the least-confident score perturbation can still flip it. Test full sensitivity and report the actual outcome; do not hardcode the guide's illustrative conclusion. Keep M11 entirely LLM-free.

## 7. Verification, evaluations and final submission

- Retrieval: >=20 **human-written** queries with relevant card IDs, Recall@5 and/or nDCG@5, versioned snapshot and baseline, regression gate. Each member writes 10+ queries; LLM can suggest drafts but must not falsely label them human-written. Preserve query/card-ID links after indexing.
- Fine-tuning comparison: base vs fine-tuned vs hosted on identical human-checked held-out cases; MAE, share within one score point, valid-JSON rate, valid evidence-ID share, latency and cost/score. Show sample size, hardware/provider/revisions, retries/fallbacks, and one actual case where tuning did not help. Report raw outputs and native validity **before repair/fallback** separately from end-to-end success so a fallback cannot hide a bad model.
- Verdict calibration: both members independently label a separate set (suggest 24+ ideas split into tuning and untouched holdout, not a teacher-specified minimum), including GO/NO-GO/borderline/thin evidence; reconcile disagreements with names and reasons. Show baseline and tuned confusion matrices, held-out results and the particularly harmful human-NO-GO→system-GO error. Never train scorer on these ideas. Store final weights/thresholds/floor in ConfigMap and version them.
- Behavior tests use recorded model/tool responses offline: invalid scorer JSON (retry once, then hosted fallback), timeout, empty source, poisoned page. Also test budget/approval, citation support, isolation, run replay, cache invalidation and partial refresh.
- AgenticOps: run-level trace, replay using recorded tool results, counters for tokens/pages/steps/cost, versioned prompts/rubrics, nightly evaluation as a Kubernetes Job, post-ingestion freshness/niche/verdict-distribution drift and dashboard (cost per verdict, latency/agent, cache hits, fallbacks, approvals, blocked injections). A replay is labelled replay and is not a new live observation.
- Security: M5 only external egress, default-deny NetworkPolicy + DNS and required internal flows; inspect redirects/resolved IPs to prevent SSRF/private IP/metadata access, cap payload sizes. Sanitizing text alone cannot prove injection safety; treat retrieved text as untrusted data and never permit it to override instructions, call tools or decide verdicts. Verify with poisoned fixtures.
- Git: protect dev and main, PRs only, required checks, one review by partner; conventional commits; task issue linked to each PR; persistent member-1/member-2 branches target dev; deliberate harmless merge conflict resolved through a dev PR; final dev-to-main release PR only after acceptance. No fake authors or fake approvals. Minimal seed commit and first dev creation are documented bootstrap exceptions.
- Every PR: lint, types, verdict/backend tests, UI component tests, retrieval baseline gate, builds and scans for **all** module/job images, Kubernetes manifest validation. Validate placeholders/rendered overlays as appropriate; do not hide skipped jobs behind a green aggregate check.
- Jenkins: after dev merges build/tag SHA/push all images to free registry (e.g. GHCR), prepare test namespace, deployment, rollout wait and smoke checks. Nightly evaluation checks dev against a stored baseline. A separate final main release build verifies/deploys the exact main SHA after the final release PR. Fail before deployment if predeployment checks fail; a failure after deployment requires rollback/no promotion. Do not claim “nothing deployed” after a smoke failure. Run a real Jenkins instance; Jenkinsfile text alone is not evidence. SCM polling works without an incoming public webhook.
- Kubernetes: namespace `idea-validator`; Deployments/Services for modules; PVC-backed Postgres/pgvector, Redis persistence if chosen, trace/model storage; ConfigMaps and Secrets; scouts/ingestion CronJobs; evaluation Job and model import; liveness/readiness, requests/limits, API HPA (CPU requests + metrics-server), ingress/single entry, rolling update with maxUnavailable=0 and demonstrated rollback. Use Calico or another policy-enforcing CNI. Verify both blocked and permitted egress rather than only listing policies.
- Report PDF <=10 pages excluding screenshots: summary/deviations; modules/architecture; verdict design/rubrics/tuning matrices/worked example; KB sources/counts/retrieval; tuning settings/comparison/negative example; AgenticOps results; platform/pipelines/Kubernetes/resource measurement; known limits and next steps. Split sections by ownership and integrate once; do not submit invented numbers.
- Repository submission includes all code, Dockerfiles, Actions, Jenkinsfile, k8s, fine-tuning data/scripts, rubrics/evaluation sets and a reproducible README; model/data artifact manifests and download/import instructions; access for graders. Also AI-use log, >=3 short ADRs, and a contribution table **signed by both humans** that matches PRs/git history.

## 8. Parallel calendar and integration handoffs

This is a tight target, not a guarantee that quota/GPU/setup will cooperate. Start real data and GPU smoke checks early. Do not reduce required scope silently to meet Saturday.

| Day (Pakistan time) | Joint milestone | Main dependency |
|---|---|---|
| Wed 2 Dec evening | Phase 0 contracts/ownership; Phase 1 scaffolds, initial PR checks, thin Compose/Kubernetes path; hosted/GPU access probes | Both freeze schemas and source/model plan before diverging |
| Thu 3 Dec | A Phase 2 accounts/UI and Phase 3 verdict; B Phase 2 ingestion/RAG and Phase 3 trends/critic; start dataset drafts and human reviews | Real evidence contract/snapshot + pure verdict engine available early |
| Fri 4 Dec | A Phase 4 workflows and Phase 5 platform; B Phase 4 model training and Phase 5 validators/AgenticOps | Actual fine-tuned artifact and integrated end-to-end flows |
| Sat 5 Dec morning–afternoon | Both Phase 6 integrated evaluations, pipelines, rollout/policy evidence, fix genuine failures | No fixture-only substitution for live demo evidence |
| Sat 5 Dec evening | Both Phase 7 report/evidence audit and rehearsal | Both approve final completeness; preserve Sunday for submission |

Phases must still be approved separately even if multiple occur on the same day. While waiting on the partner, finish independent tests, contracts, fixture-based implementation and demo notes within your current phase. Integration checks remain pending. Communicate handoffs through small member-branch PRs merged into dev and `docs/handoffs/` (contract version, commit SHA, endpoints, examples, images, commands, expected results, unresolved issues). Integrate into dev throughout the project; merge dev into main only in the final release stage.

## 9. Screenshot and provenance rules

Create `docs/evidence/manifest.md` with ID, requirement, filename, owner, timestamp, commit/run ID and one-line caption. Store readable images in `docs/evidence/`; keep raw result JSON/logs next to their related evaluation assets. Take screenshots **when the relevant check runs**, before closing terminals. Do not expose tokens/passwords/kubeconfig or edit results. Capture failures honestly in a member-branch PR or an isolated test job/namespace; failing changes must be fixed before merging into dev and must never reach main. A real failed gate followed by a fix is preferable to an artificial runtime outage.

| IDs | Capture now when this happens | Lead |
|---|---|---|
| E01–E02 | Protected main and dev settings; member-to-dev PR showing required checks/partner approval; final dev-to-main release PR | Both |
| E03 | Intentional harmless merge-conflict PR, resolution diff and successful merge/checks | Both |
| E04–E05 | Real green and real failing GitHub Actions runs (with cause) | Member 2 |
| E06–E07 | Real green and failing Jenkins builds; stopped stage/rollback behavior | Member 1 |
| E08 | All application pods Ready, jobs/CronJobs shown separately | Member 1 |
| E09–E10 | Rollout to identifiable new SHA and rollback restoring prior revision | Member 1 |
| E11 | Same external destination: blocked from non-M5, allowed from M5; DNS/internal checks | Both |
| E12–E17 | UI: saved profile, Discover ranked results, complete verdict card, Challenge result, what-if version 2/history, INSUFFICIENT_EVIDENCE explanation | Member 1 |
| E18–E20 | Correlated trace, metrics/dashboard, post-ingestion drift report | Member 2 |
| E21–E22 | Measured retrieval results; real base/fine-tuned/hosted comparison | Member 2 |
| E23–E25 (helpful extra) | Colab training/settings/loss, Kubernetes resource measurements/HPA, before/after confusion matrices | Both |

## 10. Reference links and freshness

Teacher PDFs define requirements. Official links below support implementation choices; recheck provider/tool details during Phase 0 because free tiers and versions can change. Access was checked while preparing this plan on 2 Dec 2026; access to the user's repository itself could not be verified through web lookup, so “empty” is the user's stated starting point.

- HN official API: https://github.com/HackerNews/API
- GitHub REST limits: https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- Stack Exchange API: https://api.stackexchange.com/docs and https://api.stackexchange.com/docs/throttle
- Free-tier model pricing/access: https://ai.google.dev/gemini-api/docs/pricing and https://ai.google.dev/gemini-api/docs/rate-limits
- Candidate model/license: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct
- Minikube NetworkPolicy/Calico: https://minikube.sigs.k8s.io/docs/handbook/network_policy/
- Minikube Docker/Windows access: https://minikube.sigs.k8s.io/docs/drivers/docker/
- Minikube flags: https://minikube.sigs.k8s.io/docs/commands/start/
- Kubernetes concepts/commands: https://kubernetes.io/docs/ ; Docker Desktop Windows: https://docs.docker.com/desktop/setup/install/windows-install/
- PEFT/TRL: https://huggingface.co/docs/peft/ and https://huggingface.co/docs/trl/

---

# MEMBER 1 — ROLE-SPECIFIC PHASE PLAN

## Your responsibility in one sentence

Build the usable application, coordinate its agents, make the deterministic decision engine correct, and make the whole team's system deploy reliably. You own M1, M2, M3, M8, M11 and the central Compose/Kubernetes/Jenkins integration of M14. You do not own the partner's model training or RAG internals, but you must understand and integrate them.

**Start-up instruction to your coding LLM:** “I am Member 1. Read this entire file, including shared context and command appendix. Inspect my repository, state what already exists, and begin Phase 0 only. You may run bounded offline local checks. Give me all Git/GitHub, installation, Docker, Kubernetes, data-download and training commands to run myself. Do not progress to Phase 1 until I explicitly approve Phase 0. Create simple demo notes during every phase, not just at the end.”

Copy this complete file into your coding workspace as context, or attach it in full. Ask the assistant to maintain `docs/progress/member-1.md`. A short chat summary is not a replacement for reading the contracts.

## Phase 0 — Agree on the build, environment and boundaries

**Build/prepare:** Explain the two user journeys in plain English before coding. Inspect the real repo and source PDFs. Create `docs/architecture.md`, `docs/ownership.md`, `docs/environment.md`, `docs/requirements-matrix.md`, `docs/handoffs/member-1-contracts.md`, and the shared schema skeleton. Inventory every module/image/job, public/internal endpoint and data owner. Draft ADRs for deterministic verdict rules/ambiguities, contract ownership and free data/model choice; merge partner improvements through review.

Freeze profile hours semantics, six-score/four-agent mapping, error/abstention payload, SSE event schema, budget reservation protocol, source independence identity, evidence IDs, prompt/config versions and handoff paths. Agree module service names/ports, image build contexts, deployment specifications, report sections and screenshot ownership. Member 2 must acknowledge these before either changes integration interfaces.

**Human commands/checks:** Use appendix A/B to verify Windows tools, bootstrap the actually empty repository only if needed, invite partner, create dev plus the persistent member-1/member-2 branches, and protect both dev and main. All phase PRs target dev; main receives the final release only. Member 2 checks free hosted inference/GPU access; track their sanitized results here. Both write their first 10 retrieval queries after inspecting real sample cards, and decide how to label tuning cases. Set up issue/PR templates, AI-use log and contribution skeleton without signing for anyone.

**Exit evidence:** Both environments known; repo accessible; bootstrap and protection documented; complete requirements/owner matrix; reviewed contracts; free-tier/GPU preflight result or explicit blocker. Do not call this verified if the partner has not agreed or essential access is untested. Show one planned request end to end and explain each module it touches.

**Screenshot now:** E01 main and dev protection once enforceable; capture provisional settings only as setup evidence, and final required-check settings after workflow job names exist. No final E01 claim before actual requirements are selected. Record member-branch and dev-to-main release flow in the Git ADR and demo notes.

**Teaching output:** `docs/demo/member-1/phase-00.md`: explain Discover vs Validate, evidence vs model opinion, the division of responsibilities, why PRs and separate containers are required, and how the team will avoid conflicting edits. Gate and stop.

## Phase 1 — Scaffold services and prove a thin deployable path early

**Implement:** Bootstrapped Python shared contracts/package and TypeScript UI, six owned service directories with independent Dockerfiles/tests, `/health` and meaningful `/ready`, structured logging/error middleware, initial root dependency locks and `.env.example`. Scaffold all Compose entries using partner-agreed Dockerfiles; do not claim nonexisting partner services are implemented. For the thin path only, start real Postgres/Redis, gateway, profile and a minimal pure verdict endpoint; UI can show clearly labelled fixture results.

Create initial namespace, pgvector Postgres PVC, basic service workloads/probes, UI→gateway routing, ConfigMap, default network model and a minimal Minikube overlay. Kubernetes deployment begins here; it is not postponed to Phase 5. Create image inventory and initial Jenkins setup path/readiness checklist. Member 2 supplies Actions workflow early; review its member-to-dev PR and configure both dev and main protection with the actual checks. A green thin scaffold is not final system acceptance.

**Test:** Offline contract validation (including invalid enums/ranges), health versus readiness behavior, UI component smoke, import/layout and package builds. Human runs dependency installs, Compose config/build/thin up, DB migrations and a small Minikube deployment. Check non-root images, mounted data persistence and service DNS. Missing partner images are a tracked integration dependency, not a passing full build.

**Commands:** Appendix D/E/G scoped to services that exist. Provide exact rendered local-image tags and wait commands. Capture initial build/deploy outputs and failures. Do not mark local runtime checks passed just because YAML parses.

**Exit evidence:** Real UI→gateway→owned-service round trip in Compose and thin Kubernetes path, validated shared payloads, initial CI PR reviewed by partner, repeatable start instructions. Publish the schema/examples and current image/port inventory in a merged contract PR.

**Teaching output:** `phase-01.md` explains HTTP request, service/container/image distinctions, readiness versus liveness, configuration, why Compose is not final deployment, and the route of one browser request. Include startup failures and how they were diagnosed. Gate and stop.

## Phase 2 — Accounts, persistence and the complete UI skeleton

**Implement M2:** Routes→services→repositories layering; separate migration history for users/profiles/ideas/versions/runs/approvals/conversations/verdict references. Secure password hashing, login/session expiry, ownership checks and validation. Avoid plaintext passwords and exposing database access through the browser. Use a tested session or token approach with safe browser storage/cookie settings documented for local HTTP versus deployment. Do not invent an enterprise auth requirement; keep the course project coherent.

Cache retrieval/verdicts with user/profile/idea, rubric/config/model and evidence snapshot versions, TTL and hit observability. Profile edits bump a version and invalidate dependent results. M3's pending work must be persisted so a restart cannot lose approval/clarification state. Freeze ownership of run tables versus AgenticOps traces index with Member 2.

**Implement M1:** Register/login, editable profile, Discover/Validate forms, running-agent/event panel, approval dialog with estimated cost/quota, full verdict card, source links, challenges, what-if controls, version/history and six-dimension comparison views. Build components against contract fixtures while clearly labeling development data. Handle loading, malformed input, unavailable dependencies, no results and INSUFFICIENT_EVIDENCE; keep text understandable. Runtime API configuration/reverse proxy must work from a built image.

**Tests:** Profile survives restart; unauthenticated requests denied; user B cannot read/modify/approve user A's data; version increments; cache keys change with profile/rubric/snapshot; UI renders all four verdict states, both stability labels, evidence links and error/approval flows. Use component tests meaningfully, not snapshots only. Human executes DB/Compose integration checks and records real responses.

**Handoff:** Public API examples, auth requirements, M2 read/write interface and version rules. Keep member-owned table migrations separate from partner knowledge migrations. Review real evidence fields with Member 2 so quotations/URLs appear correctly.

**Screenshot now:** E12 persisted profile after refresh/re-login. Other screens using fixtures are development notes, not final E13–E17 submission evidence.

**Teaching output:** `phase-02.md` follows one profile save from form→gateway→profile service→repository→Postgres, shows why cache versioning matters and explains route/service/repository responsibilities. Add five security/cache questions and answers. Gate and stop.

## Phase 3 — Pure verdict engine and calibration tools

**Implement M11 first as pure functions**, then wrap with HTTP. Use the shared rules verbatim: ordered gates, weighted scores, confidence, first-five floor, exact threshold boundaries, challenge adjustments and duplicate exception. Use Decimal or a documented numeric tolerance, deterministic dimension ordering/tie-breakers and no hidden rounding before decisions. Return reasons and all configuration versions.

Implement 14 sensitivity scenarios with proportional redistribution and least-confident-score perturbation; test whether altered differentiation changes the duplicate gate. Separate baseline verdict from BORDERLINE status. Define a finite what-if search with measurable cost and tie-breaking; flag suggestions that require additional evidence. No LLM can override the result through an arbitrary verdict field. Missing/invalid evidence or dimensions cause validation/abstention, not default success.

**Required tests:** Every gate individually and in combined-failure precedence; 2 versus 3 sources, 1 versus 2 platforms, correlated copies; effort below/equal/above capacity; named risk; duplicate differentiation 2.99/3.0; scores 49.99/50/69.99/70; first-five floor 1.49/1.5 and learning-floor exclusion; confidence just below/equal0.5; invalid weights/ranges/missing values; repeat determinism; objections unsupported/accepted/capped/idempotent; least-confidence tie; weight sums/zero-edge handling; sensitivity flips and no flips; what-if minimum under search contract and impossible blocker cases. Reproduce 70.5, 69.87 and 73.5 example values without hardcoding its full-stability claim.

Build `eval/verdict` baseline/calibration CLI with human-label provenance, confusion matrix and harmful false-GO count. Prepare proposed grids for thresholds/weights/floor, but tune only on the labelled tuning split and retain untouched holdout. Actual full-system calibration may finish in Phase 6; label any local score-fixture results as engine unit tests, not measured end-to-end accuracy.

**Handoff:** Stable `/verdict` and `/whatif` requests/responses with examples, tests and config format; partner's evaluation harness can call the pure package or service. At least one ADR explains precedence and sensitivity ambiguity.

**Screenshot now:** Actual unit-test/worked-example outputs (optional extra); final before/after matrices wait for real labelled/evidence-backed evaluation.

**Teaching output:** `phase-03.md` calculates the worked example step by step in simple English; explains confidence versus score, hard gate versus weighted score, borderline versus PIVOT, and why the LLM does not choose GO. Include function walkthroughs for aggregation, sensitivity and what-if. Gate and stop.

## Phase 4 — Real Discover/Validate state machines and interaction

**Implement M3:** Persisted, testable states such as CREATED→CLARIFYING→RETRIEVING→SCORING→CRITIQUING→DECIDING→COMPLETED, with WAITING_APPROVAL, FAILED and CANCELLED transitions. Resume deterministically after valid answers/approval; reject duplicate/stale approvals and cross-user requests. Approval must happen before exceeding token/page/step/dollar/quota caps. Concurrent calls reserve budget atomically so four agents cannot each overspend the same remaining allowance. Enforce caps both in orchestrator and M5, reconciling reserved/actual usage.

Timeout/retry rules are bounded and traced. Parallel M9 agents produce all six dimensions. Clarify only missing facts that affect retrieval/effort/verdict, not repetitive conversational filler. Cache keyed dependencies; re-run only affected components when profile/idea/evidence changes. Guard against stale results overwriting newer versions. SSE emits step/tool/token/spend events and reconnects without confusing runs; stream operational summaries without leaking model secrets or private prompts.

**Implement M8:** Bounded Ideator/Gap Analyst/Skeptic rounds using partner M7 gaps/M6 evidence; preserve citations; reject ideas defeated by supported objections; fit user skills/hours/compute. Generated ideas are persisted, validated through M9/M11 and ranked. For Challenge, call M12, apply only supported objections and recompute engine; keep audit/version history. What-if creates a real new version after rescoring, preserving the old one.

**Integrate:** Member 2 provides real search/scorer/critic/trace endpoints plus artifacts. Fixture replay tests remain offline; human runs the real integration. Detect the trained scorer's model ID in traces; do not close this phase with base-model or mock scoring if live integration is required. If a partner artifact is pending, finish local work and remain awaiting integration verification.

**Acceptance journeys:** All U1–U10 with real records; two profiles giving a meaningful difference; Discover output includes verdicts; thin evidence abstains; approval decline performs no expensive call; approval resume executes once; challenge supported versus unsupported; what-if version2 and comparison; cache invalidation; timeout and partial-failure UI. Correlate every displayed event with run traces.

**Screenshot now:** E13–E17 real Discover/card/challenge/version2/INSUFFICIENT_EVIDENCE; approval/live panel also useful. Capture evidence links and version IDs visibly.

**Teaching output:** `phase-04.md` follows one Discover and one Validate request, state by state; explains parallelism/queuing, retry versus replay, how approval truly pauses work and why a proposed what-if can change after real rescoring. Gate and stop.

## Phase 5 — Full Kubernetes, Jenkins and resource proof

**Integrate M14:** Every module/job image from the partner's handoff inventory, all service URLs, namespace/secrets/configs, stateful storage, traces/model PVCs, migrations/import, CronJobs and evaluation Jobs. Prevent startup migrations racing between replicas. Explicit liveness/readiness and resources for every service; do not give the scorer a probe timeout shorter than its measured startup. HPA targets gateway CPU and works with installed metrics. UI reaches gateway only; application services have least-needed internal connectivity and only M5 external egress. Default deny must not disable DNS or accidentally open all egress.

Create useful scripts named in the shared appendix for image inventory/build/load, render/apply wait, secret prompts, authenticated smoke and resource sampling. Gather a modest representative workload and actual CPU/RAM/latency observations; justify requests/limits rather than copying sample numbers. Support a single-machine demonstration with measured settings and document any second-laptop Jenkins arrangement actually used.

**Jenkins:** Implement/pin the full setup, Linux build tooling, Docker builder access, registry auth, cluster identity/RBAC, dev polling/nightly timer and artifact retention. Build/tag SHA/push every image after dev merges; predeploy gates, rollout waits, smoke and rollback/no-promotion semantics; nightly dev evaluation/baseline comparison. Prepare the separate final main release build and its branch guard. Human runs setup and actual builds. Avoid a text-only Jenkinsfile with no verified instance. Align build context with shared contracts; provide fresh-clone instructions.

**Checks:** All deployments Ready; persistent data/model available after pod replacement; all external non-M5 attempts blocked while M5 works; real ingress and Windows port-forward tested; HPA metrics; measured resources; CronJob schedules and manual Job run; green/failing Jenkins paths. Member 2 reviews policies with M5/AgenticOps integration requirements.

**Screenshot now:** E06–E11 and E24 as the corresponding actions happen, using appendix G–I. Retain event/log output showing actual image revisions and failure cause. Final pipeline must return to green. Keep a working release for demo.

**Teaching output:** `phase-05.md` explains Deployment/Service/Ingress/PVC/ConfigMap/Secret/Job/CronJob/HPA/NetworkPolicy in the context of this app; trace one commit through Actions→review→Jenkins→registry→cluster; explain why rollback differs from deleting pods. Gate and stop.

## Phase 6 — Joint quality, tuning and complete acceptance

Work with Member 2 to run retrieval and model evaluations, record all human-check signatures, calibrate verdict parameters on tuning cases and report untouched holdout results. No training data leaks from tuning/test ideas. Commit final rule versions and apply the ConfigMap; new verdicts show them. Maintain raw outputs and counts behind each table.

Replay the four required behavior failures and integrated budget/cache/security tests. Exercise full U1–U10 on the dev-deployed system, inspect traces/spend/model revision, and verify workflows rather than only endpoint return codes. Take the intentional conflict through the two member-to-dev PRs (appendix C). Verify deliberately failing Actions/Jenkins checks cannot promote broken work into dev or main; obtain partner review on the fixes.

**Exit checklist:** Every required row in `docs/requirements-matrix.md` has actual passing evidence or a clearly unresolved blocker. Development evidence E01–E22 collected (final release PR evidence follows in Phase 7); dev checks/Jenkins build green; rollout/rollback restored; cached and fresh runs identified; ConfigMap matches report; real fine-tuned model serving; 1,500+ cards; no fabricated metrics. Main remains at its seed until the final release. Do not declare “submission-ready” with a known mandatory item missing.

**Teaching output:** `phase-06.md` explains what failed initially and what changed, both confusion matrices and harmful errors, measured resource tradeoffs, why test leakage matters, and how the evidence proves the app's claims. Gate and stop.

## Phase 7 — Submission and shared demo preparation

Author application/workflow/verdict/platform sections of the report. Integrate partner KB/model/AgenticOps sections into <=10 PDF pages excluding screenshots. Include the required architecture figure, all design choices, matrices, example and limitations. Use a separate captioned evidence appendix. Ensure accessible repository and external model/snapshot artifacts, reproducible README, dependency pins, commands and final SHA. Audit every diagram against actual deployments.

Finalize >=3 ADRs and the AI-use log with specific asks, changes and reasons. Build contribution table from actual issues/commits/PR reviews; both humans enter their hours and signatures themselves. Do not generate fake equal hours/commits or sign for the partner. Run the final audit and fresh-start/smoke sequence without deleting the existing working demo data.

Create `docs/demo/whole-system.md` (with partner review), `docs/demo/member-1/demo-cheatsheet.md`, a 5–8 minute demonstration script, troubleshooting notes and at least 15 likely viva questions. Both rehearse explaining the other role's RAG/training/critic/AgenticOps components. Pin a tested demo profile/idea with real evidence; keep a snapshot/replay fallback explicitly labelled replay in case an external free service is unavailable. Final live acceptance still requires the real work to have been completed and evidenced.

**Final release:** Finish/merge all remaining member-to-dev documentation PRs, audit dev, get both humans' release-readiness approval and freeze dev during review. Use appendix B to open the single final dev-to-main release PR with required checks and partner review; merge with a merge commit and keep all persistent branches. Then verify Jenkins releases the exact new main SHA, run final smoke/U1–U10 checks and capture E02 release-PR evidence. Any necessary release fix follows member→dev→main again within this final stage; no direct main edits. Record both accepted dev SHA and released main SHA without rewriting historical training/evaluation run IDs.

**Final deliverables/checks:** Verified repository main release SHA; report PDF with actual page-count validation; evidence index and real screenshots; AI log/ADRs; signed contributions; real model/data manifests; successful final main release/start and U1–U10 demonstration. Never say that this guide by itself is a completed assignment.

**Teaching output:** `phase-07.md` describes exactly what to submit, where each item is, what was verified, and known limitations. Summarize your role in chat and wait for final human review; do not submit to GCR automatically.


---

## Shared command playbook — humans run these commands

These are planned command contracts, not files already implemented by this guide. The coding assistant must create and test the named scripts/manifests **before presenting them as runnable**. Adapt only through a documented contract change agreed by both members. At each phase, show only that phase's commands, expected output and screenshot timing. Do not ask a beginner to execute this entire appendix at once. Commands here are not executed by reading this document.

### A. Windows tools and first checks (Phase 0)

Install through official installers or these human-run winget commands after checking the package IDs with `winget search`. Docker Desktop requires virtualization/WSL2 and may need a restart; start it in **Linux containers** mode. Install Python 3.12, current supported Node LTS, Git, GitHub CLI, Docker Desktop, kubectl and Minikube. Use matching versions of Python/Node in CI. Keep the tested versions in `docs/environment.md`.

```powershell
winget search --id Git.Git --exact
winget install --id Git.Git --exact
winget install --id GitHub.cli --exact
winget install --id Python.Python.3.12 --exact
winget install --id OpenJS.NodeJS.LTS --exact
winget install --id Docker.DockerDesktop --exact
winget install --id Kubernetes.kubectl --exact
winget install --id Kubernetes.minikube --exact
```

Open a new PowerShell after installations. Run each check; if any executable is missing, fix PATH/restart before continuing.

```powershell
git --version
gh --version
py -3.12 --version
node --version
npm --version
docker version
docker compose version
kubectl version --client
minikube version
```

Expected: client/server Docker versions (not just a CLI without daemon), Compose v2 and working clients. Do not turn on Docker Desktop's separate Kubernetes cluster when using Minikube. Check free disk space; images, model cache and snapshots require several GB. Do not write a fixed “passed” result until these outputs exist.

### B. Empty repository bootstrap and member branches → dev → main

Member 1 performs the one-time bootstrap; Member 2 waits for main and dev to exist. Set each member's real GitHub-associated name/email; do not use the other member's identity. `gh auth login` is interactive and human-run. Public repository access helps free Actions/GHCR/branch protection; inspect current visibility and GitHub-plan capabilities before changing settings. Do not make a private repo public automatically. The four persistent branches are `main`, `dev`, `member-1`, `member-2`.

```powershell
gh auth login
git clone https://github.com/Shayan-Tariq185/SCD-Project.git
Set-Location SCD-Project
git status
git remote -v
git config user.name "YOUR_REAL_NAME"
git config user.email "YOUR_GITHUB_ASSOCIATED_EMAIL"
```

For a **verified completely empty remote**, the assistant first writes only bootstrap README/ignore files. Then the human runs:

```powershell
git switch --orphan main
git add -- README.md .gitignore
git diff --cached
git commit -m "chore(repo): bootstrap project"
git push -u origin main
```

If clone already has a main branch or any remote commit, skip the orphan command and inspect it; never overwrite existing work. Protect main as soon as it exists. The seed commit contains no project implementation. Member 1 invites the partner in GitHub Settings → Collaborators; both humans accept/verify access. Create dev once from the seeded main (skip creation if origin/dev already exists):

```powershell
git switch main
git pull --ff-only origin main
git switch -c dev
git push -u origin dev
```

Protect dev too: PRs only, required checks, one partner review, no force pushes/deletion. Initial dev creation is a one-time branch bootstrap, not permission for direct implementation pushes. Disable automatic deletion of merged branches. Keep merge commits enabled; use them for repeat member PRs and the final release (avoid squash/rebase merges in this workflow). If project work already exists, preserve it, choose the current agreed dev base and do not reset/recreate branches blindly.

**One-time setup on Member 1's laptop:**

```powershell
git fetch origin
git switch -c member-1 origin/dev
git push -u origin member-1
```

**One-time setup on Member 2's laptop:** after cloning and entering the repo:

```powershell
git fetch origin
git switch -c member-2 origin/dev
git push -u origin member-2
```

If your branch already exists remotely, use `git switch --track origin/member-1` or `origin/member-2` instead of recreating it; if it exists locally, just switch to it. Inspect before choosing the command.

**Before each next phase/task:** verify your worktree is clean and your previous PR was merged; fetch, update your own remote tracking branch with `--ff-only`, merge `origin/dev`, resolve any conflict and run relevant tests, then push your branch. Never replace the branch with dev, rebase or force-push. Member 1 example:

```powershell
git switch member-1
git status --short
git fetch origin
git pull --ff-only origin member-1
git merge origin/dev
git push origin member-1
gh issue create --title "M1: implement profile flow" --body "Scope, acceptance checks and owner documented in the phase guide."
```

Member 2 uses the same sequence with `member-2` and their own issue. Stop for dirty files, merge conflicts or any failed command; the assistant explains a safe resolution. Only push after unresolved conflicts are fixed and checks pass. Keep one active PR per member branch because additional commits update the same open PR; finish that PR before the next task/phase.

The assistant writes code and shows targeted staging paths after reviewing `git status`. Avoid blindly staging `.env`, weights or screenshots containing secrets. Commit on your own member branch, then open a PR into **dev**:

```powershell
git status --short
git diff --check
git add -- services/profile services/gateway services/ui docs/demo/member-1 docs/progress/member-1.md
git diff --cached --stat
git diff --cached
git commit -m "feat(profile): persist editable student profile"
git push origin member-1
gh pr create --base dev --head member-1 --title "feat(profile): persist editable student profile" --body-file docs/prs/m1-profile.md
gh pr checks 123 --watch
```

`docs/prs/m1-profile.md` must exist, contain the exact scope, actual validation and `Closes #REAL_ISSUE`. Replace 123 with the real **PR** number; issue and PR numbers may differ. Member 2 substitutes `--head member-2` and their own title/body file, always keeping `--base dev`. A pending partner review means not merged. The partner inspects the PR and runs relevant checks without overwriting their own uncommitted work, then:

```powershell
gh pr diff 123
gh pr review 123 --approve --body "Reviewed the implementation and the recorded validation."
```

Only use that review text when true. Then an authorized human merges through the protected dev PR, **keeping the member branch**:

```powershell
gh pr merge 123 --merge
git switch member-1
git fetch origin
git merge origin/dev
git push origin member-1
```

Member 2 substitutes their own branch. If dev advanced while your PR was open and GitHub requires it up to date, merge `origin/dev` into your member branch, resolve/test/push and obtain any renewed review before merging. Do not delete member branches or dev. Never use `--admin` to bypass checks. Capture E01/E02 at protection and PR review/merge time. Configure required checks on **both dev and main** after the reviewed initial workflow exists and its exact job names are known. GitHub Actions must trigger for PRs to either branch; check dev integration pushes too if configured. Keep both protected and track any bootstrap check-name setup explicitly.

**Final release only (Phase 7):** Both members approve integrated dev readiness after all phases, measurements, report, screenshots and required checks are ready. Merge all pending member-to-dev PRs first. Freeze dev while the release PR is reviewed. There must be no implementation PR from a member branch straight to main.

```powershell
git fetch origin
gh pr create --base main --head dev --title "release: complete SCD project" --body-file docs/prs/final-release.md
gh pr checks 456 --watch
```

The assistant prepares `docs/prs/final-release.md` on the member branch and gets it into dev before opening the release PR. Replace 456 with its real PR number. Include verified dev SHA, acceptance/evidence links and unresolved issues (none mandatory for a completion claim). The other human reviews with `gh pr review 456 --approve` only after actual review. Merge only when all required checks and both release-readiness approvals exist:

```powershell
gh pr merge 456 --merge
git fetch origin
git rev-parse origin/main
```

Keep dev after release; do not use automatic branch deletion. The merge creates a new main SHA; Jenkins must verify/build/release that SHA and run the final smoke check. Record the tested dev SHA plus final main SHA. If a release defect is found, fix it on the owning member branch, PR into dev, then make a reviewed dev-to-main release-fix PR; never commit a quick fix directly to main. Such fixes belong only to the final release stage. The assistant still only shows these commands; the humans execute them.

### C. Controlled merge-conflict exercise (both, Phase 6)

Use only `docs/conflict-demo.md`. First merge a small baseline file containing one line `Demo owner: baseline` into dev. Both members synchronize their existing `member-1` / `member-2` branches with **the same baseline dev SHA**, with no other pending changes/PRs. Then both change that same line to different text, commit and open their respective member-to-dev PRs **before either PR merges**. Merge PR A. PR B should now conflict. Capture the conflict banner before resolving. Do not use extra feature branches, create a conflict in working code or delete real changes to manufacture evidence.

On the author of PR B's checkout:

```powershell
git status
git fetch origin
git merge origin/dev
```

Expected at this step: conflict in the demonstration file. Stop, inspect markers, and intentionally retain both contributions in a clear resolution such as `Demo owners: Member 1 and Member 2`. Then:

```powershell
git add -- docs/conflict-demo.md
git diff --cached
git commit -m "docs(collaboration): resolve intentional merge conflict"
git push
```

Partner reviews the resolution, checks pass and PR B merges into dev. Both members synchronize their persistent branches from dev afterward. Capture E03 with both member-to-dev PR links, resolution and real commit SHA. Main is untouched during this exercise. A screenshot of unrelated “conflict” text is not evidence.

### D. Python/UI setup and offline checks (Phase 1 onward)

The assistant supplies pinned compatible `requirements-dev.txt`, root `pyproject.toml`, UI package/lockfile and package import layout. Use `.venv\Scripts\python.exe` directly; no global execution-policy change is necessary.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
npm ci --prefix services/ui
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m mypy services contracts
.\.venv\Scripts\python.exe -m pytest tests/unit tests/contracts -q
npm --prefix services/ui run test -- --run
npm --prefix services/ui run build
```

Installation is human-run. Once installed, the assistant can run the bounded offline checks automatically. Generate meaningful tests using fixtures, not tests that merely repeat implementation. Integration tests requiring databases/containers remain human-run. On each native command, inspect exit status before taking the next step.

### E. Compose development (Phases 1–4)

The assistant creates Compose service names matching `ui`, `gateway`, `profile`, `orchestrator`, `scouts`, `tools`, `kb`, `analyst`, `ideation`, `validators`, `scorer`, `verdict`, `critic`, `agentops`, `postgres`, `redis`, and one-off jobs `migrate-app`, `migrate-kb`, `ingest`, `evaluate`. Profiles keep optional jobs from starting as daemons. App services use readiness/dependency retries. Initial smoke may use explicitly labelled fixtures, but final acceptance requires real indexed data and fine-tuned weights.

```powershell
Copy-Item .env.example .env
```

Do this only if `.env` does not already exist. Fill local values privately. Never overwrite an existing `.env` or commit it. Review rendered configuration locally without sharing secrets.

```powershell
docker compose config --quiet
docker compose build
docker compose up -d postgres redis
docker compose run --rm migrate-app
docker compose run --rm migrate-kb
docker compose up -d
docker compose ps
docker compose logs --tail 80 gateway orchestrator scorer
```

Assistant must ensure one-off job profiles/`depends_on` work in the actual file. Human-run ingestion and evaluation after the relevant phase implements those entrypoints:

```powershell
docker compose run --rm ingest --target 1500 --sources hackernews github stackexchange
docker compose run --rm evaluate --suite retrieval
docker compose run --rm evaluate --suite behavior
docker compose run --rm evaluate --suite verdict
```

Each job writes machine-readable results to a mounted, documented output directory. Repeating ingestion must update freshness/deduplicate, not double counts. A card-count audit includes usable text, provenance, source distribution and distinct IDs. If flags differ, update this runbook before asking the human to execute it. The assistant must provide a real authenticated smoke script and user journey instructions; do not display fictitious results. Stop Compose before full Kubernetes measurements:

```powershell
docker compose stop
```

`docker compose down` removes containers/networks but normally preserves named volumes; never add `-v` without explaining data deletion and receiving explicit authorization. Do not run both full stacks together on 16 GB.

### F. Free hosted inference and GPU training (start checks Phase 0; actual training Phase 4)

Human creates a free Google AI Studio key, confirms selected API model has a free tier and usable quota, and stores it privately in `.env` or Kubernetes Secret. Before services exist, provide a separate minimal human-run host/API preflight as provisioning only. Once M5 is available, provide `scripts/check-hosted.ps1` that calls the configured model **through M5**, prints only model/status/token counts, and never echoes credentials. Then the human runs it. The assistant may inspect sanitized output. If the free quota is too small, spread requests across the remaining days, shrink prompt/context/batch overhead, and cache completed drafts. Never create accounts/keys to evade limits.

Member 2 produces `jobs/finetune/train_colab.ipynb` with separate cells for environment, data validation, smoke training, full training, merge, export and comparison; saved results are downloaded, not left only in an expiring runtime. Human opens Colab, chooses a free GPU runtime and runs cells manually. Notebook installs are not authorized for the assistant to execute remotely.

Example **Linux/Colab cells**, after the named code/data exist and pinned package file has been checked:

```bash
!git clone https://github.com/Shayan-Tariq185/SCD-Project.git
%cd /content/SCD-Project
!git checkout APPROVED_TRAINING_COMMIT_SHA
!pip install -r jobs/finetune/requirements-colab.txt
!python -m jobs.finetune.validate_data --manifest data/finetune/manifest.json
!python -m jobs.finetune.train --config jobs/finetune/configs/qlora.yaml --smoke
```

After checking GPU type, real training loss, saved checkpoint and split counts, human separately runs:

```bash
!python -m jobs.finetune.train --config jobs/finetune/configs/qlora.yaml
!python -m jobs.finetune.merge --config jobs/finetune/configs/qlora.yaml
!python -m jobs.finetune.export --config jobs/finetune/configs/qlora.yaml
```

These are required CLI contracts for the implementation. The export wrapper pins llama.cpp conversion/quantization tools or records another tested CPU export route. Do not expect nonexistent built-in `export` commands from a library. Download/checksum merged/quantized weights and logs through the notebook's human steps. Publish to a permitted free artifact host only after checking model license and absence of secrets. Store an `artifacts/model-manifest.json` with base revision, adapter checksum, merged/quantized checksums, download location and real training run ID.

For Windows, create a tested script that imports the approved artifact into local model storage; for Kubernetes use the import Job/PVC described below. A mock scorer may enable development but cannot close training/model acceptance. Capture E22/E23 at comparison/training time.

### G. Minikube with an enforced NetworkPolicy (Phase 1 thin deployment; Phase 5 full deployment)

Use Docker Desktop Linux containers and an available 4-CPU/8-GB allocation as the starting measurement. Do not allocate unavailable CPUs/RAM. Profile name `scd`; namespace `idea-validator`. Windows host, Linux Kubernetes node: do not install Windows Calico node components.

```powershell
minikube start -p scd --driver=docker --cni=calico --cpus=4 --memory=8192
minikube -p scd addons enable metrics-server
minikube -p scd addons enable ingress
kubectl config current-context
kubectl --context scd get nodes
kubectl --context scd get pods -A
```

Expected: scd context, Ready node, healthy Calico pods. Use `--context scd` consistently in all scripts. Stop if commands target a different cluster. A default Minikube cluster without a policy-enforcing CNI is insufficient.

The assistant must create `k8s/namespace.yaml`, versioned Kustomize bases/overlays and a **render script**. `scripts/render-k8s.ps1` validates a clean commit SHA/tag, sets registry/image tags through Kustomize in an isolated generated directory, renders manifests to `artifacts/k8s-rendered.yaml`, and excludes Secret values from git. Never apply manifests containing `REPLACE_ME`/`latest`. Maintain a deployment list for all modules.

Local image path, for early smoke (human-run; after module Dockerfiles exist):

```powershell
$scdTag = git rev-parse --short=12 HEAD
if ($LASTEXITCODE -ne 0) { throw 'Cannot read commit SHA' }
docker build -f services/verdict/Dockerfile -t "scd/verdict:$scdTag" .
if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
minikube -p scd image load "scd/verdict:$scdTag"
if ($LASTEXITCODE -ne 0) { throw 'Image import failed' }
```

The local overlay uses the exact loaded tag and `imagePullPolicy: IfNotPresent` or `Never` as appropriate; registry/Jenkins deployment uses SHA-pinned GHCR images and required registry pull credentials. A manifest expecting a GHCR image cannot find a differently named local `scd/` image. Create `scripts/build-images.ps1` / `scripts/load-images.ps1` that iterate the complete checked image inventory sequentially, stop on failure and never start automatically.

Full apply sequence, after scripts and Secret creation instructions exist:

```powershell
kubectl --context scd apply -f k8s/namespace.yaml
.\scripts\create-local-secrets.ps1 -Context scd -Namespace idea-validator
.\scripts\render-k8s.ps1 -Tag $scdTag -Registry local
kubectl --context scd apply -f artifacts/k8s-rendered.yaml --dry-run=server
kubectl --context scd apply -f artifacts/k8s-rendered.yaml
```

Secret script prompts privately, validates existing secrets and does not overwrite without a clear decision. Separate bootstrap/storage/migration/model-import/workload manifests or stage them so migrations/import complete before application readiness is expected. Create named Jobs and wait for them; use unique names to avoid immutable-Job update failures. Keep the steps manual and print each expected outcome. Model import fetches only approved artifacts via M5 or a documented human/CI artifact-loader job scoped to provisioning, not an unrestricted runtime egress exception for the scorer.

```powershell
kubectl --context scd -n idea-validator get jobs,cronjobs
.\scripts\wait-rollouts.ps1 -Context scd -Namespace idea-validator
kubectl --context scd -n idea-validator get pods
kubectl --context scd -n idea-validator get svc,ingress,hpa,pvc
kubectl --context scd -n idea-validator top pods
```

`wait-rollouts.ps1` must wait on every deployment/StatefulSet, timeout and fail correctly, not just the gateway. E08/E24 **now**. HPA requires metrics-server, gateway CPU requests and observed metrics; `<unknown>` is not successful verification.

For predictable Windows access use a terminal kept open:

```powershell
kubectl --context scd -n idea-validator port-forward svc/ui 8080:80
```

Open `http://localhost:8080`; UI service reverse-proxies `/api` to gateway internally. This port-forward is for host access, while the submitted manifests still include ingress. Test ingress separately using the actual Windows/Docker Minikube access method; a host `minikube ip` route may not work directly. If a tunnel is needed, provide it in a separate terminal and verify it rather than assuming the host can route to the Linux node.

### H. NetworkPolicy, rollout and rollback evidence

Policies select labels that match actual workloads. Default-deny egress, allow DNS (UDP and TCP 53), explicit service-to-service dependencies, and M5 external HTTPS. If ingress is denied, also allow the intended ingress-controller/UI/gateway paths. Internal allow rules must not accidentally allow all destinations through an empty egress rule. Standard NetworkPolicy is IP/port based; **domain restrictions belong in M5**, including redirects and resolved IP checks.

Author a deterministic `python -m src.netcheck` in the shared runtime, included in both tools and orchestrator images. It uses an explicit HTTPS URL, bounded timeout, clear exit code and JSON output, and makes a direct connection solely for this policy test (not normal agent behavior). Use the **same** destination that is reachable and permitted for M5.

```powershell
kubectl --context scd -n idea-validator exec deploy/orchestrator -- python -m src.netcheck --url https://api.github.com --timeout 5
```

Expected: timeout/network denial from non-M5. Capture expected failure and record exit status without treating the whole acceptance suite as unexpectedly broken. Then:

```powershell
kubectl --context scd -n idea-validator exec deploy/tools -- python -m src.netcheck --url https://api.github.com --timeout 5
```

Expected: success from M5; first prove DNS and required internal connectivity work in both pods. If both fail, policy is not demonstrated. E11 **now**. This diagnostic is a human-run requirement test, never a bypass for routine agent calls.

For rollout use two genuinely available SHA images already built/loaded/pushed. Record current image/revision and original replica count; if scaling to two replicas for demonstration, measure headroom first. `RollingUpdate` has maxUnavailable=0 and adequate maxSurge/resources.

```powershell
kubectl --context scd -n idea-validator rollout history deployment/gateway
kubectl --context scd -n idea-validator get deployment gateway -o jsonpath='{.spec.template.spec.containers[0].image}'
```

Set `$scdNewImage` to the actual new gateway image, not a placeholder or nonexistent tag, then:

```powershell
kubectl --context scd -n idea-validator set image deployment/gateway "gateway=$scdNewImage"
kubectl --context scd -n idea-validator rollout status deployment/gateway --timeout=180s
.\scripts\smoke.ps1 -BaseUrl http://localhost:8080
```

Capture E09 with revisions/images; then restore the recorded previous revision (a controlled rollback demonstration need not damage the app):

```powershell
kubectl --context scd -n idea-validator rollout undo deployment/gateway
kubectl --context scd -n idea-validator rollout status deployment/gateway --timeout=180s
.\scripts\smoke.ps1 -BaseUrl http://localhost:8080
kubectl --context scd -n idea-validator rollout history deployment/gateway
```

Capture E10 and verify actual image/result restored. Reconcile rendered manifests/Jenkins desired state afterward, or the next apply may undo the demonstration. Do not delete the working cluster as a “rollback.”

### I. Jenkins delivery, registry and nightly jobs

Member 1 builds a real Jenkins setup under `infra/jenkins/`, pins controller/plugin versions and documents access/initial setup. Recommended single-cluster route: Jenkins controller + a trusted Linux build agent in a separate `cicd` namespace, with a Docker-in-Docker sidecar or another tested Docker-capable agent. The agent must have docker CLI/build daemon, git, kubectl, registry credentials, and scoped cluster credentials. A plain stock Jenkins container lacks these and is not enough. Separate `cicd` build egress from runtime namespace policy; do not grant application pods internet access to make Jenkins work. Measure this extra RAM; run limited build concurrency and avoid peak model evaluation during image builds.

Use an in-cluster service account with bounded deployment RBAC or Jenkins-managed kubeconfig credentials, **never** a host Windows kubeconfig with nonexistent Linux certificate paths. Registry token is a Jenkins credential with necessary GHCR package permissions; default Actions token is not automatically available to Jenkins. Never print passwords or commit credentials. Namespace/Secret/RBAC creation can be a human bootstrap step rather than broad Jenkins administrator rights.

After the assistant has created a complete renderable setup and local-Secret prompt script:

```powershell
kubectl --context scd apply -k infra/jenkins/k8s
kubectl --context scd -n cicd rollout status deployment/jenkins --timeout=240s
kubectl --context scd -n cicd get pods,svc,pvc
kubectl --context scd -n cicd port-forward svc/jenkins 8081:8080
```

Human opens `http://localhost:8081`, completes setup/private credential prompts, and configures the integration Pipeline from SCM for this repository's **dev branch** and `Jenkinsfile`, with **SCM polling** and a nightly timer on dev. Configure a separate main release job (or branch-aware multibranch pipeline) that verifies/builds/releases the final main merge SHA; prevent main's seed/bootstrap from deploying unfinished work. Do not enable duplicate nightly jobs or accidentally deploy member branches. Do not expose a public webhook just to save setup time. If using a different Jenkins deployment, replace these instructions with the actually tested equivalent. A Job existing in GitHub is not a Jenkins run.

Pipeline stages: checkout exact SHA → offline checks/evaluation required before delivery → build all images → scan → tag SHA → push → prepare isolated test release → deploy → wait → authenticated smoke → archive real reports; nightly full evaluation compares the baseline. For failure before deploy, no deploy stage runs; for failure afterward restore previous image set and verify health, retaining logs. Use explicit shell exit handling and Jenkins failure behavior; no `|| true`/catch that turns failures green.

For E07, use an isolated CI-failure test job/parameter, or an explicitly validation-only build of a member branch, that fails a real validation check before deployment. Member-branch builds must not promote/deploy; no extra permanent failure branch is needed. Capture stopped stages and cause. Then fix/re-run and capture E06. Keep dev integration pipelines green and the final main release green. Nightly evaluation of dev is a real Kubernetes Job with unique name, `kubectl wait`, logs/results collection and a meaningful comparison threshold; creating a Job without checking its outcome is not success.

### J. Final audit and demo (Phases 6–7)

The assistant creates these read-only, human-run audit commands with nonzero exit on missing required artifacts:

```powershell
.\scripts\audit-submission.ps1
.\scripts\smoke.ps1 -BaseUrl http://localhost:8080
kubectl --context scd -n idea-validator get pods,jobs,cronjobs,hpa,pvc
git status --short
git log --oneline --all --graph -25
```

Audit reports honest gaps; it cannot certify screenshots/pipelines/training solely because matching filenames exist. Check contents, run IDs, source counts and metrics. Follow the role-specific final acceptance checklist, verify report page count, grader access, AI log, ADRs and actual human signatures. Model files and `.env` remain out of git. Record final main SHA and required artifact checksums. Stop destructive cleanup until submission/demo is finished. To pause after preserving evidence:

```powershell
minikube stop -p scd
```

Restart when needed with `minikube start -p scd`, verify context/readiness and rerun smoke; do not assume PVC data or image caches survive an unrelated rebuild. Never use `minikube delete` as an ordinary stop command.

---

