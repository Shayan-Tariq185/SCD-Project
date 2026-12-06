# Captioned evidence index

Original images are unchanged. Filename timestamps are not independently verified. No exposed credential was identified during visual review; the preflight masks its key. Historical replay and partial captures are explicitly labelled.

## Required evidence coverage

| ID | Requirement | Status | Interpretation |
|---|---|---|---|
| E01 | Protected main settings | MISSING | No branch-protection settings image in the supplied folder. |
| E02 | PR with required checks / final release | PARTIAL | S04/S05 show older merged PRs with zero checks; supplied history records final PR27, but no checks/approval image. |
| E03 | Resolved merge-conflict PR | PARTIAL | S26 shows four terminal conflicts and resolution staging; the PR itself is not visible. Later human output confirms commit 4904bc1. |
| E04-E05 | Green and failing GitHub Actions | AVAILABLE | Supplied e4.png shows 19 failing / 4 passing checks; allcheckspassed.png shows 23 passing checks. SHA not visible. |
| E06-E07 | Green and failing Jenkins | AVAILABLE | S20 shows pass/fail history; raw build2/3/4 JSON records the expected failure cause. |
| E08 | All application pods Ready | PARTIAL | S07 covers six owned applications plus storage, not all partner modules/jobs. |
| E09 | Rollout | PARTIAL | S07 shows a PostgreSQL restart rollout; exact new application release identity needs capture. |
| E10 | Rollback restoring previous release | MISSING | Saved delivery says rollback NOT_REQUIRED; restart is not rollback. |
| E11 | Paired NetworkPolicy test | MISSING | Need same destination blocked from non-M5, allowed from M5, with DNS/internal checks. |
| E12 | Saved profile UI | AVAILABLE | S10 shows signed-in saved version 2 and capacity. |
| E13 | Ranked Discover results | MISSING | No complete live ranked candidate list provided; synthetic card does not establish this. |
| E14 | Verdict card | REPLAY ONLY | S15/S18 show labelled fixtures, not real retrieved/model-scored evidence. |
| E15 | Challenge result | PARTIAL | S19 shows typed objection, not the accepted/rejected supported outcome. |
| E16 | What-if applied as version 2 | PARTIAL | S16 shows scope-history v2; actual minimum-change action and rescored result not shown. |
| E17 | INSUFFICIENT EVIDENCE explanation | MISSING | No such interface capture in the supplied folder. |
| E18 | Correlated live trace | MISSING | UI activity list S14 is not a correlated M13 trace export. |
| E19 | Metrics/dashboard | MISSING | No observed dashboard capture supplied. |
| E20 | Post-ingestion drift report | MISSING | No observed baseline/current drift capture supplied. |
| E21 | Retrieval result screenshot | AVAILABLE | Supplied e21.png shows 11 cards / 30 chunks and the measured 20-query retrieval results. |
| E22 | Base/tuned/hosted comparison | MISSING | No raw paired result table or screenshot supplied. |
| E23 optional | Training settings/loss | AVAILABLE | Supplied Colab image shows 2 epochs / 90 steps, 426.9 seconds, loss 1.28267; GGUF hash matches. |
| E24 optional | Resources/HPA | RAW JSON ONLY | 12 idle CI samples exist; not full application/build/inference peak evidence. |
| E25 optional | Calibration matrices | MISSING | Independent signed verdict labels and measured matrices absent. |

## One-line captions

### S01 - Phase 0 issue (Supplement)
![S01](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-03%20212112.png)
The Phase 0 architecture/contracts task is recorded as GitHub issue #1; this is not a required-checks or review screenshot.
Owner: Member 1. Filename timestamp: 2026-12-03 212112. Original SHA-256: `876432d03aece860ac4de9982c9ae6455cf76ce925bb078b0d5d770c528598cb`.

### S02 - Hosted provisioning probe (Supplement)
![S02](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-03%20213836.png)
The human-run Gemini provisioning preflight succeeded with masked input; this is not an integrated M5 live inference run.
Owner: Member 1. Filename timestamp: 2026-12-03 213836. Original SHA-256: `b031bc090708e0d9d50659d02dfea744ed52309fbe79f0440005af03647a1a77`.

### S03 - Colab runtime selection (Supplement)
![S03](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-03%20214130.png)
The Colab runtime menu offers a T4 option while CPU is selected; the menu alone proves neither GPU allocation nor training.
Owner: Member 1. Filename timestamp: 2026-12-03 214130. Original SHA-256: `1ad3ae997e96da950e3f834472e190c5b5f0f8ef7efed9ea92209f7d33d1bd3e`.

### S04 - Architecture pull request (E02 partial)
![S04](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-03%20214839.png)
PR #2 is merged into dev with architecture/contracts documentation; the screen shows zero checks and no reviews, so required-check evidence is absent.
Owner: Member 1. Filename timestamp: 2026-12-03 214839. Original SHA-256: `969e7aaafa1d4df74b7aa31d8b2dc08c38e0ab01cb1a981da85432335836d55b`.

### S05 - Phase 0 evidence pull request (E02 partial)
![S05](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-03%20221520.png)
PR #3 records access checks and query review merged into dev; it is not the final release PR or proof of partner approval.
Owner: Member 1. Filename timestamp: 2026-12-03 221520. Original SHA-256: `ea0904745fc24c947d7eb6695081b787697ecaffc9b7b88905cb8e4411705377`.

### S06 - Compose persistence and image users (Supplement)
![S06](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-03%20232550.png)
A saved development profile survives the profile-service restart, and six owned images report non-root users in the Compose check.
Owner: Member 1. Filename timestamp: 2026-12-03 232550. Original SHA-256: `1c4354e18b90ae2c0b0aef045ca38c6c221af9de65572b34eef76ebeb645d564`.

### S07 - Owned Kubernetes persistence (E08 partial / E09)
![S07](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-04%20205948.png)
Six owned application pods are Ready and the profile survives PostgreSQL restart with a Bound 2 Gi PVC; this is a restart rollout, not rollback or full-module readiness.
Owner: Member 1. Filename timestamp: 2026-12-04 205948. Original SHA-256: `77d7b6c9c5e3c9eebccddc8f907ad83f254baea3a317d07390e2610cc5a15557`.

### S08 - Account-service restart (Supplement)
![S08](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-05%20164845.png)
The profile container returns healthy after a Compose restart; the migration exits 0 and the owned stack remains healthy.
Owner: Member 1. Filename timestamp: 2026-12-05 164845. Original SHA-256: `126c45bb514aece78510fdf5737217311f580a02beade3b7afec2ea2799b3839`.

### S09 - Account integration smoke (Supplement)
![S09](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-05%20164906.png)
The Phase 2 HTTP smoke passes ownership, CSRF, logout and profile/conversation persistence after restart with zero model calls.
Owner: Member 1. Filename timestamp: 2026-12-05 164906. Original SHA-256: `ea115d72d2f3c7cb25f744fa6faa20ee12a10aacbbd2a99561e103271f721a52`.

### S10 - Saved profile (E12)
![S10](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-05%20165211.png)
The signed-in profile shows saved version 2 and an 80-person-hour capacity, demonstrating the saved profile interface.
Owner: Member 1. Filename timestamp: 2026-12-05 165211. Original SHA-256: `5842f69ac7dbf469259c1f7b920ead69eef100bd37d208394c14824ab43c0443`.

### S11 - Historical version-label defect (Supplement)
![S11](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-05%20165937.png)
An early history screen shows two revisions both labelled Version 1; retain as historical development evidence, not the corrected final interface.
Owner: Member 1. Filename timestamp: 2026-12-05 165937. Original SHA-256: `b77573d35ac0f54577c2dd4b01936d1caa4afd38f8c02ece5710ecb70ed921d6`.

### S12 - Saved clarification (Supplement)
![S12](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-05%20170032.png)
A version-2 clarification stores the student's two-person, four-week MVP scope; agent execution is still marked pending.
Owner: Member 1. Filename timestamp: 2026-12-05 170032. Original SHA-256: `d581930a8e5d26432a47c76d3c27e075be55761c788bd369a50ca84efc8641d3`.

### S13 - Budget approval pause (Supplement)
![S13](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-05%20215821.png)
A synthetic replay run with request cap 0 pauses at WAITING_APPROVAL before dispatch and offers explicit approve or decline actions.
Owner: Member 1. Filename timestamp: 2026-12-05 215821. Original SHA-256: `ed413ee87bda902f701de483ec171ae47292e3a5cf8bc6716461b562abd3f919`.

### S14 - Workflow activity (Supplement)
![S14](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-05%20220014.png)
The replay operational activity lists clarification, approvals, reservations, receipts, scoring and saved decisions; it is not a live M13 trace.
Owner: Member 1. Filename timestamp: 2026-12-05 220014. Original SHA-256: `77fe75a937ad1417bfcd23827b2638343f8ed383aea8c3babb695bf70f9aa034`.

### S15 - Verdict and quoted fixtures (E14 replay)
![S15](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-05%20220030.png)
A completed replay produces GO 70.5 / BORDERLINE with six dimension scores and explicitly synthetic quoted evidence.
Owner: Member 1. Filename timestamp: 2026-12-05 220030. Original SHA-256: `e2292dafc8ce14073f6c7488dc771baea55dd03f71faf600ae68fb1f1e835bd0`.

### S16 - Revised scope history (E16 partial)
![S16](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-05%20220450.png)
History preserves original and revised Coursework Deadline Planner scope with versions 1 and 2; this alone does not prove an applied minimum what-if rescore.
Owner: Member 1. Filename timestamp: 2026-12-05 220450. Original SHA-256: `8ab3a2c8409ef0c439eb25276a1fdff0993dba6de0b536413c6ae449d949b620`.

### S17 - Run comparison (Supplement)
![S17](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-05%20220604.png)
The interface compares all six dimensions across two replay runs; equal fixture scores are not a measured model improvement.
Owner: Member 1. Filename timestamp: 2026-12-05 220604. Original SHA-256: `4252e8a00e4c5d8c03c38d10e30a8ad9f80796c3e2952c9e141a431b3424b97e`.

### S18 - Synthetic discovery decision (E14 replay)
![S18](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-05%20220720.png)
The selected synthetic deadline-planner replay is completed with GO 70.5 and an explicit no-model-calls label; it is not a live ranked Discover list.
Owner: Member 1. Filename timestamp: 2026-12-05 220720. Original SHA-256: `e9d5896928826620309a7eeca5bb3b011eac598b378aedc2552dad771b3f0e18`.

### S19 - Challenge input (E15 partial)
![S19](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-05%20221200.png)
The completed replay card contains a competition objection and a Challenge decision button; the image does not establish an accepted evidence-backed score adjustment.
Owner: Member 1. Filename timestamp: 2026-12-05 221200. Original SHA-256: `298b067b651536de992f4eeed07963f0cea02c805130a90cab75c1afb7752404`.

### S20 - Jenkins green and failing builds (E06 / E07)
![S20](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-06%20120423.png)
Jenkins history shows successful builds 2 and 4 around failing build 3; saved console metadata identifies the deliberate pre-delivery SHA gate failure.
Owner: Member 1. Filename timestamp: 2026-12-06 120423. Original SHA-256: `4182a69718a2dd1e29872d8b35cc6f41a11f1f8ed1f46c7a373d2968188ad283`.

### S21 - Jenkins console and checkout (E06 partial)
![S21](../../SCD%20Project%20Pics%20Member%201/Screenshot%202026-12-06%20132721.png)
The scd-dev build 14 console shows SCM checkout under a green build header; separate delivery/smoke JSON supplies the bounded replay result.
Owner: Member 1. Filename timestamp: 2026-12-06 132721. Original SHA-256: `fcbd3f6d242bb3c3385d378facd9efe57bfc7d158a77fe51622d9d1b04970b45`.

### S22 - Failing GitHub Actions checks (E05 / E03 partial)
![S22](../../docs/evidence/member-2/e4.png)
The supplied PR capture shows 19 failing and four successful checks, plus a Copilot conflict-resolution notice; the earlier conflict and exact SHA are not visible.
Owner: Member 2. Filename timestamp: Not supplied. Original SHA-256: `afa164698829cefbfa12435565bed3f7dd33b305bbcbe0c972d95b20607dbba0`.

### S23 - Successful GitHub Actions checks (E04 / E02 partial)
![S23](../../docs/evidence/member-2/allcheckspassed.png)
The supplied PR capture shows 23 successful checks and no base-branch conflicts; it does not display main protection settings or the exact commit SHA.
Owner: Member 2. Filename timestamp: Not supplied. Original SHA-256: `54cc3f1e17a089d676b083cff43569893c7cf00f1a6906bb391e6ec070f94a6b`.

### S24 - Measured sample retrieval (E21)
![S24](../../docs/evidence/member-2/e21.png)
Mahrukh's terminal shows 11 indexed cards, 30 chunks and 20 queries: keyword Recall@5 0.80 / nDCG@5 0.7815; hybrid 0.75 / 0.75.
Owner: Member 2. Filename timestamp: Not supplied. Original SHA-256: `c8eedb423d9b93a92c327c0bc7774cbcdcf19211e2ddd2c424c4806ac83f3a34`.

### S25 - Two-epoch Colab training run (E23)
![S25](../../docs/evidence/member-2/training-evidence-colab.png)
The supplied Colab output shows 356 examples, 90/90 steps, epoch 2, runtime 426.9 seconds and training loss 1.28267 with smoke=false; training loss is not held-out accuracy.
Owner: Member 2. Filename timestamp: Not supplied. Original SHA-256: `6a4ab693e5742f1555ee38a72213e9a28b41439a2f4f3ff64bcb1302152d0ef5`.

### S26 - Documentation merge conflicts and resolution staging (E03 partial)
![S26](../../docs/evidence/Screenshot%202026-12-06%20213400.png)
Merging dev into member-1 produces four documentation conflicts; the resolved files are staged and a merge-commit command entered. The later human output confirms commit 4904bc1, but this capture alone does not show a PR or completed commit.
Owner: Member 1. Filename timestamp: 2026-12-06 213400. Original SHA-256: `c34e2ee0cb6b15fb16c2dd436240eb0b1a29e61438ec0db065ba292ee2ba0984`.
