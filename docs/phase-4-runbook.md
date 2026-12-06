# Phase4 human runbook

All commands here are HUMAN-RUN. Run one at a time and stop at the first error.
Do not paste credentials or raw cookies. Use the child SCD-Project repository.
This runbook verifies owned synthetic workflow replay, not real model acceptance.
The assistant has already run bounded offline checks;107backend/19UI tests, lint,
UI build and human Linux mypy56 passed. No new installs are required.

## 1. Review and commit the source

In an ordinary PowerShell terminal:

```powershell
Set-Location 'C:\Users\PC\Desktop\5th Semester\Software Construction and Development\Project\SCD-Project'
```

```powershell
git branch --show-current
```

Expected member-1. Stop if a different branch is shown.

```powershell
git status --short
```

```powershell
git diff --check
```

Review changed files before staging; stop for unexpected partner/user files.
No changes belong in the parent accidentally initialized Git repository.

```powershell
git add -- contracts scd_shared services/orchestrator services/ideation services/gateway/src/main.py services/profile/migrations/versions/0003_workflows.py services/ui/src services/ui/nginx.conf docker-compose.yml config/images.json k8s/base scripts/render-k8s.ps1 scripts/wait-rollouts.ps1 scripts/smoke-workflows.ps1 docs README.md
```

```powershell
git diff --cached --check
```

```powershell
git --no-pager diff --cached --stat
```

```powershell
git commit -m "feat(workflows): add persisted orchestration and bounded debate"
```

PR9 was merged in the supplied screenshot; a subsequent local branch-sync output
has not yet been supplied. After the Phase4 source is safely committed:

```powershell
git fetch origin
```

```powershell
git merge --no-edit origin/dev
```

Stop on conflicts; do not force, reset or overwrite Mahrukh's work. If merging
changes application code, rerun the relevant checks before building.

```powershell
git push origin member-1
```

```powershell
$scdTag = git rev-parse --short=12 HEAD
```

Use this committed source tag throughout this runtime checkpoint. Do not replace
it with a later evidence-only documentation commit when referring to those images.

## 2. Build and apply the owned app migration in Compose

Open Docker Desktop and wait for its engine. Keep existing private .env passwords.
Do not overwrite .env or reset PostgreSQL volumes.

```powershell
$env:SCD_TAG = $scdTag
```

```powershell
.\scripts\build-images.ps1 -Tag $scdTag
```

```powershell
docker compose config --quiet
```

```powershell
docker compose up -d postgres redis
```

```powershell
docker compose run --rm migrate-app
```

This is a real persistent migration through app revision0003_workflows. It adds
the five wf_* tables; it must not alter partner knowledge/trace indexes.

```powershell
docker compose up -d ui
```

The dependency graph now starts profile, verdict, ideation and orchestrator too.

```powershell
docker compose ps -a
```

Expect owned services healthy and the migration job Exited(0). If one is still
starting, wait briefly and repeat the status command; stop on unhealthy/error.

## 3. Real-container workflow smoke and restart

In terminal A (the ordinary project PowerShell):

```powershell
.\scripts\smoke-workflows.ps1 -Target compose -PauseForRestart
```

The script creates local test accounts without printing passwords/cookies/CSRF.
When it pauses at CLARIFYING, leave it open. In terminal B, cd to the same child
repository and run:

```powershell
docker compose restart orchestrator
```

```powershell
docker compose ps -a
```

Once orchestrator is healthy, return to terminal A and press Enter. Expect PASS,
mode=replay, model_calls=0, persisted clarification, one-time approval resume,
zero-spend decline and rescored idea version2. The script writes
docs/evidence/phase-04-workflow-compose.json only after successful assertions.
Send the safe summary or the first error. It does not prove live model accuracy.

## 4. Browser walkthrough

Open http://localhost:8080. Create a separate normal demo account or use your
existing Compose account. Script-generated accounts are not meant for manual login.
Save profile: Python,React / Education /10hours /4weeks /2people /Laptop /Portfolio.

In Validate: title "Coursework Deadline Planner"; description "A web app for
students to enter assignment titles and deadlines manually, mark completion and
view upcoming deadlines. Exclude notifications, calendar integration and AI."
Save a draft if wanted, then use **Run the workflow**. Start with request cap0,
leave First users empty. Answer "University students" when asked. Show approval
before dispatch, activity, labelled synthetic card/evidence and budgets. Approve
each needed allowance; a separate cap0run can demonstrate decline.

For applied what-if: enter "Limit the MVP to manual deadline entry and completion
status; remove priorities, weekly plans and notifications." Use Apply revised
scope and rescore. Verify newversion2 and unchanged old history. On a completed
validation, enter a concrete objection and use Challenge; replay's critic has no
supported objections, so no invented penalty is applied. Supported/unsupported
critic logic has offline tests; actual evidence-supported criticism awaits M12.
History has six-dimension comparison between completed runs. Discovery uses the
same title/search-area input, generates cited replay proposals and ranks M11 results.

Save screenshots in your existing separate local folder. Suggested names:
phase04-replay-clarification.png, phase04-replay-approval.png,
phase04-replay-card.png, phase04-replay-version2.png, phase04-replay-comparison.png.
Copy later as agreed. These are development evidence; E13-E17 **real** acceptance
screenshots must later come from actual source/model integration.

## 5. Kubernetes checkpoint after Compose passes

Record the successful raw Compose summary before the renderer's clean-tree check:

```powershell
git add -- docs/evidence/phase-04-workflow-compose.json
```

```powershell
git diff --cached --check
```

```powershell
git commit -m "docs(phase4): record Compose workflow verification"
```

```powershell
git push origin member-1
```

Keep $scdTag at the already-built application source SHA.

Stop Compose to free memory, preserving its volumes:

```powershell
docker compose stop
```

```powershell
minikube start -p scd
```

```powershell
.\scripts\load-images.ps1 -Tag $scdTag
```

```powershell
.\scripts\render-k8s.ps1 -Tag $scdTag -Registry local
```

Rendering requires a clean worktree. A newly generated smoke JSON is expected;
review and commit evidence first, keep $scdTag unchanged for the built source.

```powershell
kubectl --context scd apply -f artifacts/k8s-rendered.yaml --dry-run=server
```

```powershell
kubectl --context scd apply -f artifacts/k8s-rendered.yaml -l scd.stage=foundation
```

```powershell
kubectl --context scd -n idea-validator rollout status statefulset/postgres --timeout=180s
```

```powershell
kubectl --context scd apply -f artifacts/k8s-rendered.yaml -l scd.stage=migration
```

```powershell
$scdMigration = (Get-Content artifacts/migration-job.txt).Trim()
```

```powershell
kubectl --context scd -n idea-validator wait --for=condition=complete job/$scdMigration --timeout=180s
```

```powershell
kubectl --context scd apply -f artifacts/k8s-rendered.yaml -l scd.stage=application
```

```powershell
.\scripts\wait-rollouts.ps1
```

```powershell
kubectl --context scd -n idea-validator get pods,pvc
```

In a dedicated terminal C:

```powershell
minikube -p scd tunnel
```

Leave C running. In terminal A:

```powershell
.\scripts\smoke-workflows.ps1 -BaseUrl http://127.0.0.1 -Target k8s -PauseForRestart
```

At its pause, terminal B runs:

```powershell
kubectl --context scd -n idea-validator rollout restart deployment/orchestrator
```

```powershell
kubectl --context scd -n idea-validator rollout status deployment/orchestrator --timeout=180s
```

Return to A, press Enter after readiness. Expect the same replay checks with
separate Kubernetes storage/test accounts. Evidence filename ends workflow-k8s.json.
Browse http://127.0.0.1 and confirm progress, approval and revision behavior.
The Compose account is in a different database; do not assume it exists in K8s.
Stop the tunnel with Ctrl+C when finished. No cluster deletion/volume reset needed.

## 6. Phase issue/PR and gate

Human creates a GitHub issue on the repository website:
Title: M1: persisted workflows, budgets and bounded ideation
Body: Deliver M3/M8, owned migration/API/UI/deployment integration; track actual
Compose/Kubernetes replay verification, live partner protocol/model/trace checks
and agreed deferred review. Include this runbook and Phase4 handoff/demo links.

Create member-1 -> dev PR after source/evidence commits:
Title: feat(workflows): add persisted orchestration and bounded debate
Body should list actual checks from phase-04-local-checks.json and the human
runtime outputs received. Link the new issue with Refs, not a fabricated number.
Name replay status explicitly and keep live model/artifact, M5, M13 and review
gaps open. No CI green check or partner approval is invented. Main stays protected;
dev stays intentionally unprotected. Intermediate merge/review timing follows the
existing agreement. Do not mark the entire Phase4/live acceptance complete until
the real integration is observed. Phase5 requires a new explicit user approval.
