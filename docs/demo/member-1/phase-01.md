# Member1 Phase01 demo notes

Status: AWAITING_USER_VERIFICATION. Scope: six owned service skeletons and a thin
development path. Human approved starting Phase1 with Phase0 gaps pending; this
is not a statement that all Phase0 teacher evidence exists. No Phase2 approval.

## 1. What this adds and why

We now have code that can become independently running modules. Shared Pydantic
models reject malformed messages. UI/gateway/profile/verdict form a small path:
save a development profile, calculate its available hours and return an explicit
transport fixture. Orchestrator and ideation are honest incomplete skeletons.
Compose supports development; Kubernetes is still the required deployment target.
We build the deployment route early instead of postponing it to the final day.

## 2. Starting situation -> steps -> current behavior

1. Started after Phase0 PR3 merged into dev; user authorized Phase1 while Mahrukh
   starts her own work tomorrow. Member1 kept on persistent member-1.
2. Implemented canonical models.py, generated JSON Schema and meaningful tests.
3. Added shared FastAPI request/error/probe infrastructure and five backend apps.
   Profile has route/service/repository separation and its own app migration.
4. Built a React/TypeScript development UI and runtime /api proxy configuration.
5. Human created .venv, installed Python/npm packages. Initial path typo was
   corrected from ..venv to .\.venv. First npm install exposed4 vulnerabilities.
6. Human saved audit JSON. AI selected targeted Vite7.3.8/Vitest4.1.12 updates;
   human reinstalled/re-audited. After report shows0, tests/build reran successfully.
7. Wrote six independent Dockerfiles, scoped Compose, staged thin K8s and human
   scripts. Added Jenkins readiness plan; no live infrastructure command executed.
8. Ran offline tests/types/lint/build. Fixed an import-order issue and one typed
   ErrorCode mismatch. Initial wheel build hit a sandbox cache denial; approved
   offline retry built the local wheel without network or installation.
9. Waiting for real image builds, Compose/Postgres/Redis, Kubernetes round trip,
   screenshot artifacts and partner Actions/image/PR handoffs. No full stack claim.

## 3. Files and concepts to explain

| File | Teacher discussion |
|---|---|
| [models.py](../../../contracts/models.py) | Field bounds/enums, card#chunk identity, finite values, complete weights |
| [schema exporter](../../../contracts/export_schema.py) | Generate one schema from canonical code; test rejects drift |
| [runtime](../../../scd_shared/runtime.py) | Safe structured errors/logs/request ID, alive vs dependency-ready |
| [gateway route](../../../services/gateway/src/main.py) | Validate both upstream responses; safe timeout/dependency errors |
| [profile routes](../../../services/profile/src/main.py) | Development guard, DB+Redis readiness and service layering |
| [profile repository](../../../services/profile/src/repository.py) | Session transaction, JSON payload, separate schema |
| [thin fixture](../../../services/verdict/src/thin.py) | Deterministic80-hour example; no LLM/real score/verdict engine |
| [UI](../../../services/ui/src/App.tsx) | Loading/error/fixture states; explicit development labels |
| [UI API](../../../services/ui/src/api.ts) | Runtime same-origin /api, timeout, response checks |
| [nginx config](../../../services/ui/nginx.conf) | Browser /api forwarded internally to gateway |
| [Compose](../../../docker-compose.yml) | Dependency readiness and separate migration job; disabled partner inventory |
| [K8s base](../../../k8s/base/kustomization.yaml) | Foundation -> migration -> application, PVC/probes/policies |
| [runbook](../../phase-1-runbook.md) | Human-only install/Git/image/cluster commands with expected evidence |

Function walkthroughs:

- **Model validators:** input JSON -> field bounds/enums and cross-field checks ->
  typed records or validation error. Unknown dimensions, negative/nonfinite values,
  bad IDs, missing weights and invalid totals are tested. This does not prove
  citation support or implement atomic budgets; those are later service behavior.
- **make_app/readiness:** input HTTP request, safe request ID or generated ID;
  time the handler, produce safe contract errors and JSON request summary. /health
  says process alive; /ready runs a bounded dependency probe, returns503 on false
  or failure. Tests prove missing dependencies do not pass readiness and sensitive
  exception text is not returned. No request bodies, keys or raw DSNs logged.
- **roundtrip:** validate ThinRequest -> save Profile via internal HTTP -> validate
  stored response -> call pure fixture endpoint -> validate ThinResult -> return.
  Timeout504, invalid/unavailable upstream503; offline mocked invalid response test.
  It is a dev-only route, not authenticated production workflow acceptance.
- **repository save/get:** typed Profile -> SQLAlchemy transaction -> persisted JSON
  keyed by development user_id/version. Another session reads it back. SQLite memory
  test passed; real Postgres persistence/restart remains human verification.
- **transport_fixture:** profile hours*weeks*team -> capacity + explicitly fixture
  INSUFFICIENT_EVIDENCE. Test80 hours and deterministic output/no invented scores.
  Full ordered gates/sensitivity/what-if wait for Phase3 approval.
- **render/build scripts:** human-selected real clean source SHA -> six scoped
  image builds, or isolated Kustomize overlay with SHA tags and unique migration
  name. They stop on failed native commands and never delete volumes/clusters.
  Secret prompting keeps credentials in memory. Syntax checks are not actual builds.

## 4. Concrete example through the components

Input: development profile phase1-demo, Python/React,10 hours/person/week,4 weeks,
2 people; idea coursework deadline planner. UI POST /api/dev/roundtrip; nginx
strips /api and forwards to gateway. Gateway validates Profile, sends it to
profile POST /dev/profiles; route delegates to service then repository/Postgres
scd_app.phase1_profiles. Gateway validates returned Profile, sends ThinRequest to
verdict POST /dev/verdict. Pure fixture computes10*4*2=80. UI displays:

```json
{"fixture":true,"phase":1,"available_hours":80,"verdict":"INSUFFICIENT_EVIDENCE","reason":"Phase 1 transport fixture: evidence and scoring are not connected."}
```

Actual response also includes schema_version/profile_id/request_id. This is a
representative fixture matching unit tests; live HTTP/Postgres round trip not yet
run. Changing hours should change capacity after real deployment. No source
retrieval/scorer/auth/model call occurs in this preview.

## 5. Commands/checks actually run and blockers

Human: venv/install/npm install, npm audit before/after; safe reports in evidence.
Assistant offline: pytest19 passed, UI3 passed, mypy31 files clean, ruff clean,
TypeScript/Vite build passed, local wheel built with --no-index/--no-deps/
--no-build-isolation; PowerShell/script/static checks recorded in local results.
Exact commands/counts and limitations: `docs/progress/phase-01-local-checks.json`.
One Starlette/httpx testclient deprecation warning remains; tests passed.

Pending human commands: build-images, Compose config/up/smoke/persistence/non-root,
then stop Compose, start policy-enforcing Minikube, load, render/dry-run, staged
apply/migration wait/rollouts/UI smoke/resources/ingress. Runbook gives exact scoped
commands and failure handling. No Docker/cluster/download/training command ran
by assistant. No Actions/Jenkins run or partner review fabricated.

## 6. Vocabulary and viva questions

**HTTP** is a request/response protocol. **Schema** is a message's rules.
**Image** is packaged software; **container** is a running instance.
**Liveness** asks whether a process is alive; **readiness** asks whether it can
serve now. **Migration** changes a database structure in a recorded order.
**PVC** keeps data independently of a pod. **Service DNS** gives a stable internal
address. **Ingress** is an external entry route. **Lockfile** records exact
dependencies. **Fixture** is clearly labelled development/test data.

1. Why /health can200 while /ready503? Process alive but a required dependency or
   implementation is missing. Restarting it is not always the solution.
2. Why a separate Dockerfile per service? Independent deployable modules are
   required; each packages shared contracts plus its own service.
3. Why doesn't the UI call localhost inside its image? Browser addresses differ
   across machines; same-origin /api goes through an internal runtime proxy.
4. Why is Compose insufficient? It is local development; final target is K8s.
5. Why the app migration before profile readiness? A live DB without the required
   table cannot serve persistence correctly; startup must not claim success.
6. Why INSUFFICIENT_EVIDENCE here? This is a transport fixture with no evidence or
   scorer. It demonstrates wiring without pretending the full judge exists.
7. Why not npm audit fix --force? We selected explicit corrected versions,
   regenerated the lock through human install, re-audited and tested compatibility.
8. Why no full-system green claim? Partner modules, actual image builds and live
   Compose/K8s round trips are still pending, regardless of offline test success.

## 7. 60-90 second spoken explanation and live sequence

“Phase one turns our architecture into separate service skeletons. I created the
UI, gateway, profile, verdict, orchestrator and ideation directories with their
own Dockerfiles and tests. They share one set of typed contracts, so invalid
messages are rejected consistently.

The small development path starts in the browser. It sends a sample profile
through the gateway to the profile service, which stores it in Postgres. The
gateway then calls a pure verdict fixture that calculates available hours and
returns an explicitly labelled insufficient-evidence result. It does not pretend
to retrieve evidence or score a real idea yet.

Health and readiness are different. An unfinished workflow can be alive but not
ready. I also prepared Compose and an early Kubernetes path with storage,
migrations, probes and restricted networking. Nineteen backend tests, three UI
tests, types and the UI build pass. We found and fixed dependency audit issues.
Actual image builds and live deployment checks still need human execution, so
I have recorded those as pending instead of calling the whole system complete.”

Live sequence AFTER actual deployment checks: show /health vs unfinished /ready;
open UI; explain development label; test10 hours ->80 capacity; change hours;
show request ID/log correlation and stored profile; restart profile/read before
posting again; show separate containers; show K8s migration completed and thin
podsReady. Until these run, demonstrate code/tests only, not imaginary screenshots.

## 8. Screenshots

No local Phase1 screenshot artifacts supplied yet. User showed npm install output
in chat; before/after audit JSON exists. Planned captures in evidence/README.md:
phase-01-offline-checks.png, owned-builds.png, compose-ui.png, compose-health.png,
k8s-thin.png, k8s-ui.png. Capture actual results when commands run, with sourceSHA.
Keep previous main protection/PR2/PR3/API/T4 screenshots locally as instructed.

## 9. Ownership, partner dependencies and AI use

Member1 owns all code delivered here and central platform scaffolding. Mahrukh
owns actual evidence/model/validator/critic/AgentOps modules, her Dockerfiles and
Actions. Disabled inventory entries are not her implementation. She will review
the contract changes/resources/API examples and supply runnable handoffs.

AI authored the scaffold and tests, diagnosed the path typo, schema/type/lint and
dependency findings; human ran installations/audits. Record human review/changes
in ai-usage-log.md; no signed contribution/review manufactured. Existing10 queries
remain unchanged and explicitly AI-assisted; this phase doesn't reclassify them.

Gate: Phase1 AWAITING_USER_VERIFICATION. Offline results pass; live thin Compose/
K8s and partner workflow/PR checks pending. Stop before Phase2 until user approval.

Compose follow-up: human ran startup/ps/smoke and browser test. Screenshots show
tag1686f82d4e50, migrationExited0, Postgres/Redis/profile/verdict/gateway healthy;
UI health still starting at that instant, but browser displayed actual fixture80
hours and request ID. This is now a verified real thin roundtrip, not merely an
offline mock. Safe metadata: docs/evidence/phase-01-compose.json. Persistence
after restart, all owned-image UIDs and K8s remain pending; no production verdict
or whole-stack acceptance claimed. Save both chat images locally as compose-ui/
compose-health screenshots in the evidence directory.

Persistence/non-root follow-up: human read phase1-demo before restart and again
after restarting profile with no intervening POST. Same saved values/version1
returned. Subsequent ps shows all thin containershealthy, migrationExited0. All
six image configurations inspected: UI101:101; gateway/profile/verdict/
orchestrator/ideation10001:10001. This verifies the Compose persistence and image
user checks, not full workflows/scans. Tested application tag1686f82d4e50; next
scope is a separate thin Minikube deployment after stopping Compose.

Kubernetes follow-up2026-12-04: scd nodeReady on1.37 with Calico, metrics-server
and nginx controller healthy. Docker reported8CPU/~7.6GiB available, so user
started the thin cluster at4CPU/6144MiB instead of the infeasible8192MiB initial
proposal. Human loaded images, rendered/dry-run validated, created Secret through
hidden prompts, then applied foundation -> waited -> migration -> waited -> app.
MigrationComplete1/1; six thin podsReady/no restarts; PostgresPVC2GiBound.
This verifies staged deployment and meaningful readiness. Initial HPA unknown
and ingressADDRESS blank remain open; UI/smoke and resource/route tests are next.
K8s metadata is in docs/evidence/phase-01-k8s.json; no assistant infra operation ran.

K8s browser/smoke follow-up: human port-forwarded svc/ui8080:80; real browser
button and smoke script both returned the explicit80-hour fixture. HPA reading
became8%/70% with1replica; kubectl top listed all six pods (185Mi total application
pod memory in that snapshot, excluding cluster/system services). These are live
thin observations, not full-workload resource tuning or a scale-out demonstration.
Ingress routing still needs its own check; direct UI forward does not prove it.

Ingress follow-up: human ran minikube tunnel forscd, then stopped the old direct
UI8080 forward. Smoke BaseUrlhttp://127.0.0.1 and browser at that address both
returned the development fixture80h. This verifies the real local ingress path
through nginx->UI->gateway, not merely a direct UI Service forward. Local Windows
tunnel must remain running for that access; no public-hosted endpoint claim.

Final persistence result: human read phase1-demo, restarted Postgres StatefulSet,
waited for its new pod, then reread before any new POST. Same version1 profile
returned; new podReady and same2GiPVC/volume Bound. The PVC kept database data
independently of the replaced pod. Owned Phase1 thin runtime checks now pass.
Partner CI/review/integration and local screenshot artifacts remain pending;
prepare the real Phase1 issue/PR rather than claim whole-phase/full-system green.
