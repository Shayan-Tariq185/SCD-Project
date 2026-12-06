# Phase1 human runbook

Current status: offline implementation checks pass; real Compose/K8s/PR pending.
All commands run in `Project\SCD-Project`. Run one at a time and stop on an error.
No human `if` command blocks per user preference; scripts contain their own
native exit checks. Assistant never executes Git, installs, Docker or kubectl.

## Installed dependencies and offline checks

Human already created .venv, installed requirements-dev.txt and npm dependencies.
The corrected path is `.\.venv\Scripts\python.exe`, not `..venv\Scripts\python.exe`.
Python3.12.10, Node26.13.1, patched Vite7.3.8/Vitest4.1.12 tested. Npm audit after
patch reports0 vulnerabilities; before report has4. No audit --force used.

Repeat only after changes/failure/new concern:

```powershell
.\.venv\Scripts\python.exe -m pytest tests services --ignore=services/ui -q
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m mypy
npm.cmd --prefix services/ui run test -- --run
npm.cmd --prefix services/ui run build
```

Expected actual baseline:19 backend tests and3 UI tests pass; lint/types/build
pass. A Starlette/httpx deprecation warning is recorded, not a failing test or
hidden warning. New tooling selection can address it separately after compatibility
checks; no runtime fallback/citation/training claim comes from these unit tests.
Full exact Python locks already generated from installed packages with the offline
script `scripts/lock-installed.py`. Linux image compatibility remains human-tested.

## Commit and prepare local settings (human only, guided in chat)

Before image build: review git status/diff, issue link and targeted changed paths;
commit on member-1, fetch/merge origin/dev with a clean worktree, and push. Do not
start another phase PR while a previous member-1 PR is open. Use merge commits.
Do not delete member-1. Keep main at the seed until release.

Copy `.env.example` to `.env` ONLY if .env does not exist; never overwrite it.
Enter two different passwords privately, at least12 chars, for POSTGRES_PASSWORD
and APP_DB_PASSWORD. Leave app/database names as scd_app/scd for this thin setup.
No hosted API key needed by these services. Do not share .env/config output.

After reviewed source is committed and worktree clean:

```powershell
$scdTag = git rev-parse --short=12 HEAD
$env:SCD_TAG = $scdTag
docker compose config --quiet
.\scripts\build-images.ps1 -Tag $scdTag
```

Expected: config validates silently, all6 owned images build, fail at first missing
lock/tag/package/image error. Script checks actual clean source SHA. Infrastructure
and image pulls/builds are human-authorized provisioning, not agent runtime egress.
No partner profiles built. Capture `phase-01-owned-builds.png` now with tag visible.
Do not claim build success until output exists. Run only this block after offline
checks/staging review, not the entire runbook without inspecting results.

## Thin Compose acceptance

```powershell
docker compose up -d ui
docker compose ps -a
.\scripts\smoke-thin.ps1
```

UI dependency graph starts Postgres/Redis, app migration, profile/verdict/gateway.
Expected: migration exits0, Postgres/Redis/profile/verdict/gateway/ui healthy.
Open http://localhost:8080, press Test the thin path.80-hour development fixture
and request ID appear, explicitly INSUFFICIENT_EVIDENCE. Change weekly hours and
repeat. This is one actual UI->gateway->profileDB->verdict path, not scoring.
Capture `phase-01-compose-ui.png` and `phase-01-compose-health.png` now.

Verify persisted payload using the profile service from its own image:

```powershell
docker compose exec profile python -c "from services.profile.src.repository import database_engine,ProfileRepository; print(ProfileRepository(database_engine()).get('phase1-demo').model_dump_json())"
docker compose restart profile
docker compose exec profile python -c "from services.profile.src.repository import database_engine,ProfileRepository; print(ProfileRepository(database_engine()).get('phase1-demo').model_dump_json())"
.\scripts\smoke-thin.ps1
```

The post-restart GET must be tested BEFORE another POST overwrites the record:
rerun the profile GET command after restart, then run smoke. Capture stored profile
before/after restart if documenting persistence. Do not include DB passwords.

Check non-root custom images with `docker image inspect scd/ui:$scdTag --format
'{{.Config.User}}'` and equivalent for all5 backend images; expected101:101 /10001:10001.
Partner images absent is not a passing full build. Stop Compose before Minikube:

```powershell
docker compose stop
```

Never use down -v or delete volumes to fix startup/password problems silently.

## Thin Kubernetes acceptance (after images and Compose pass)

Initial4 CPU/8192MB allocation is a proposal within the observed8 logical CPU/16GB;
ensure free headroom first. Use existing scd profile only after inspecting it.
Keep other WSL/Minikube projects untouched. Never delete or reuse another project
cluster accidentally. All commands explicitly target context/profile scd.

```powershell
minikube start -p scd --driver=docker --cni=calico --cpus=4 --memory=8192
minikube -p scd addons enable metrics-server
minikube -p scd addons enable ingress
kubectl --context scd get nodes
kubectl --context scd get pods -A
.\scripts\load-images.ps1 -Tag $scdTag
kubectl --context scd apply -f k8s/namespace.yaml
.\scripts\create-local-secrets.ps1
.\scripts\render-k8s.ps1 -Tag $scdTag -Registry local
kubectl --context scd apply -f artifacts/k8s-rendered.yaml --dry-run=server
```

Expected: nodeReady, Calico healthy, all4 thin images plus upstream infra loaded,
new Secret created privately (existing Secret stops instead of overwriting),
rendered SHA tags/no placeholder/Secret values, server validation passes. If Docker
does not have upstream pgvector/Redis locally, pull those two exact tags before
load (human-run); Compose normally already fetched them. Capture startup errors.
No assistant cluster command has run; YAML text is not deployment proof.

Bootstrap in stages so migration cannot race an initializing database:

```powershell
kubectl --context scd apply -f artifacts/k8s-rendered.yaml -l scd.stage=foundation
kubectl --context scd -n idea-validator rollout status statefulset/postgres --timeout=180s
kubectl --context scd -n idea-validator rollout status deployment/redis --timeout=180s
kubectl --context scd apply -f artifacts/k8s-rendered.yaml -l scd.stage=migration
$scdMigrationJob = Get-Content artifacts/migration-job.txt
kubectl --context scd -n idea-validator wait --for=condition=complete "job/$scdMigrationJob" --timeout=120s
kubectl --context scd apply -f artifacts/k8s-rendered.yaml -l scd.stage=application
.\scripts\wait-rollouts.ps1
kubectl --context scd -n idea-validator get pods,jobs,svc,ingress,hpa,pvc
kubectl --context scd -n idea-validator top pods
```

Expected: unique migrationJob completes before profile/gateway/UI launch. All thin
unitsReady; HPA metrics visible (unknown is pending, not pass). Resource numbers
are initial estimates, replace with measurements later. No M5/scorer/scouts/full
workflow deployment claimed. Capture `phase-01-k8s-thin.png` / resource output.
In a separate terminal keep open:

```powershell
kubectl --context scd -n idea-validator port-forward svc/ui 8080:80
```

Open localhost:8080 again, use button and run smoke from another terminal. Capture
`phase-01-k8s-ui.png`. Test ingress separately with actual Windows/Docker routing;
port-forward alone is not ingress proof. Network policies are defaults for thin
flows, not full M5 egress proof (Phase5).

## Phase1 gate

Mahrukh supplies actual Actions jobs/images/handoff when ready. Main gets real
required check names; dev stays unprotected per user. Partner review and merged
contract/scaffold PR evidence pending. Record every real output/screenshot/runSHA
in phase01 checklist; fix current-phase failures. No Phase2 without new approval.
