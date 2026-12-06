# Member 1 Phase 02 demo notes

Date: 2026-12-05. Status: AWAITING_USER_VERIFICATION.
Phase 2 explicitly approved after user reported PR #5 merged and supplied a
successful branch sync to 6a9a121. Partner CI/review/evidence gaps carried forward.
Offline implementation is prepared; no new live Postgres, Docker or K8s result
is claimed. Phase 3 is not authorized.

## 1. What this adds and why

People can have separate accounts, save their own profiles and ideas, and return
to pending work. A session identifies the user; database records retain ownership.
The other screens show how decisions will look using labelled examples. A saved
draft is real data, while an example GO card is not a real assessment.

## 2. Starting situation, steps and current behavior

Phase 1 proved the thin deployment using a public development profile. Phase 2
adds a separate authenticated API without importing that profile into an account.
We added validated account/edit records, password/session helpers, layered
application persistence and a migration following the owned Phase 1 revision.
Gateway exposes only known paths; the profile module checks every record owner.
UI restores a session, edits a profile, saves idea versions and pending runs,
and restores conversations/approval decisions. Examples remain clearly separate.
Existing ten queries and Mahrukh's implementation remain unchanged.

## 3. Files, concepts and function walkthroughs

| File | Responsibility |
|---|---|
| contracts/accounts.py | Input constraints; no client-controlled profile identity/version |
| services/profile/src/security.py | Salted scrypt and token hashes |
| services/profile/src/account_routes.py | HTTP JSON/cookie/session/CSRF boundary |
| services/profile/src/accounts.py | Ownership, stale-edit policy and approval decisions |
| services/profile/src/accounts_repository.py | SQL transactions and durable records |
| services/profile/migrations/versions/0002_accounts.py | Separate owned app schema history |
| scd_shared/cache.py | Complete version keys, TTL and safe hit logging |
| services/profile/src/result_cache.py | Owner/current-version lookup before a trusted producer |
| services/gateway/src/main.py | Allowlisted same-origin API forwarding |
| services/ui/src/App.tsx | Real account/profile/draft/history screens |
| services/ui/src/PendingWork.tsx | Saved conversations and explicit approval decisions |
| services/ui/src/Preview.tsx | Invented decision/agent/challenge/what-if examples |

register: Credentials -> normalized username and salted password hash -> users.
login: limited auth attempt -> constant-time password verification -> opaque
random cookie; database stores only its hash, CSRF and expiry. A new login revokes
the previous one. authenticate rejects missing, expired or revoked credentials.
save_profile derives user_id from the session, increments expected_version and
uses an atomic conditional update; stale edits return 409 rather than overwriting.
save_idea writes current idea and immutable history in the same transaction.
draft_run persists CLARIFYING and an empty conversation together; no queue/model
is started. decide_approval checks owner/pending/current version before storing
a decision. It does not reserve budget or execute a call; M3 will own that runtime.

## 4. Follow one profile save end to end

Alice signs in. The browser retains an HttpOnly cookie; JS keeps only a CSRF token
in memory. Her form contains 10 hours/person/week, 4 weeks, 2 people. It sends a
PUT /api/me/profile JSON body with expected_version 0 and editable fields.
Nginx strips /api and forwards to gateway. Gateway passes the cookie/custom/CSRF
headers to profile. The route validates input and session, then calls AccountsService.
The service derives Alice's ID; AccountsRepository commits a version 1 profile
in scd_app.profiles. Response returns the saved profile. UI displays 80 hours and
saved version 1. Changing to 12 hours creates version 2 and 96 hours capacity.
User B has a different session and cannot choose Alice's ID in that endpoint.

Cache example: retrieval for Alice/profile1/idea1/rubric1/snapshotA is different
from Alice/profile2/idea1/rubric1/snapshotA. A profile edit makes the previous key
unreachable. Old keys expire by TTL; they are not returned as current results.
The adapter is tested with fixture producers; live retrieval integration is pending.

## 5. Commands/checks actually run

Offline pytest covers password hashing, cookies, CSRF/origin checks, expiry,
revocation, account isolation, stale writes, idea histories, pending conversations,
approval ownership/idempotence and cache versions. SQLite is ephemeral memory;
a fresh service/repository is tested, not a real machine/database restart.
UI tests cover account/profile/error/history views, all four verdict labels, both
stability labels, six-dimension/source views, example approvals/challenges/what-if,
and saved approval/conversation API calls. TypeScript and Vite production build,
lint and local offline wheel build passed. See phase-02-local-checks.json for final
counts. Windows Application Control blocked mypy; record it as unverified.
No Git, install, Docker, migration, hosted call, ingestion or K8s command was run
by the assistant. docs/phase-2-runbook.md contains the human steps.

## 6. Evidence, limitations and failures

The first TypeScript check caught unsafe union-property access in fixture views;
it was corrected using explicit narrowing. Import ordering was fixed. Existing
Starlette/httpx test-client deprecation warning remains non-failing; no package
change or install was attempted. Windows blocked a compiled mypy import; do not
claim Python type checking passed or disable security to bypass it.

Current missing evidence: actual Phase 2 migration/image/runtime responses,
profile after refresh/re-login and restart, E12 local screenshot, new issue/PR,
real partner review/CI acknowledgement. No new runtime image SHA yet.
Preview links are illustrative; quotations and scores are invented placeholders.
M11 rules, budget execution, actual SSE, retrieval and model calls are later phases.

## 7. Five security/cache questions and answers

1. Why hash rather than encrypt passwords? Login needs a comparison, not recovery.
   A slow salted scrypt hash makes password guessing harder after a database leak.
2. Why not keep the login token in localStorage? HttpOnly cookies keep that token
   out of ordinary JS reads. CSRF checks are still needed when cookies are sent.
3. Why is user_id absent from the edit body? Ownership must come from the verified
   session. A caller cannot grant themselves another user's record by editing JSON.
4. Why does an edit require expected_version? Two open tabs can overwrite each
   other. The conditional update accepts one version and rejects stale writes.
5. Why include snapshot and model/rubric versions in cache keys? The same query
   can produce a different valid answer after evidence or scoring changes. TTL
   alone cannot prevent an old answer being reused as a current one.

## 8. Suggested 60ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€¦Ã‚Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã¢â‚¬Â¦ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œ90 second demo

"This is Fieldnote. I create an account and save a profile. Hours mean per person,
per week. After a refresh and another login, the profile should still be here.
An edit creates the next version instead of silently overwriting someone else's
change. Gateway handles HTTP; the application service checks ownership; the
repository writes Postgres. I can save an idea and compare its versions. Pending
conversations are stored too. Here are labelled examples of the future verdict,
approval, challenge and what-if screens. They do not call a model or claim real
scores. Cached results include the current profile, idea and evidence versions,
so changing a profile cannot silently reuse its old result. My partner's retrieval
and CI integration remain separate work."

Use future/conditional wording until the human runtime checks actually pass.

## 9. Gate and next phase

Follow the human runbook and save E12 for the real profile, not a fixture.
Record actual outputs, failures and image SHA; review the Phase 2 PR with Mahrukh.
Stop after Phase 2. Phase 3's deterministic verdict engine/calibration requires
new explicit transition approval. Do not count preview scores as engine results.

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
