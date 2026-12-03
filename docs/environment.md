# Environment and access ledger

Status: AWAITING_USER_VERIFICATION. Date: 2026-12-03, Asia/Karachi.
Assistant has not installed dependencies, run containers, called inference or trained.
Member 1 supplied human-run tool-check output; summary is in
`evidence/phase-00-m1-tools.txt`. No screenshot supplied yet.

| Check | Actual observation | Status / next evidence |
|---|---|---|
| Workspace | Initial planning folder had no `.git`; child `SCD-Project` is now cloned | User screenshot confirms main/no commits; assistant copied README/ignore only for seed |
| Nested repository distinction | User later ran git init in parent Project by mistake; then returned to child clone | Parent .git left untouched. Correct child clone has only README/ignore staged (2 files/41 insertions), no commit/push confirmed |
| Remote | Human screenshot: root commit fa3bafa, README/ignore only, successfully pushed new main to Shayan-Tariq185/SCD-Project | Seed commit/push verified; main tracks origin/main. Protection and other branches pending |
| Member 1 hardware | Human output: 8 logical processors, 16,892,956,672 bytes RAM, C free 339,472,183,296 bytes | Hardware/disk observed; virtualization not checked |
| Git | Human output: 2.56.1.windows.1 | Version verified; auth/access still pending |
| GitHub CLI | Human screenshot: `gh version 2.106.0 (2026-11-25)` in fresh Windows PowerShell | Version verified after installation/restarting shell; authentication still pending |
| Windows Python 3.12 | Human output: Python 3.12.10 | Version verified; supersedes earlier assistant launcher observation |
| Node/npm | Human output: v26.13.1 / 11.20.0 | Executable versions verified; project compatibility/pinning remains Phase1 |
| Docker | Subsequent human screenshot: client/server Engine 29.9.3; Docker Desktop 4.99.0; server linux/amd64, context desktop-linux | Client/server and Linux mode verified; no project containers/builds tested |
| Compose | Human output: v5.7.0 | CLI responds; project config/build not tested |
| kubectl | Human client v1.36.1; Kustomize v5.8.1 | Client version verified; no cluster tested |
| Minikube | Subsequent human screenshot: Windows Minikube v1.39.0; exit guard returned without error | Client version verified; no cluster started or tested. User also has a separate WSL installation |
| WSL | Local inspection initially denied by sandbox; approved probe found Python3, no PDF CLI/pip | Not a substitute for Windows project setup |
| Document reader | Bundled Python + pdfplumber/pdfium read 6+8 pages | Read-only document work succeeded |
| Member 2 environment | Mahrukh owns her setup/troubleshooting; Member1 directed that she handle it independently | Partner-owned pending verification; do not ask Member1 to collect her tool logs. Do not claim her environment tested |
| Repo collaboration/protection | dev push verified in screenshot; local child HEAD is member-1; member-1 push verified from supplied output; main rule listed in screenshot and detailed settings confirmed by user; dev intentionally unprotected | Main detailed settings remain human-confirmed, not visually inspected; partner access/review pending; main CI checks added in Phase1 |
| Hosted model/free quota | Free tier quota observed; human preflight screenshot: gemini-3.5-flash-lite success, 4 input/2 output/6 total tokens, 11285 ms | Provisioning access verified; evidence/phase-00-hosted.json transcribed from screenshot. M5 runtime integration and rubric/model comparison remain later checks |
| Free GPU | Subsequent executed notebook screenshot: Tesla T4, 15360 MiB; Colab connected to T4 (Python3) | GPU allocation access verified; metadata transcribed to evidence/phase-00-gpu.json. No training or guarantee of later allocation |
| Sample cards/queries | Real15-record preview inspected; ten Member1 strings received and mapped to actual IDs | AI scenarios/example drafts preceded submission, provenance recorded; integrity checks passed, relevance confirmation/independent-human authorship not certified. Mahrukh rows blank |

Assistant ran one read-only `git status --short` before reading the guide's ban;
it failed because this is not a Git repository. No Git changes occurred. All
further Git commands are human-run. Local tool discovery is not runtime verification.

## Freshness checks, not access tests

Official docs reviewed on 2026-12-03. Provider pages can change; record the actual
tested versions, quotas, model ID and immutable revisions before claiming a freeze.

- [Gemini pricing](https://aistudio.google.com/docs/pricing): free tier exists for selected models; no assumption that this account/model qualifies.
- [Gemini limits](https://aistudio.google.com/docs/rate-limits): inspect project/model RPM, TPM and RPD; a pricing page is not quota evidence.
- [Gemini REST reference](https://ai.google.dev/api/generate-content): provisioning preflight uses a bounded generateContent call; revisit API support before use.
- [HN API](https://github.com/HackerNews/API): official public API candidate.
- [GitHub REST limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api): unauthenticated limit is restrictive; budget public collection and read response headers.
- [Stack Exchange throttles](https://api.stackexchange.com/docs/throttle): honor response backoff and cache repeated requests; credit license/attribution.
- [Qwen candidate](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct): model card lists Apache 2.0; no revision/download/training measured.
- [Minikube policy](https://minikube.sigs.k8s.io/docs/handbook/network_policy/): choose Calico initially; a policy without an enforcing CNI does nothing.
- [Colab FAQ](https://research.google.com/colaboratory/faq.html): free GPU resources are not guaranteed; retain an explicit blocker if unavailable.

Do not run Compose/full Kubernetes/notebook kernels simultaneously on 16 GB.
Initial cluster proposal is four CPUs/eight GB only if available; final allocations
and all service requests/limits require measured load. Pin Node LTS/Python 3.12
and exact tested dependencies in Phase 1. Never enable billing to close a blocker.

The guide's calendar began December 2; today is December 3. The December 5/6
target is still a target, not proof that prerequisites or required scope can fit.

