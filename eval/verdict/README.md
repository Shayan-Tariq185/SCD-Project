# Verdict calibration tools

Phase3 delivers the harness, not measured model/full-system accuracy. No real
human calibration dataset exists yet. Unit tests use explicit synthetic fixtures;
they are never counted as independently authored human labels or real evidence.

Run from SCD-Project using the installed Python environment. No network, DB,
scorer training or hosted inference is performed by this CLI. It evaluates fixed
scores/facts using M11. Human commands for real labels/evaluations remain human-run.

## Case format and provenance

One JSON object per line. Each case has:

- case_id and idea_family_id (group variants of the same idea).
- split: tuning or holdout, frozen before choosing parameters.
- provenance: independent_human for real data, synthetic_fixture only in tests.
- labels: at least two entries with reviewer, verdict and independently_authored=true.
  Both people actually label independently; the assistant never signs for them.
- consensus and reconciliation_reason (required when original labels disagree).
- scorer_training_excluded=true, a human declaration to verify against training
  manifests in Phase6; the schema cannot independently certify this claim.
- request: frozen contracts.verdict.VerdictRequest with actual score/evidence,
  profile/idea/config/model/rubric/prompt/snapshot versions and original gate facts.

Do not relabel the existing ten AI-assisted search queries as calibration cases.
They have a different purpose and provenance. The master guide suggests24+ ideas
for joint verdict tuning/holdout; this is a team target, not a PDF minimum.
Use distinct cases/idea families/idea IDs across tuning and holdout. The loader
rejects split mixing/duplicate identities; holdout checks all three overlap keys
against the frozen selection. Same-idea duplicates hidden under new IDs still
require real human/provenance review.

## Commands after genuine labels exist

These are future human-run paths, not files already filled or evaluated here.
The proposed grid is13 validated candidates: baseline; fixed T_go65/75,
T_no45/55, floor1/2; and ±5 demand/competition transfers for each goal. Each
nonbaseline candidate has distinct version IDs. This is an explicit limited grid,
not an exhaustive continuous optimum. Preserve default configuration until real
calibration justifies changing it.

```powershell
.\.venv\Scripts\python.exe -m eval.verdict propose --output artifacts/verdict-grid-v1.json
```

```powershell
.\.venv\Scripts\python.exe -m eval.verdict validate --cases eval/verdict/tuning.jsonl --split tuning --output artifacts/verdict-tuning-validation-v1.json
```

```powershell
.\.venv\Scripts\python.exe -m eval.verdict evaluate --cases eval/verdict/tuning.jsonl --output artifacts/verdict-baseline-v1.json
```

```powershell
.\.venv\Scripts\python.exe -m eval.verdict tune --cases eval/verdict/tuning.jsonl --grid artifacts/verdict-grid-v1.json --output artifacts/verdict-selection-v1.json
```

```powershell
.\.venv\Scripts\python.exe -m eval.verdict holdout --cases eval/verdict/holdout.jsonl --selection artifacts/verdict-selection-v1.json --output artifacts/verdict-holdout-v1.json
```

Stop on errors. Existing output files are never overwritten: use an honest new
run filename. tune reads only its tuning file; no holdout labels select settings.
Selection minimizes harmful human-NO-GO -> system-GO, then total disagreement,
then candidate order (baseline wins ties). Reports retain sample size, all four
confusion-matrix labels, predictions, dataset/grid/selection hashes, baseline and
tuned results, selected settings and tuning identity lists. Holdout is evaluated
only against the saved selection; never feed its scores back into parameter
choice. Repeatedly checking that set is not fresh untouched evaluation.

Fixture-only unit checks require --fixture-only and output SYNTHETIC_TOOLING_TEST.
The normal command rejects synthetic data. Declaration validation does not prove
human judgement, quote relevance, dataset independence or training exclusion.
No configuration file is automatically applied to the cluster by this CLI.
