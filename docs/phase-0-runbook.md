# Phase 0 human-run commands

Current user override (2026-12-03): protect MAIN ONLY; leave dev unprotected.
This supersedes earlier master-guide instructions about protecting dev. Continue
member-to-dev PRs and partner reviews as a team process; they are not enforced
on dev. No dev protection screenshot is requested. Main actual CI checks wait
for Phase1 workflow jobs. User also requests no `if` commands in step-by-step
chat instructions: run one command at a time and stop on errors.

Status: AWAITING_USER_VERIFICATION. Run one command at a time in PowerShell.
Stop at the first failure, send its short sanitized output, and fix it before
continuing. Commands here have NOT been executed by the assistant. No Phase 1
installation of project dependencies, Docker startup, cluster creation or training
is requested yet. The master guide's Execution permissions require the humans
to run Git/GitHub, installs and hosted/API/GPU checks.

## 1. Tools on BOTH laptops

Working directory: the folder containing the master guide. Run each check below
individually, including its exit guard. Expected: a version; Docker must show both
client and working Linux server, Compose v2. Screenshot a readable sanitized
version summary as `docs/evidence/phase-00-m1-tools.png` and Mahrukh's equivalent.
Next: enter actual versions, hardware and free disk in `environment.md`.

```powershell
git --version
if ($LASTEXITCODE -ne 0) { throw 'Git check failed' }
gh --version
if ($LASTEXITCODE -ne 0) { throw 'GitHub CLI check failed' }
py -3.12 --version
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 check failed' }
node --version
if ($LASTEXITCODE -ne 0) { throw 'Node check failed' }
npm.cmd --version
if ($LASTEXITCODE -ne 0) { throw 'npm check failed' }
docker version
if ($LASTEXITCODE -ne 0) { throw 'Docker client/server check failed' }
docker compose version
if ($LASTEXITCODE -ne 0) { throw 'Compose check failed' }
kubectl version --client
if ($LASTEXITCODE -ne 0) { throw 'kubectl check failed' }
minikube version
if ($LASTEXITCODE -ne 0) { throw 'Minikube check failed' }
Get-CimInstance Win32_ComputerSystem | Select-Object NumberOfLogicalProcessors, TotalPhysicalMemory
Get-PSDrive -PSProvider FileSystem | Select-Object Name, Used, Free
```

If an executable is missing, use the official installer. Optional winget route:
choose ONLY the missing package, run `winget search --id $scdPackage --exact`,
check the result then `winget install --id $scdPackage --exact`, checking
`$LASTEXITCODE` after each. Set `$scdPackage` to one of the master guide's IDs:
`Git.Git`, `GitHub.cli`, `Python.Python.3.12`, `OpenJS.NodeJS.LTS`,
`Docker.DockerDesktop`, `Kubernetes.kubectl`, `Kubernetes.minikube`.
Search confirms current IDs before installation. Open a fresh PowerShell afterward.
Do not change global execution policy. Use Docker Linux containers/WSL2, leave
Docker Desktop's separate Kubernetes disabled. Record actual supported Node LTS;
exact dependency versions wait for Phase 1 smoke checks.

## 2. Inspect remote before choosing bootstrap

Working directory: current planning folder. This folder has no `.git`; do not try
to commit here. Authenticate privately, inspect remote/visibility and list refs:

```powershell
gh auth login
if ($LASTEXITCODE -ne 0) { throw 'Authentication failed' }
gh repo view Shayan-Tariq185/SCD-Project --json nameWithOwner,visibility,url
if ($LASTEXITCODE -ne 0) { throw 'Repository access failed' }
git ls-remote https://github.com/Shayan-Tariq185/SCD-Project.git
if ($LASTEXITCODE -ne 0) { throw 'Remote inspection failed' }
```

Expected: accessible repository and no refs if truly empty. If ANY refs exist,
stop and send the branch names; preserve existing work and adapt. No screenshot
of authentication/token prompts. Save repository URL/visibility and sanitized ref
result as `docs/evidence/phase-00-repository.txt`.

Only if empty, clone into a new child directory to preserve the current files:

```powershell
if (Test-Path -LiteralPath .\SCD-Project) { throw 'Destination exists; inspect before cloning' }
git clone https://github.com/Shayan-Tariq185/SCD-Project.git SCD-Project
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
Copy-Item -LiteralPath README.md,.gitignore -Destination .\SCD-Project -ErrorAction Stop
Set-Location .\SCD-Project
git status
if ($LASTEXITCODE -ne 0) { throw 'Worktree check failed' }
```

From here, **repository root means this cloned SCD-Project folder**. Configure your
own real identity (replace the two human values, not Mahrukh's identity):

```powershell
git config user.name 'YOUR_REAL_NAME'
if ($LASTEXITCODE -ne 0) { throw 'Name setup failed' }
git config user.email 'YOUR_GITHUB_ASSOCIATED_EMAIL'
if ($LASTEXITCODE -ne 0) { throw 'Email setup failed' }
git switch --orphan main
if ($LASTEXITCODE -ne 0) { throw 'Empty-main setup failed; inspect, never reset' }
git add -- README.md .gitignore
if ($LASTEXITCODE -ne 0) { throw 'Seed staging failed' }
git diff --cached
if ($LASTEXITCODE -ne 0) { throw 'Seed diff failed' }
```

Inspect: ONLY README and ignore, no implementation/secrets. Then:

```powershell
git commit -m 'chore(repo): bootstrap project'
if ($LASTEXITCODE -ne 0) { throw 'Seed commit failed' }
git push -u origin main
if ($LASTEXITCODE -ne 0) { throw 'Main seed push failed' }
git switch -c dev
if ($LASTEXITCODE -ne 0) { throw 'Initial dev creation failed' }
git push -u origin dev
if ($LASTEXITCODE -ne 0) { throw 'Initial dev push failed' }
git switch -c member-1
if ($LASTEXITCODE -ne 0) { throw 'Member branch creation failed' }
git push -u origin member-1
if ($LASTEXITCODE -ne 0) { throw 'Member branch push failed' }
```

Expected: main/dev have only seed; member-1 initially matches. Next verify access
and protect main as soon as created (use UI between commands). Leave dev unprotected per user override.
Invite Mahrukh through Settings -> Collaborators using her confirmed username;
she accepts. Never make a private repository public automatically. Check whether
current plan/visibility supports enforceable protection; unsupported protection is
a blocker to resolve honestly with the team/teacher.

## 3. GitHub settings and Mahrukh branch

Human UI: protect main only (dev remains unprotected by user decision): PR only, one partner approval, block force
pushes/deletion, require status checks. Disable automatic merged-branch deletion;
keep merge commits enabled. Final required-check names cannot be selected yet:
Mahrukh supplies real Actions jobs in Phase 1, then select actual checks on main
and capture final E01. Current settings are provisional setup evidence.
Capture `E01-main-provisional.png` now, with captions
and timestamps, and mark them provisional in the evidence ledger.

Mahrukh runs on HER laptop after cloning, from her repository root:

```powershell
git fetch origin
if ($LASTEXITCODE -ne 0) { throw 'Fetch failed' }
git switch -c member-2 origin/dev
if ($LASTEXITCODE -ne 0) { throw 'Branch creation failed; inspect if already exists' }
git push -u origin member-2
if ($LASTEXITCODE -ne 0) { throw 'Member 2 push failed' }
```

Expected: four persistent branches, both humans can access the repo. No invented
partner review. Branch/settings screenshots must not contain private credentials.

## 4. Bring this planning work onto member-1

From cloned repository root, verify `git branch --show-current` is member-1 and
`git status --short` has no unexpected work (check exit code after each). Only
then copy the prepared files from the parent folder; no `.git`, `tmp`, secrets or
weights are copied:

```powershell
Copy-Item -LiteralPath ..\docs,..\contracts,..\.github,..\scripts,..\reference -Destination . -Recurse -ErrorAction Stop
Copy-Item -LiteralPath ..\SCD_Member_1_Master_Guide.md -Destination . -ErrorAction Stop
git diff --check
if ($LASTEXITCODE -ne 0) { throw 'Whitespace check failed' }
git status --short
if ($LASTEXITCODE -ne 0) { throw 'Status failed' }
```

If any destination already contains work, stop instead of overwriting it.
Expected: Phase 0 files only, no service implementation. Next create one task
issue and use its REAL number in a PR body (no literal placeholder in submitted PR).

```powershell
gh issue create --title 'M1: agree Phase 0 architecture and contracts' --body 'Review Phase 0 architecture, ownership, schema draft, access blockers and evidence checklist. Acceptance: docs/progress/member-1-phase-00-checklist.md.'
if ($LASTEXITCODE -ne 0) { throw 'Issue creation failed' }
```

After recording real results and reviewing the diff, stage these targeted paths:

```powershell
git add -- docs contracts .github/ISSUE_TEMPLATE/task.md .github/PULL_REQUEST_TEMPLATE.md scripts/preflight-hosted.ps1 reference SCD_Member_1_Master_Guide.md
if ($LASTEXITCODE -ne 0) { throw 'Phase 0 staging failed' }
git diff --cached
if ($LASTEXITCODE -ne 0) { throw 'Staged diff failed' }
git commit -m 'docs(phase0): define architecture and shared contract draft'
if ($LASTEXITCODE -ne 0) { throw 'Commit failed' }
git push origin member-1
if ($LASTEXITCODE -ne 0) { throw 'Push failed' }
```

Create the PR in GitHub UI: base dev, head member-1, link the real issue, use the
template, list actual checks and unresolved preflights. Mahrukh reviews content
and returns her explicit contract acknowledgment. No fabricated required-check
success before workflows exist. Merge only with enforceable required protections,
real partner approval and checks available for this stage; record bootstrap
limitations. Keep member branches. Main receives no Phase 0 implementation PR.

## 5. Hosted access and GPU: Mahrukh leads, both track results

Working directory: repository root. First inspect official pricing and account
limits using `environment.md` links. Confirm a model has free input/output quota
in this project, with billing disabled. Set HOSTED_MODEL_ID to that verified ID,
not a guessed identifier. Human-only provisioning probe:

```powershell
.\scripts\preflight-hosted.ps1
```

Script prompts for model and key privately; it makes exactly one bounded request,
no retries, no tools/search, and prints only safe metadata. It was syntax checked
offline, NOT API tested. A policy block is a failure to report; do not disable
global policy. Success should show model, status, token counts and elapsed time;
it is NOT training or final hosted comparison. Save only this sanitized summary to
`docs/evidence/phase-00-hosted.json`, model-specific free RPM/TPM/RPD and screenshot
`phase-00-hosted.png`. Do not save keys, raw errors or headers. Next repeat via M5
after that service exists. If access fails, record the blocker; do not pay.

Colab: open a new notebook manually, select a free GPU runtime, then run this
separate **Linux/Colab cell**, not PowerShell:

```python
!nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
```

Expected: assigned GPU type/memory. Capture `phase-00-gpu.png`, record timestamp,
free runtime and GPU in environment ledger. This proves allocation only, not
training. If unavailable try permitted free Kaggle; record failure if neither
works. Actual training/package installs wait for Mahrukh's approved notebook.

## 6. Real sample cards and human labels

Mahrukh supplies a small permitted real sample from each proposed source with
IDs, URLs, public text, record type, timestamp and attribution. Assistant performs
no ingestion/download. Each human inspects these actual cards then writes at
least 10 retrieval queries with expected relevant card IDs in the worksheet.
Without cards, this is explicitly pending; AI-generated queries cannot be called
human-written. Later after indexing, preserve ID/snapshot links.

Agree independent verdict labels on a separate proposed 24+ idea set split into
tuning/untouched holdout, plus >=60 hand-checked scorer evaluation rows (>=30 per
human). Scorer train remains >=300 AFTER split; no calibration ideas enter it.
Use `docs/human-labeling-plan.md`. Real labels/signatures are not a Phase 0 AI task.

## 7. Return evidence and remain at the gate

Send short tool/version outputs (or first failure), repository/branch/PR URL,
protection screenshots, Mahrukh's contract acknowledgment and sanitized hosted/GPU
results. Put artifacts at the ledger paths so the assistant can inspect contents.
No secrets/large logs. The assistant updates actual evidence/status, then requests
the exact transition: `Approve phase 0. Proceed to phase 1.`
Approval must not be used to disguise missing Phase 0 verification.

