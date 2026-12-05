# Phase 02 Member 1 gate

Status: AWAITING_USER_VERIFICATION. User explicitly approved this phase on
2026-12-05 with pending partner CI/review and earlier provenance/artifact gaps.
No Phase 3 approval. Main remains protected; dev intentionally unprotected.

Human follow-up 2026-12-05: supplied PowerShell screenshot confirms mypy also
fails outside the assistant runner with the same Application Control import
block. This is not a code diagnostic or a successful type check. No security
bypass/reinstall attempted. Continue runtime verification while keeping this
check unverified; no final gate exception has been approved.

| Requirement | Implemented / verified offline | Remaining evidence |
|---|---|---|
| Routes/services/repositories | account_routes -> AccountsService -> AccountsRepository; separate owned tables | Real Postgres migration / runtime response |
| Secure accounts/session expiry | Salted scrypt, one concurrent hash, opaque hashed sessions, cookie flags, 8h expiry, revoke/login rotation and durable auth limits | Actual browser HTTP/HTTPS configuration and runtime |
| Ownership/validation/CSRF | Anonymous 401, other-owner 404, forged identity 422, CSRF/origin 403 tested | Two-account human HTTP smoke |
| Profile version/persistence | Server-owned identity and atomic expected_version; new repository restores ephemeral DB profile | Actual service restart, refresh/relogin E12 |
| Ideas/versions | Current and immutable historical record written atomically | Human browser edit/history |
| Pending M3 work | Durable run drafts, conversations, approval decisions; no execution or budget claims | Real restart check; trusted producer/runtime later |
| Cache versions/TTL/hits | Redis-compatible cache + owner-authorized producer adapter; profile edits miss; all version fields tested | Real Redis producer integration pending partner/M3 |
| Full UI skeleton | Real accounts/profile/drafts/history/pending work; canonical fixture verdicts, six dimensions, links, approval/challenge/what-if views | Built-image browser check; fixtures are development only |
| Error/loading/no-results | Session and storage errors, invalid responses, stale versions; example abstention/no results | Runtime error capture when observed |
| Offline checks | pytest/UI/lint/TypeScript/build/wheel/schema and script parse; see phase-02-local-checks.json | Mypy blocked by Windows Application Control; no pass claim |
| Migration/image/deployment | 0002_accounts prepared; HTTP cookie config, memory estimate updated | Human committed source SHA, images, migration, Compose and K8s |
| Handoff/demo | API/auth/ownership/cache handoff + nine-section teaching note written | Partner acknowledgement; new Phase 2 issue/reviewed PR |
| Evidence | Targets recorded; no runtime artifact fabricated | E12 and HTTP/restart screenshots on disk |

Existing ten AI-assisted/user-submitted queries remain unchanged. Mahrukh owns
her setup/queries/CI. No independent human-authorship certification or formal
review is inferred from user-reported verbal agreement or a merged PR.

Next: docs/phase-2-runbook.md in short steps; send the first failure/output.
Only mark the current phase fully verified after its actual evidence is reviewed,
or explicitly record user-authorized exceptions. Stop before Phase 3.

Human Compose checkpoint 2026-12-05: six images built at 2983d4366257;
Compose config passed, migrate-app Exited(0), all six thin services healthy.
Account smoke passed auth/ownership, CSRF, profile version2 and logout. Human
restart screenshot shows profile restarted and healthy; subsequent smoke read
retained profile and conversation with no intervening save. Actual safe result
is docs/evidence/phase-02-http.json (2026-12-05T11:49:02.1816927Z).
No model calls. Browser refresh/re-login E12, Phase2 K8s, Python type-check,
partner CI/review and Phase2 PR still pending. No Phase3 approval.

Browser history follow-up 2026-12-05: user screenshot shows saved idea v2,
original and reduced-scope descriptions and a CLARIFYING draft. Both history
labels incorrectly displayed Version1. UI used immutable snapshot storage version
instead of idea_version; corrected App/API types and added regression test.
16 UI tests, TypeScript and production build pass. Backend/data unchanged;
existing saved snapshots need no edits or migration. Updated UI image/browser
verification pending. Conversation restoration not visible in this screenshot.

Browser follow-up 2026-12-05: corrected UI screenshot shows idea history
Version1 and Version2 with original/reduced-scope descriptions. Subsequent
Pending work screenshot shows stored clarification version2 and the supplied
80-hour-team/small-MVP reply. CLARIFYING/no execution and no pending approvals
are expected. Chat screenshots inspected; local image files not inferred.
Phase2 K8s update, Python type check and partner CI/review/PR remain pending.
Application history fix was committed/pushed as2ec7f49 per supplied terminal;
retain that source image tag when committing evidence-only documentation.
