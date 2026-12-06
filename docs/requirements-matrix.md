> Current Phase 6 checkpoint (2026-12-06): IN_PROGRESS; see Section "Current Phase6
> integration checkpoint" below for latest offline checks (207 backend tests, 19 UI
> tests, Ruff, human Linux mypy 113). Earlier Phase 4 and Phase 5 headers below are
> historical and preserved for provenance.

> Historical Phase5 checkpoint 2026-12-06: explicitly authorized; platform/Jenkins
> preparation IN_PROGRESS. Actual instance, build, registry, resource, policy,
> nightly and full partner acceptance remain pending. No Phase6 approval.

# Requirements, ownership and evidence

> Historical Phase4 checkpoint2026-12-05: owned M3/M8/workflow UI are implemented
> and offline checked (107backend/19UI; human Linux mypy56). Actual Phase4
> Compose/K8s/browser and live U1-U10/model/M5/M13 integration remain pending.
> Earlier phase-specific rows/logs are historical; use Phase4 checklist/gate for
> current acceptance. PR9 merged; no Phase5 approval or fabricated partner review.


Sources: D = `reference/Project (2).pdf` (Description, 6 pages); G =
`reference/Project_Guide (1).pdf` (Guide, 8 pages); M = master guide section/phase.
All 14 PDF pages and the entire master guide were read. Plans are not evidence of
implementation. Paths below marked planned do not exist yet. Phase 0 document
creation never verifies the eventual product requirement.

| ID / requirement / source | Owner and owning file (planned unless already present) | Verification method | Actual result / evidence path | Status |
|---|---|---|---|---|
| P00-01 Read sources/inspect workspace (M phase0) | M1; architecture.md | Full read, page render, filesystem inspection | 6+8 pages read/rendered; initial folder has no application/.git; no AGENTS found | VERIFIED_AWAITING_APPROVAL |
| P00-02 Architecture/module/API/data inventory | M1; architecture.md, module-inventory.md, handoff | Cross-check all modules/capabilities vs D/G | Drafts written; no partner acceptance | IN_PROGRESS |
| P00-03 Ownership/report/screenshots | Both; ownership.md, evidence/manifest.md | Human agreement | Mahrukh named by user, acknowledgment absent | AWAITING_USER_VERIFICATION |
| P00-04 Schema/semantics/budget/SSE freeze | Both; contracts/schema.json, handoff, ADRs | Offline structural audit then partner review | 20 definitions drafted; semantic/runtime validation not run | IN_PROGRESS |
| P00-05 Both environments known (M appendix A) | Both; environment.md | Human versions/daemon/hardware outputs | M1 PATH observations only; M2 unknown | AWAITING_USER_VERIFICATION |
| P00-06 Empty remote/bootstrap/access | Both; phase-0-runbook.md, ADR004 | Human ref/access/branch outputs | User reports no branches/commits; no remote tested | AWAITING_USER_VERIFICATION |
| P00-07 Main protection and branch flow; dev override | Both; ADR004, evidence/manifest.md | Main settings inspection/E01; record user deviation | Main rule listed, settings user-confirmed; dev explicitly unprotected per 2026-12-03 user instruction, not compliance with original master-guide rule; main CI checks Phase1 | AWAITING_USER_VERIFICATION |
| P00-08 Hosted/GPU access or explicit blocker | M2 leads; environment.md | Human preflights, safe metadata | M1 supplied successful hosted API request (gemini-3.5-flash-lite) and Colab Tesla T4 allocation (15360MiB); screenshots inspected, safe JSON saved; training/runtime integration not claimed | VERIFIED_AWAITING_APPROVAL |
| P00-09 First 10 queries each after real samples | Both; handoffs/retrieval-query-worksheet.csv | Inspect cards/human authorship/relevant IDs | No sample cards; worksheet blank | AWAITING_USER_VERIFICATION |
| P00-10 Labeling plan/templates/AI log/contributions | Both; human-labeling-plan.md, .github, ai-usage-log.md, contributions.md | Review plan, real human acceptance | Drafts created, no labels/signatures/reviews invented | IN_PROGRESS |
| P00-11 Demo notes and exact gate | M1; demo/member-1/phase-00.md, progress | Read nine teaching sections/checklist | Written; phase not approved | IN_PROGRESS |
| U1 Accounts/editable profile (D2) | M1; services/profile,gateway,ui | Persistence/relogin, version influence, isolation | No implementation | NOT_STARTED |
| U2 Ranked Discover with verdicts (D2) | M1; ideation,orchestrator,ui + M2 evidence | Live cited ranked ideas through validator | No implementation | NOT_STARTED |
| U3 Live agents/tool/spend (D2) | M1 events/UI + M2 traces | Correlate SSE with traces/usage | Contract proposal only | NOT_STARTED |
| U4 Approval before overbudget (D2) | M1 orchestrator + M2 tools | Concurrent reservation/restart/decline/resume exactly once | Contract proposal only | NOT_STARTED |
| U5 Validate/useful clarification (D2) | M1; orchestrator/ui | Real idea -> bounded questions -> result | No implementation | NOT_STARTED |
| U6 Full card (D2) | M1; verdict/ui | Gates, six scores, links, weights, confidence, stability | No implementation | NOT_STARTED |
| U7 Applied what-if version2 (D2) | M1; verdict/orchestrator/profile/ui | Minimal under declared grid; actual rescore; immutable v1 | No implementation | NOT_STARTED |
| U8 Challenge (D2) | M1 workflow + M2 critic | Supported/unsupported claim audit | No implementation | NOT_STARTED |
| U9 History/compare (D2) | M1; profile/ui | Ownership and six-dimension version comparison | No implementation | NOT_STARTED |
| U10 Abstention with reason (D2) | Both; verdict/scorers/ui | Thin/invalid evidence, no guessed scores/citations | Schema proposal only | NOT_STARTED |
| M1 Gateway runtime URL/auth/rate limits/input/component tests (D3) | M1; services/ui,gateway | Built image /api route and auth/validation/component checks | No implementation | NOT_STARTED |
| M2 Layering/migrations/cache TTL/version/hits (D3,G1) | M1; services/profile | Restart, profile edits, cache invalidation, separate migrations | Ownership plan only | NOT_STARTED |
| M3 State machines/parallel/retry/partial refresh (D3) | M1; services/orchestrator | Recorded failure/replay, durable resume, stale result tests | Plan only | NOT_STARTED |
| M4 >=3 sources/scheduled/on-demand/failures (D3) | M2; services/scouts | Real API collection/counts, CronJob and failure case | No data or implementation | NOT_STARTED |
| M5 allowlist/throttle/robots/cache/sanitize (D3,G4) | M2; services/tools | API connector tests, redirects/private IP/metadata/size checks | No implementation | NOT_STARTED |
| M6 hybrid+rereank/filter/freshness/coverage (D3) | M2; services/kb | Lexical/vector/RRF plus separate reranker comparison | Plan only, no quality result | NOT_STARTED |
| M6 retrieval >=20 handwritten queries (D3) | Both queries/M2 harness; eval/retrieval | Snapshot-linked Recall@5/nDCG@5 baseline regression | No human queries | NOT_STARTED |
| M6i >=1500 useful deduped cards (D4) | M2; jobs/ingestion | Per-source real counts, idempotent repeat, provenance/license | No collected cards | NOT_STARTED |
| M7 Named niches/monthly trends/gaps (D4) | M2; services/analyst | Source-linked series/gap output and drift audit | No implementation | NOT_STARTED |
| M8 <=3 debate rounds/citations/drop defeated (D3-4) | M1; services/ideation | Recorded debate plus live survivor validation | Plan only | NOT_STARTED |
| M9 four agents/six dimensions/rubrics/features (D4) | M2; services/validators,rubrics | All six unique evidence-backed outputs or abstentions | Mapping proposed | NOT_STARTED |
| M10 1B-3B tuned model/fallback (D4,G4) | M2; services/scorer | Real artifact readiness; invalid JSON retry once then hosted | Candidate only | NOT_STARTED |
| M10t real >=300 train/>=60 handchecked (D4,G4) | M2 + both reviewers; jobs/finetune | Grouped splits, >=30 each, logs/loss/settings/checkpoint/export | No training or labels | NOT_STARTED |
| Model comparison base/tuned/hosted incl negative (G4,D6) | M2; eval/model | Same held-out set; MAE, within1, native JSON/evidence, latency/cost | No measured metrics | NOT_STARTED |
| M11 deterministic/config/version tests (D4-5) | M1; services/verdict,config | Same input, same result; no model verdict authority | ADR proposal only | NOT_STARTED |
| Gate order evidence/effort/risk/duplicate (D5) | M1; services/verdict | Individual/combined failure boundary tests; real blocker/product | Rules documented | NOT_STARTED |
| Weight presets/confidence/threshold/floor (D5) | M1; services/verdict | 49.99/50/69.99/70; .5 confidence; first-five-only floor | No engine | NOT_STARTED |
| Challenge reductions/idempotence (D5) | M1 + M2 critic | Unique objections -.5 cap1; -.1 confidence; retry supported/unsupported | ADR proposal | NOT_STARTED |
| Sensitivity 14 runs/least-confident (D5,G2) | M1; services/verdict | Proportional +/-20%, +/-1 clamp/ties/duplicate change; preserve baseline | Ambiguity recorded ADR001 | NOT_STARTED |
| What-if smallest declared search/recompute (D5) | M1; services/verdict,orchestrator | Finite grid/cost/tie/blocked/impossible and actual v2 | Plan only | NOT_STARTED |
| Worked example 70.5/~69.87/73.5 (D6) | M1; services/verdict tests | Calculate, then all sensitivity scenarios, no assumed stable result | Source discrepancy documented | NOT_STARTED |
| M12 support/injection/input/budget rails (D4) | M2; services/critic | Poisoned fixtures; retrieved instructions cannot control tool/verdict | No implementation | NOT_STARTED |
| M13 trace/replay/budgets/registry (G4-5) | M2; services/agentops | Correlated safe usage with pricing metadata, labelled replay | Contract skeleton | NOT_STARTED |
| M13 drift/dashboard/nightly eval (G5) | M2 + M1 Jenkins; jobs/evaluation | Freshness/niche/verdict shift; metrics; completed real K8s Job | No runs | NOT_STARTED |
| Required behavior failures (G5) | Both; tests/integration,eval | Offline recorded invalid JSON/timeout/empty source/poison; real integration | No fixtures/test execution | NOT_STARTED |
| User isolation/auth/secret hygiene (D1,G8) | Both; gateway/profile/tools | UserB denied A's runs/approvals/history; no leaked keys | Plan only | NOT_STARTED |
| Shared JSON input/output/contracts (G1-3) | Both; contracts | Valid/invalid/range/ref/ownership/idempotency tests | Draft skeleton; semantic tests Phase1+ | NOT_STARTED |
| Every module own deployable/image (D1,3-4,G3) | Both; per-module Dockerfiles | Build all 14 service +3 job images; SHA tags/scans | Inventory proposal only | NOT_STARTED |
| Multi-stage/non-root/pins/.dockerignore (G3) | Each author; Dockerfiles | Inspect built image user/stages/dependency pins | No images | NOT_STARTED |
| Compose thin and K8s early (G3,8,M phase1) | M1; docker-compose.yml,k8s | Actual thin UI->gateway->owned service/db path | Not implemented | NOT_STARTED |
| Actions all PR gates (G5) | M2; .github/workflows | Real lint/type/unit/component/retrieval/all-image scan/manifest jobs | Only issue/PR templates exist, no workflow | NOT_STARTED |
| Git real PR/review/conflict (G3,D6) | Both; ADR004/evidence | Small linked issue/PRs, actual checks/review, harmless conflict resolution | No remote history verified | NOT_STARTED |
| Jenkins build/tag/push/deploy/smoke/failure (G5-6) | M1; Jenkinsfile,infra/jenkins | Real controller/agent/RBAC, dev and final exact main SHA runs | Plan only | NOT_STARTED |
| K8s all modules/services/namespace/ingress (G6) | M1; k8s | Readiness all deployments + jobs separate, ingress and host route | No cluster | NOT_STARTED |
| PVC/Secrets/ConfigMap/model import/migrations (G6) | M1 integration, M2 artifact; k8s | Persistence on replacement, checksums, secrets never committed | Plan only | NOT_STARTED |
| Probes/resources/HPA (G6) | All measure/M1 integrate; k8s | kubectl top/load, actual requests/limits, gateway HPA metrics | No measurements | NOT_STARTED |
| CronJobs/scouts/ingest/eval Jobs (G6) | M2 commands/M1 manifests | Real scheduling, bounded successful jobs, logs/results archived | No jobs | NOT_STARTED |
| NetworkPolicy M5 only (G7) | Both; k8s,tools | Same URL blocked non-M5/allowed M5, DNS/internal proven | Calico proposal only | NOT_STARTED |
| Rolling update/rollback (G6) | M1; k8s/scripts | Two real SHA images, maxUnavailable0, restored image+smoke | No runs | NOT_STARTED |
| Human verdict tuning/holdout (G7,D6) | Both; eval/verdict,config | Independent labels, before/after matrix, harmful false-GO, no leakage | Labeling plan proposed | NOT_STARTED |
| Report <=10p excluding screenshots (D6) | Both; docs/report.pdf | Actual rendered/page-count/content/evidence audit | Section ownership only | NOT_STARTED |
| Repo reproducibility/access/artifact manifests (D6) | Both; README,artifacts | Fresh start, grader access, pinned URLs/revisions/checksums | Bootstrap README only | NOT_STARTED |
| Captioned evidence E01-E22 (D6,M9) | Both; docs/evidence | Inspect actual image/run IDs/timestamps/content | Ledger only, no captured screenshots | NOT_STARTED |
| AI log/3+ short ADRs/signed contributions (D6,G8) | Both; docs | Human review/log updates/signatures matching history | Four proposed ADRs/log/unsigned table; no acceptance/signatures | IN_PROGRESS |
| Final dev->main release and rehearsal (M phase7) | Both; docs/demo,release PR | Both readiness approvals; exact main build/U1-U10/smoke | No release; main intended seed until Phase7 | NOT_STARTED |


Phase1 current checkpoint: canonical contracts, six owned skeletons, tests/UI,
Dockerfiles/Compose/thin K8s and scripts implemented. Offline19 backend+3 UI,
lint/types/build/package passed; npm after-audit0. This advances implementation
rows only; live data, training, auth, real verdict/workflow, image builds, runtime
Compose/K8s and CI/review acceptance remain pending. Detailed actual requirement
statuses and owners: docs/progress/member-1-phase-01-checklist.md.

## Phase 2 checkpoint ? 2026-12-05

Current scoped status supersedes earlier NOT_STARTED implementation rows; full
product acceptance still needs later-phase integrations.

| Requirements | Implementation now | Evidence / pending |
|---|---|---|
| U1, M1, M2 | Accounts, private profile, sessions/CSRF, layering, owned migrations and stale-edit checks | Offline tests; human Postgres/relogin/restart/E12 pending |
| U2/U5 | Real Discover/Validate draft forms; persisted pending runs/conversations | Actual agent/retrieval execution later |
| U3/U4 | Saved approval decisions + separate invented event/quota/approval examples | Real M3 budget reservations/SSE/agent execution later |
| U6/U7/U8/U9/U10 | Four canonical verdict examples, stability, six dimensions/links, challenge/what-if and comparison; real idea version histories | UI tests only for invented decision examples; no scoring/challenge/rescore acceptance |
| M2 cache | Authorized producer adapter, all user/profile/idea/rubric/config/model/snapshot/prompt/engine identities + TTL/hit logging | Offline fixture hit/invalidation; real partner producers pending |

Phase1 PR5 merged per user and sync output6a9a121. Partner formal review/CI remains
pending; Phase2 transition explicitly authorized. Ten existing queries unchanged.

## Phase3 checkpoint2026-12-05

M11 now implements ordered gates, confidence/threshold/floor rules, exact
arithmetic, supported objection adjustments,14 sensitivity scenarios and a
bounded two-field minimum what-if. Internal HTTP/config contracts and proposed
server presets/ConfigMap are implemented; full88tests and human Linux mypy49files
pass. This supersedes earlier M11 NOT_STARTED implementation entries, but new
container HTTP/ConfigMap deployment remains unverified until human outputs.
Calibration CLI exists with provenance/split guards and synthetic tests; real
before/after human matrices and holdout are still pending joint work. Full U2?U10
live journeys remain Phase4/6; no model results/accuracy or final UI claimed.
Existing ten search queries unchanged. No Phase4 transition approval.

## Current Phase6 integration checkpoint (2026-12-06)

This supersedes earlier implementation-not-started notes while retaining their
historical evidence. Current phase is IN_PROGRESS; full acceptance is unverified.

| Requirement area | Current implementation/check | Remaining actual acceptance |
|---|---|---|
| M3/M5/M9/M10 resource bounds | Scoped per-attempt claim/receipt chain; native retries and hosted count/generation accounted;177offline tests and human mypy112 at that checkpoint | Real model/provider artifacts, complete deployment and measured cap/failure checks |
| M12 / unsupported scores and challenges | Workflow adapter, poisoned-evidence block, candidate-scoped abstentions, explicit cited challenge screening; heuristic limitation visible | Semantic/held-out critic quality and live workflow evidence |
| M13 / trace and accounting | Workflow receipts readable in history/replay/metrics; idempotent retry, same-run double-count avoidance, unknown metrics retained | Actual complete outbox delivery, persisted live replay and representative measurements |
| Latest critic/trace source |188backend tests/Ruff,19UI tests, UI TypeScript and human mypy113 passed | Commit/PR/deployment and real integrated acceptance |

No synthetic record or source check satisfies the real corpus, training, human
labels, calibration matrices, full U1-U10 or final release requirement.

### Phase6 discovery and rollback checkpoint

Typed bounded debate, cited proposal/objection checks and hosted usage provenance
have offline tests. Opt-in dev replay rollback tooling checks verified previous
release identity and restoration, and intentionally keeps the failed build red.
207 backend tests and human Linux mypy113 pass. Actual live discovery, controlled
rollback execution, full deployment and real evaluations remain pending.
