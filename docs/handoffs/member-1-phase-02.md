# Member 1 Phase 2 handoff

Date: 2026-12-05, Asia/Karachi. Implementation prepared; live integration pending.
User approved Phase 2 with partner CI/review and earlier evidence gaps carried forward.
User reports PR #5 merged into dev; supplied terminal shows member-1 fast-forwarded
and pushed to 6a9a121. This does not establish a formal partner review or CI result.

## Ownership and interface

M2 below means application module M2, owned by Member 1, not team Member 2.
Member 1 owns scd_app users, sessions, auth_windows, profiles, ideas, idea_versions,
runs, approvals, conversations and verdict_references. Revision 0002_accounts
follows 0001_phase1_profiles in scd_app.scd_app_alembic_version. It does not touch
partner KB migrations, evidence tables or AgenticOps trace indexes. Existing thin
profiles remain a separate development table; no automatic account import.

M3 will own transitions and trusted creation of approval/verdict references,
using this repository. There is no browser endpoint that creates arbitrary
approval estimates, verdicts or completed runs. Partner trace storage references
run_id; it must not independently mutate application run/approval state. This
ownership proposal awaits Mahrukh's acknowledgement; no agreement is invented.
No orchestrator execution, budget reservation, SSE runtime or retrieval is added.

## Public API (browser prefix /api)

| Method and path | Body / result |
|---|---|
| POST /auth/register | Credentials(username,password); 201 user_id |
| POST /auth/login | Credentials; opaque cookie + user_id, csrf_token, expires_at |
| GET /auth/session | Current account and CSRF value, or 401 |
| POST /auth/logout | Empty JSON; revoke current session and clear cookie |
| GET /me/profile | {profile: Profile or null} |
| PUT /me/profile | ProfileEdit; expected_version 0 for first save, then current version |
| GET, POST /ideas | Owned list / new IdeaEdit(expected_version=0) |
| GET, PUT /ideas/{id} | Owned record / edit with current expected_version |
| GET /ideas/{id}/versions | Owned immutable version snapshots |
| POST /runs | RunDraft(idea_id,mode); durable CLARIFYING draft, execution_available=false |
| GET /runs, /runs/{id} | Owned pending work; no workflow is executed |
| GET, POST /runs/{id}/conversation | Read / append with expected_version and message |
| GET /approvals | Owned list; empty until a trusted producer supplies requests |
| POST /approvals/{id}/decision | Current expected_version + approved/declined; no execution |
| GET /verdict-references | Owned references; empty until trusted verdict production |

Gateway allowlists paths and forwards the session cookie, CSRF/custom headers and
request ID to profile. Profile makes ownership decisions from the stored session,
never a caller-supplied user_id. Other-owner IDs and absent IDs both return 404.
Stale writes return 409; schema errors 422; unauthorized 401; CSRF/origin 403;
storage failure 503. Lists are bounded to 200; pagination is future work if needed.

ProfileEdit example (identity/version are server controlled):

```json
{"expected_version":0,"skills":["python"],"hours_per_week":10,"weeks_available":4,"team_size":2,"compute":"laptop","goal":"portfolio","interests":["education"]}
```

Cookie: scd_session, HttpOnly, SameSite=Strict, path=/api, 8-hour absolute expiry.
Only its SHA-256 hash is persisted; random token is 256 bits. New login revokes
prior sessions. Logout revokes before clearing. No token goes into localStorage.
CSRF value comes from login/session and is held in JS memory. All writes require
JSON and X-SCD-Client:web; authenticated writes also require X-CSRF-Token. Origin
is checked against explicit PUBLIC_ORIGINS; cross-site Fetch Metadata is rejected.
Do not add credentialed cross-origin CORS as a workaround.

COOKIE_SECURE defaults true. Local Compose/Minikube set false only for loopback
HTTP. HTTPS deployments must set true and update PUBLIC_ORIGINS to exact public
origins. No wildcard origins or forwarded Host trust. Register/login limits are
durable: 10 per normalized username per 5 minutes, 100 per operation globally.
These simple course-demo limits can temporarily lock an account; production
identity recovery and sophisticated abuse controls are outside this scope.

Passwords: salted scrypt N=131072,r=8,p=1,32-byte derived key, 16-byte random salt;
constant-time comparison, 12..128 characters. Passwords and session credentials
are never returned in API records or request logs. No hosted secret is needed.
One hash at a time per process bounds memory; concurrent authentication returns
retryable 503. Profile pod request/limit proposed 192Mi/384Mi for the ~128Mi scrypt
cost plus Python/application overhead. New runtime measurements are pending;
Phase 1's 64Mi profile observation is not evidence for this new authentication load.

## Cache integration boundary

scd_shared/cache.py provides Redis-compatible SETEX, TTL default 300 seconds
(bounded 1..3600), hit/miss/error JSON logging without query/user/body logging.
services/profile/src/result_cache.py binds trusted producers to authoritative
owner, profile and idea versions. Key includes query, result kind, user_id,
profile/idea versions, rubric/config/model/snapshot/prompt/engine versions.
Edits increment versions atomically, so old keys become unreachable and expire;
no unsafe global cache flush. Cache outages fall back to the producer.
There are no real retrieval/verdict producers yet: tests use explicit fixtures.
Partner integration must supply actual snapshot/model/rubric identities and
validated payloads before claiming cache hits for live retrieval or verdicts.

## UI boundary and handoff to later phases

Real: account login/logout, editable saved profile, idea drafts and versions,
pending run/conversation persistence and approval decisions. Discover/Validate
forms save drafts, not generated results. History restores saved records.
Preview is separate and visibly labelled. Four canonical Verdict examples and
Evidence records validate against shared models; they contain invented scores,
placeholder quotations and illustrative links, never collected evidence.
Preview approval, challenge and what-if actions have no API/model calls or spend.
M11 rules/real challenge/what-if remain Phase 3; M3 runtime remains Phase 4.

Source image SHA and actual runtime acceptance for this new phase are pending a
human commit/build. Phase 1 image 1686f82d4e50 does not contain Phase 2 code.
Follow docs/phase-2-runbook.md. No Phase 3 transition approval yet.

Implementation references checked 2026-12-05:
[Python scrypt](https://docs.python.org/3.12/library/hashlib.html#hashlib.scrypt),
[OWASP password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html),
[OWASP sessions](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).

Final scoped runtime checkpoint2026-12-05: human Kubernetes browser check
shows saved profile version1, Python/React, Education,10h/person/week,4weeks,
2people and80-hour capacity after refresh instructions. Compose and Kubernetes
account/persistence smoke, actual app migration/rollout and browser checks have
now been observed. This does not verify full retrieval/verdict cache producers,
real agent budget execution, Python type check or partner CI/review. Phase2
issue/PR and explicit gate disposition still pending; no Phase3 started.
See phase-02-gate-review.md. Screenshots remain externally saved per user.
