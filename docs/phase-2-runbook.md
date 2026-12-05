# Phase 2 human verification

Run in PowerShell, one command at a time. Stop at the first error and send it.
Assistant has run offline checks only. No new installs are needed for this phase.
Do not reuse the old Phase 1 image tag for new source. Do not delete volumes,
recreate Secrets or print .env/passwords/cookies. Keep main protected and dev
intentionally unprotected per the user's decision.

## 1. Check source and the blocked type check

```powershell
Set-Location 'C:\Users\PC\Desktop\5th Semester\Software Construction and Development\Project\SCD-Project'
git status --short
.\.venv\Scripts\python.exe -m mypy
```

The assistant's mypy run was blocked by Windows Application Control importing a
compiled mypy file. It is not a passing check. Send output; do not disable Windows
security or reinstall packages to bypass it. Other offline checks are recorded in
docs/progress/phase-02-local-checks.json. Resolve/type-check this before calling the
phase fully verified, or explicitly record a gate exception.

Review the diff, then stage only this phase's paths:

```powershell
git diff --stat
git add -- contracts scd_shared services docker-compose.yml k8s/base scripts/smoke-accounts.ps1 docs README.md .env.example
git diff --cached --check
git commit -m "feat(accounts): add owned persistence and phase 2 workspace"
git push origin member-1
$scdTag = git rev-parse --short=12 HEAD
$env:SCD_TAG = $scdTag
```

## 2. Real Compose migration and accounts

Open Docker Desktop. Existing private .env from Phase 1 is reused. Cookie config
is explicitly loopback HTTP; no remote deployment acceptance is implied.

```powershell
.\scripts\build-images.ps1 -Tag $scdTag
docker compose config --quiet
docker compose up -d postgres redis
docker compose run --rm migrate-app
docker compose up -d ui
docker compose ps -a
.\scripts\smoke-accounts.ps1 -PauseForRestart
```

Script creates two throwaway test accounts with generated credentials held only
in process memory. It checks auth, CSRF, stale profile versions, cross-user read/
write denial, saved runs/conversations and logout. It never calls a hosted model.
It pauses before the second read. Leave it running, open a SECOND terminal and run:

```powershell
Set-Location 'C:\Users\PC\Desktop\5th Semester\Software Construction and Development\Project\SCD-Project'
docker compose restart profile
docker compose ps -a
```

When profile is healthy, return to the FIRST terminal and press Enter. Do not
save any profile in between. Expected output is PASS with profile version 2,
profile_and_conversation_after_restart PASS. Actual safe output is saved by the
script to docs/evidence/phase-02-http.json. Without the pause option restart is
NOT_RUN. Script completion alone cannot prove that a human performed the restart;
retain the restart terminal screenshot too. Record failures rather than editing
the evidence JSON. Failed runs do not overwrite a success artifact; check its
timestamp before using it as evidence for a new run.

If localhost:8080 is still occupied by an old port-forward, stop that old forward
with Ctrl+C. Keep a Minikube tunnel separate from an interactive command terminal.

## 3. Actual browser E12

Open http://localhost:8080. Create YOUR demo account with a unique password kept
private. Save a profile. Refresh; verify the saved values/version. Sign out and
back in; verify they remain. Edit hours, save and verify the version increments.
In Validate save an idea, change the scope and save version 2. History should
show both snapshots. Save a pending run, open History conversation and add a reply.
Reload to verify the reply. No agent is running; this is durable pending work.

Save readable images locally (no passwords, cookies or developer-tool headers):

- docs/evidence/phase-02-profile-relogin.png — E12 real saved profile/version.
- docs/evidence/phase-02-http.png — safe smoke summary.
- docs/evidence/phase-02-profile-restart.png — actual restart and healthy status.
- docs/evidence/phase-02-ui-examples.png — development examples, not final E13–E17.

Explore screen examples to inspect all four verdict labels, both stability
labels, source links, comparison, approval/decline, challenge and what-if states.
These invented values must remain development notes, not scored evaluations.
Real approval production/budget execution waits for M3; offline seeded ownership
tests cover the persistence boundary without inventing a running agent.

## 4. Kubernetes update (after Compose succeeds)

Use the same new source tag. Keep existing namespace, app-secrets and PVC. No
Secret recreation is required. Stop on any migration/rollout error.

```powershell
minikube start -p scd
.\scripts\load-images.ps1 -Tag $scdTag
.\scripts\render-k8s.ps1 -Tag $scdTag -Registry local
kubectl --context scd apply -f artifacts/k8s-rendered.yaml --dry-run=server
kubectl --context scd apply -f artifacts/k8s-rendered.yaml -l scd.stage=foundation
kubectl --context scd apply -f artifacts/k8s-rendered.yaml -l scd.stage=migration
$scdMigration = (Get-Content artifacts/migration-job.txt).Trim()
kubectl --context scd -n idea-validator wait --for=condition=complete job/$scdMigration --timeout=180s
kubectl --context scd apply -f artifacts/k8s-rendered.yaml -l scd.stage=application
.\scripts\wait-rollouts.ps1
```

Keep the tree clean for render; recording new evidence creates changes. Commit
reviewed evidence before rendering, without changing the source image tag unless
application source changed. In a dedicated terminal run:

```powershell
minikube -p scd tunnel
```

In a free terminal use the ingress URL, which is already allowed in PUBLIC_ORIGINS:

```powershell
.\scripts\smoke-accounts.ps1 -BaseUrl http://127.0.0.1 -PauseForRestart
```

At its pause, use another terminal:

```powershell
kubectl --context scd -n idea-validator rollout restart deployment/profile
kubectl --context scd -n idea-validator rollout status deployment/profile --timeout=180s
```

Then press Enter in the smoke terminal. Save the Compose evidence separately
before a Kubernetes run overwrites phase-02-http.json; use filenames containing
compose/k8s and record the image SHA/run in the manifest. Open http://127.0.0.1
for the same real account/profile check (this is a separate database from Compose).

## 5. Handoff and stop

Create a Phase 2 issue and member-1 -> dev PR after real outputs are reviewed.
Include additive API/schema changes and ask Mahrukh to acknowledge run-table versus
trace-index ownership. Keep the existing ten query strings unchanged. Actual
partner CI/review remains tracked; merging does not itself prove either.
Do not begin Phase 3 until the user explicitly approves that transition.
