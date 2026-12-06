# Phase 03 human checks

Use SCD-Project in PowerShell. Run one command at a time; stop on first error.
Assistant writes/tests offline only. No new packages, secrets, database tables,
model calls or ingestion required. Screenshots can stay in your separate local
folder until project completion, as agreed. Keep source SHA and useful captions.

## 1. Final Linux checker and commit

The first human Linux check found6 typing issues, then passed49files after fixes.
Final source adds model-manifest validation; rebuild this source snapshot for the
final check. No Windows security changes are needed.

```powershell
Set-Location 'C:\Users\PC\Desktop\5th Semester\Software Construction and Development\Project\SCD-Project'
docker build -f infra/typecheck/Dockerfile -t scd/typecheck:phase3 .
docker run --rm --network none --read-only --tmpfs /tmp scd/typecheck:phase3
git status --short
git add -- contracts services/verdict eval tests/unit/test_verdict_calibration.py pyproject.toml infra/typecheck/Dockerfile docker-compose.yml k8s/base scripts/smoke-verdict.ps1 docs README.md
git diff --cached --check
git commit -m "feat(verdict): implement deterministic engine and calibration tools"
git push origin member-1
$scdTag = git rev-parse --short=12 HEAD
$env:SCD_TAG = $scdTag
```

No Phase4 on this commit. The ten search queries are unchanged. Keep main
protected, dev intentionally unprotected, partner review pending per agreement.

## 2. Compose internal HTTP smoke

Stop Minikube first if it is still running, to free memory while testing Compose.
This preserves the cluster and its PVC. Open Docker Desktop if needed.

```powershell
minikube stop -p scd
.\scripts\build-images.ps1 -Tag $scdTag
docker compose config --quiet
docker compose up -d ui
docker compose ps -a
.\scripts\smoke-verdict.ps1 -Target compose
```

Expected: actual POST /verdict gives GO70.5/BORDERLINE,14 scenarios, weight example
69.8667, improved total73.5, thin input abstains, /whatif finds a bounded proposal;
stale configuration409 and invalid body422. Script writes safe
docs/evidence/phase-03-verdict-compose.json. It calls only the container's localhost
HTTP API with explicit synthetic evidence; no model/network provider calls.

The UI is still the Phase2 accounts/drafts/examples screen. Full Discover/Validate
workflow wiring is Phase4. Do not expose an arbitrary score-submit route as the
completed validation product. M11 is internal and normally called by M3.

Capture the terminal result as phase-03-verdict-compose.png in your chosen folder.
Image tag here is the new committed source SHA, not a prior Phase2 tag.

## 3. Kubernetes configuration/engine check

Keep the SAME application image tag when committing evidence-only docs, because
render requires a clean tree. Do not reset $scdTag to an unrelated docs-only HEAD.

```powershell
git add -- docs
git diff --cached --check
git commit -m "docs(phase3): record Compose engine verification"
git push origin member-1
docker compose stop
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
kubectl --context scd -n idea-validator get configmap verdict-rules
kubectl --context scd -n idea-validator get pods,pvc
.\scripts\smoke-verdict.ps1 -Target k8s
```

No new migration revision was added; the existing owned migration job should
complete idempotently. Existing app-secrets/PVC are reused, never deleted.
ConfigMap verdict-rules contains versioned defaults and is mounted read-only into
verdict. The script tests HTTP inside that actual pod, not an in-process mock.
This phase's smoke does not require a minikube tunnel or browser round trip.
Previous Phase2 already tested the browser ingress path; Phase4 proves real UI
workflow calls to this engine with actual evidence.

Result: docs/evidence/phase-03-verdict-k8s.json. Keep screenshots of the ConfigMap,
Ready rollout and synthetic engine HTTP result. Do not call them real evaluation
results. If rules are later changed, increment versions, update both canonical
JSON copies and restart verdict after applying to establish a known snapshot.

## 4. Calibration and gate

eval/verdict/README.md explains future human labels, proposed grid, baseline,
tuning and untouched holdout. No genuine labelled dataset/results exist yet;
do not run the normal evaluation against copied synthetic examples or claim
before/after accuracy. The explicit fixture-only test result is not calibration.

After actual checks pass, create a Phase3 issue/PR into dev, linking results and
the demo/handoff. Record partner acknowledgement as pending until received.
No Phase4 work until a fresh explicit user transition approval.
