# ADR 004: Persistent member branches through dev to final main

Status: IN_PROGRESS (proposed team workflow per master guide).
Context: Guide p3 says "Small branches with one purpose"; its p5 figure shows
"Merge to main" before delivery. Master guide requires persistent member branches
and dev delivery. Preserve small task scope and review with one active PR/member.
Options: short-lived task branches to main; persistent member branches to dev.
Decision: `member-1/member-2 -> dev -> main`; partner reviews and actual Actions
checks required on protected main. Dev stays unprotected by explicit Member1
decision on 2026-12-03; partner review remains the team process for dev PRs. Merge commits only for these repeat
PRs; no force push/rebase or automatic branch deletion. Main remains at its minimal
README/ignore seed until the final reviewed release. Initial seed/dev creation
are the only bootstrap exceptions, conditional on a verified empty remote.

Jenkins deploys exact merged dev SHAs to test, nightly eval uses dev; final release
verifies/builds/releases the new main merge SHA. This is a documented adaptation
of the teacher's delivery example, retaining required main protection and release
delivery. Record both accepted dev and released main SHAs.

Guide p5 says "A failure stops the pipeline and nothing is deployed." Interpret
this as no deployment after predeploy failure; a postdeploy smoke failure must
restore prior images and verify health, not claim deployment never occurred.
Never use a future postmerge main Jenkins status as an impossible premerge check.

Cost: explicit synchronization; dev review/checks are procedural rather than
enforced by branch protection, so direct pushes/unchecked merges are technically possible. Protection settings
before real Actions job names exist are provisional; final E01 requires selecting
those actual required checks in Phase 1. Deliberate harmless conflict is Phase 6.
Verification: human remote/access/settings checks and partner PR review; real
Actions/Jenkins runs later. AI drafted; no repository operation executed here.

