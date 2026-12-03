# Ownership and collaboration

Status: IN_PROGRESS; Member 2 acknowledgment pending. Member 2 is Mahrukh
(reported by Member 1 on 2026-12-03, Pakistan time). Real names/roll numbers,
GitHub username and signatures remain human-entered in `contributions.md`.

| Area | Member 1 | Member 2 / Mahrukh |
|---|---|---|
| Product | M1 UI/gateway, M2 profile/session/cache and app migrations | Review privacy/evidence presentation |
| Workflows | M3 orchestration, M8 ideation/debate | M4 scouts, M7 trends, M9 four scoring agents |
| Evidence/model | Integrate APIs and artifacts | M5 tools, M6 KB, M6i ingestion, M10 scorer, M10t training, M12 critic |
| Decisions/operations | M11 verdict, sensitivity, what-if, calibration tools; budget state in M3 | M13 traces, replay, metrics, drift, evaluation harness |
| Platform | Root Compose, k8s, Jenkins, deployment/smoke scripts | Actions; own module/job Dockerfiles, tests and resource handoffs |
| Report | Product, architecture integration, workflows, verdict, platform, known limits integration | Sources/retrieval, training/comparison, critic/AgenticOps, CI/evaluation |
| Human evidence | 10+ handwritten retrieval queries, 30+ hand-checks, independent verdict labels, real reviews | Same minimum human duties; cannot delegate signatures to AI |

Member 1 edits `services/{ui,gateway,profile,orchestrator,ideation,verdict}` and
central platform files. Mahrukh edits `services/{scouts,tools,kb,analyst,validators,
scorer,critic,agentops}`, `jobs/{ingestion,finetune,evaluation}`, rubrics/prompts/
evaluation/data and `.github/workflows/`. Neither silently edits the other's files.
Shared `contracts/`, root tools/dependencies/README/config/env and integration
tests require reviewed focused PRs. Member 1 bootstraps; Mahrukh extends.

App migrations own users, profiles, ideas, versions, runs, approvals, conversations,
verdicts, scores and trace index. M13 owns full trace JSONL and index-write API;
M2 owns the app index table/migration. Knowledge migrations own cards, provenance,
chunks/vectors, niches, monthly stats and ingestion runs. No competing histories.

Each author supplies Dockerfiles, API examples, offline tests, commands and measured
resource recommendations for their units. Member 1 integrates Mahrukh's handoff
at `docs/handoffs/member-2-services.md` (not supplied yet; Member 1 does not write
it pretending to be Mahrukh). Contract changes require her acknowledgment before
either party changes integration interfaces.

Branch flow is `member-1/member-2 -> dev -> main`. Persistent member branches,
one active PR each, task-linked issues, conventional commits and partner review.
Main is protected; dev is unprotected by explicit Member1 instruction on
2026-12-03 (override of the master guide). Dev PRs/reviews remain team procedure.
Merge commits preserve ancestry; ordinary merges synchronize dev into member
branches. No force pushes, automatic branch deletion or implementation PR to main.
Jenkins integrates dev; the final release builds the exact new main SHA.

Screenshot ownership follows `docs/evidence/manifest.md`. Effort is initially
60 relative points each per master guide, not recorded hours. Re-estimate after
Phase 1 and transfer an intact task by human agreement if needed. Equal effort
does not mean manufactured equal commits.

