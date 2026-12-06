# Phase 0 gate checklist

Overall: APPROVED by explicit user request to start Phase1 while carrying partner
work/evidence gaps forward. Pending rows remain honest; approval is not a claim
that original exit conditions were all verified. See Phase1 checklist for current work.

| Requirement | Owning file | Verification | Actual result/evidence | Status |
|---|---|---|---|---|
| Full guide and both PDFs | source files; source-review.md | All guide lines, 6+8 text pages + rendered overview | Read; page counts confirmed | VERIFIED_AWAITING_APPROVAL |
| Explain Discover/Validate and request route | architecture.md, demo note | Source cross-check | Draft written; no running product claimed | VERIFIED_AWAITING_APPROVAL |
| Module/image/job/API/data inventory | module-inventory.md, handoff, ownership.md | Coverage review vs D/G | All inventoried as proposals; Mahrukh review pending | IN_PROGRESS |
| Architecture/requirements/owner matrix | architecture.md, requirements-matrix.md | Map D/G/M requirements to owners/checks | Written; future checks NOT_STARTED | VERIFIED_AWAITING_APPROVAL |
| Contract schema + frozen semantics | contracts/schema.json, ADR001/002, handoff | JSON/ref/required audit; actual partner agreement | Skeleton written; runtime validation deferred Phase1; partner pending | AWAITING_USER_VERIFICATION |
| Both environments/tools known | environment.md | Actual human outputs | Member1 tools/engine verified. Per user, Mahrukh owns her independent setup verification/troubleshooting; do not block Member1's independent tasks on collecting her logs | AWAITING_USER_VERIFICATION |
| Accessible repository/bootstrap/branches | phase-0-runbook.md, ADR004 | Actual remote refs/URLs/branch list | Seed fa3bafa/main/dev/member-1 push verified; issue #1 exists; user reports Phase0 PR merged into dev; member-2/access confirmation pending | AWAITING_USER_VERIFICATION |
| Main protection; dev user override | evidence/manifest.md, ADR004 | Main settings evidence; explicit user decision | Main rule listed/settings user-confirmed; dev deliberately unprotected (2026-12-03 override), not original-guide compliance; final main checks Phase1 | AWAITING_USER_VERIFICATION |
| Hosted and free GPU preflight | environment.md, scripts/preflight-hosted.ps1 | Sanitized human results or explicit blocker | Hosted request PASSED (6 tokens/11285ms); GPU allocation PASSED (Tesla T4/15360MiB). Both screenshots inspected, safe metadata saved; no runtime integration/training claimed | VERIFIED_AWAITING_APPROVAL |
| 10 real-card queries per human | handoffs/retrieval-query-worksheet.csv | Read sample cards/query authors/card IDs | Ten AI-assisted Member1 submissions stored, IDs/snapshot integrity passed, user confirmed relevance. Independently human-written evaluation queries not certified; Mahrukh owns her10 | AWAITING_USER_VERIFICATION |
| Human label plan agreed | human-labeling-plan.md | Both acknowledge grouped split/independent labels | Member1 reports Mahrukh agreed to the described plan; no labels/results inferred | VERIFIED_AWAITING_APPROVAL |
| Issue/PR templates, AI log, unsigned contributions | .github, ai-usage-log.md, contributions.md | File inspection | Prepared; no review/signature invented | VERIFIED_AWAITING_APPROVAL |
| 3+ ADRs incl conflicts/git | decisions/001-004 | Explicit source reconciliation | Four drafts, awaiting acceptance | AWAITING_USER_VERIFICATION |
| Required simple teaching note | demo/member-1/phase-00.md | Nine sections + viva + spoken demo | Prepared | VERIFIED_AWAITING_APPROVAL |
| Contract PR/partner acknowledgment | handoff receipt | Real issue/PR/review/merge links | PR#2 merge13d62e8 and PR#3 merge3e43def into dev verified; issue#1 linked. Both show0 checks/No reviews; verbal agreement user-reported. Merges verified, formal review requirement outstanding | AWAITING_USER_VERIFICATION |
| Phase approval | member-1.md | User exact transition after verification | Not requested as a substitute for missing evidence | NOT_STARTED |

Remain in Phase 0 to inspect evidence and fix issues. Phase 1 services, package
locks, Compose/Kubernetes and application tests are not authorized yet.
