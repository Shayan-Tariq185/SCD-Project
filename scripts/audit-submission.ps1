$ErrorActionPreference = "Stop"

$required = @(
    "README.md",
    ".github/workflows/ci.yml",
    "contracts/models.py",
    "contracts/workflows.py",
    "data/README.md",
    "rubrics/v1/demand_pain.json",
    "rubrics/v1/competition.json",
    "rubrics/v1/differentiation.json",
    "rubrics/v1/feasibility.json",
    "rubrics/v1/risk.json",
    "rubrics/v1/learning.json",
    "jobs/finetune/train_colab.ipynb",
    "jobs/finetune/configs/qlora.yaml",
    "eval/retrieval/baseline.json",
    "docs/handoffs/member-2-services.md",
    "docs/progress/member-2.md",
    "docs/demo/member-2/demo-cheatsheet.md",
    "docs/report/member-2-sections.md"
)

$missing = @()
foreach ($path in $required) {
    if (-not (Test-Path $path)) {
        $missing += $path
    }
}

$trackedEnv = git ls-files .env
if ($trackedEnv) {
    Write-Error "Secret file .env is tracked in git!"
    exit 1
}

if ($missing.Count -gt 0) {
    Write-Host "Missing required files:" -ForegroundColor Red
    $missing | ForEach-Object { Write-Host " - $_" }
    exit 1
}

Write-Host "Submission file audit PASSED ($($required.Count) required paths verified, .env not tracked)." -ForegroundColor Green
