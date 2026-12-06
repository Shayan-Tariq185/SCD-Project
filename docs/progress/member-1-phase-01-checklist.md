# Phase1 gate checklist

Current checkpoint 2026-12-05: user reports PR #5 merged into dev; terminal
sync verifies member-1 advanced to 6a9a121 and was pushed. Phase 2 explicitly
approved with partner CI/formal review/local-artifact gaps carried forward.
The original Phase 1 checkpoint text below is retained as historical evidence.
See docs/progress/member-1-phase-02-checklist.md for the current gate.

Status: AWAITING_USER_VERIFICATION. Phase1 explicitly authorized by user; Phase2
not authorized. Phase0 gaps carried forward transparently (partner setup/queries,
formal PR review, independent-human query authorship and local image artifacts).

| Requirement | Owning files | Verification method | Actual result / evidence | Status |
|---|---|---|---|---|
| Canonical shared contracts/export | contracts/models.py, schema.json, export_schema.py | Valid/invalid models, ranges/enums/identity/weights, schema drift |7 contract tests passed under installed Pydantic2.14.3; fuller HTTP tests included in19 total | VERIFIED_AWAITING_APPROVAL |
| Six owned service skeletons | services/ui,gateway,profile,verdict,orchestrator,ideation | Import/HTTP/component tests |19 backend tests +3 UI tests pass; optional unfinished services ready503 explicitly | VERIFIED_AWAITING_APPROVAL |
| Structured logs/errors/request IDs | scd_shared/runtime.py, gateway | Safe errors, liveness vs readiness, upstream invalid data | Offline tests passed; live service DNS/log correlation pending | AWAITING_USER_VERIFICATION |
| UI runtime API/component build | services/ui |3 component tests, TypeScript/Vite build, same-origin fetch | Patched toolchain tests/build pass; actual Compose browser screenshot shows runtime /api round trip and fixture result | VERIFIED_AWAITING_APPROVAL |
| Pinned dependencies/local package | requirements*.lock, package-lock.json, pyproject.toml | Installed package closure, offline wheel build, lint/types | Runtime25/dev41 locked; lint/types31 pass, wheel built; six Linux owned images exist and thin path runs in Compose/K8s. Final image scans/digest freeze later pending | VERIFIED_AWAITING_APPROVAL |
| Npm findings resolved | package.json/lock, evidence/phase-01-npm-audit*.json | Human online audit before/after, offline tests after upgrade | Initial4 vulnerabilities; after targeted update0. Raw human audit reports saved | VERIFIED_AWAITING_APPROVAL |
| Per-service multi-stage/non-root images | services/*/Dockerfile, .dockerignore | Actual build/image inspect for6 owned images | Human image inspect verifies all6 tagged images exist: UI101:101, backends10001:10001; build script reported successful, Dockerfiles multi-stage. Scans/digest freeze later pending | VERIFIED_AWAITING_APPROVAL |
| Real thin Postgres/Redis/migration/profile path | docker-compose.yml, profile/migrations | Compose config/build/start, actual stored data and restart | Actual smoke/browser passed; migrationExited0; all6 thin services healthy. GET before/after profile restart returns same stored version1 profile, no intervening POST. Tag1686f82d4e50 | VERIFIED_AWAITING_APPROVAL |
| Partner Compose inventory | docker-compose.yml, member1 handoff | Partner actual Dockerfile/commands/ready/resources | Inventory-only under disabled profiles; no runnable partner integration claimed | AWAITING_USER_VERIFICATION |
| Thin K8s storage/config/policies/route | k8s/base, overlays/minikube | Human render/server validation/deploy/job/waits/smoke | Render/server dry-run/staged deployment/actual port-forward+ingress browser/smoke pass. Profile unchanged after Postgres pod restart, same2GiPVCBound; all6 thin podsReady | VERIFIED_AWAITING_APPROVAL |
| Probes/resources/ingress/HPA | k8s/base, scripts | Actual Ready metrics/ingress/load observations | All probesReady, HPA8%/70%, six-pod CPU/RAM recorded; real local ingress tunnel smoke/browser PASS at127.0.0.1 without8080. Full-load tuning/scale-out remain later-phase checks | VERIFIED_AWAITING_APPROVAL |
| Human scripts | scripts/build/load/render/secrets/wait/smoke | Offline PowerShell parse, actual human execution | Syntax pass; human used build/load/render/secret/wait/smoke scripts, actual thin Compose/K8s accepted. Validation/password failures correctly stopped before correction | VERIFIED_AWAITING_APPROVAL |
| Jenkins initial setup path | infra/jenkins/README.md | Check planned builder/credentials/RBAC/branch/stages | Readiness checklist written, no controller/pipeline run claimed | VERIFIED_AWAITING_APPROVAL |
| Actions/real main required checks | Mahrukh .github/workflows, main UI settings | Partner PR review + real check names selected | Partner-owned pending; no workflow fabricated by M1 | AWAITING_USER_VERIFICATION |
| Contract/scaffold PR reviewed/merged into dev | docs/handoffs/member-1-phase-01.md | Real issue/PR/check/review/merge link | No Phase1 PR created yet | AWAITING_USER_VERIFICATION |
| Demo note/evidence | docs/demo/member-1/phase-01.md, evidence/README.md | Nine teaching sections and real screenshots | Notes updated with actual Compose/K8s/ingress/metrics/persistence results. Screenshots inspected in chat; no local image files found yet | AWAITING_USER_VERIFICATION |

Offline success is not a live Compose/Kubernetes round trip. Keep Phase1 open
until required runtime evidence and partner dependencies are verified or the user
explicitly carries named gaps forward. No Phase2 accounts/verdict/workflow work.
