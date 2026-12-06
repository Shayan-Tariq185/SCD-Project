# Planned deployable inventory

Status: IN_PROGRESS; paths/ports are contract proposals, not existing services.
Phase1 update: six owned scaffolds/Dockerfiles now exist; partner entries remain
pending. UI container listens8080 as UID101, with Service80; all backends8000.
Current machine-readable build inventory is config/images.json. See the Phase1
handoff/runbook for actual tested versus still-unverified behavior.
Every custom image builds from repository root (`.`) with its own listed
Dockerfile, shared package installed at build time, multi-stage/non-root,
`.dockerignore`, pinned dependencies and commit-SHA tag. No Dockerfile is due yet.
Container ports need not be unique across different Services; all HTTP backends
use 8000, UI 80. Host entry proposal: 8080. No database host port is required.

| Module | Service / image suffix | Owner | Dockerfile path | Port | Unit / data |
|---|---|---|---|---|---|
| M1 UI | ui | M1 | services/ui/Dockerfile | 80 | Deployment; static UI/runtime config |
| M1 API | gateway | M1 | services/gateway/Dockerfile | 8000 | Deployment; auth/routing/rate limits, HPA |
| M2 | profile | M1 | services/profile/Dockerfile | 8000 | Deployment; app schema writer |
| M3 | orchestrator | M1 | services/orchestrator/Dockerfile | 8000 | Deployment; durable runs through M2 |
| M4 | scouts | M2 | services/scouts/Dockerfile | 8000 | Deployment plus scheduled/on-demand scout Job using same image |
| M5 | tools | M2 | services/tools/Dockerfile | 8000 | Deployment; only runtime internet exit |
| M6 | kb | M2 | services/kb/Dockerfile | 8000 | Deployment; knowledge schema/vector access |
| M6i | ingest | M2 | jobs/ingestion/Dockerfile | none | Job/CronJob; repeatable indexing |
| M7 | analyst | M2 | services/analyst/Dockerfile | 8000 | Deployment; niches/monthly stats |
| M8 | ideation | M1 | services/ideation/Dockerfile | 8000 | Deployment; bounded debate |
| M9 | validators | M2 | services/validators/Dockerfile | 8000 | Deployment; four logical concurrent agents |
| M10 | scorer | M2 | services/scorer/Dockerfile | 8000 | Deployment; trained model PVC, CPU queue |
| M10t | finetune | M2 | jobs/finetune/Dockerfile | none | Reproducible training job image; notebook actually runs on free GPU |
| M11 | verdict | M1 | services/verdict/Dockerfile | 8000 | Deployment; pure rules/config only |
| M12 | critic | M2 | services/critic/Dockerfile | 8000 | Deployment; checks/guardrails |
| M13 | agentops | M2 | services/agentops/Dockerfile | 8000 | Deployment; trace volume/replay/metrics |
| Evaluation | evaluate | M2 | jobs/evaluation/Dockerfile | none | Kubernetes Job/nightly Jenkins |
| App migration | migrate-app | M1 | services/profile/Dockerfile | none | One-off Job, app Alembic history |
| KB migration | migrate-kb | M2 | services/kb/Dockerfile | none | One-off Job, knowledge Alembic history |
| Model import | model-import | M2 artifact/M1 integration | jobs/evaluation/Dockerfile (proposed loader command) | none | Provisioning Job, checksum to model PVC |
| SQL/vector | postgres | M1 platform | pinned upstream pgvector image, no custom build | 5432 | StatefulSet/PVC, separate schemas/roles |
| Cache | redis | M1 platform | pinned upstream image, no custom build | 6379 | Cache; persistence optional, never run authority |
| Delivery | jenkins + build agent | M1 | infra/jenkins (Phase 5) | 8080 internal | cicd namespace, scoped RBAC/registry secrets |

14 long-running application containers (UI plus 13 backends), three distinct
primary job images, plus image-reusing migrations/import/scheduled jobs and
infrastructure. M14 is the platform work package; not one fake platform container.
Model-import reuse is a proposal requiring Mahrukh's runnable loader handoff.

For each service the deployment specification must later include command, image
digest/tag, port, env/Secret names, dependency readiness, probe paths, startup time,
measured CPU/RAM, requests/limits, volume UID/path, egress and timeout rules.
All long-running HTTP services get liveness `/health` and dependency-aware `/ready`.
Jobs have bounded backoff/deadline/resource limits and real completion checks.

Use namespace `idea-validator`, Calico and explicit dependency flows. M5 external
HTTPS plus DNS is allowed; other application units have only necessary internal
access. Build/training/import egress is a separate documented provisioning route.
Kubernetes includes ingress, gateway HPA, config, secrets, PVCs, CronJobs, evaluation
and import Jobs. Resource requests remain unmeasured, never represented as tested.

Phase3 checkpoint: M11 verdict now has real pure /verdict and /whatif plus /config,
versioned packaged/read-only ConfigMap rules and synthetic HTTP smoke. It remains
one separately deployable image on8000, no model or outbound/database dependency.
M3/M8 are still skeletons pending Phase4 approval. Calibration CLI is offline
code under eval/verdict, not a new deployed application service or model artifact.

## Phase4 current owned implementation

M3 now contains durable workflow execution and M8 bounded cited debate roles.
Their own images/services are enabled in development, explicitly replay mode.
M1/M2/M11 remain owned application services. Six owned image definitions and
central policies are prepared; Phase4 image/migration/runtime checks are not yet
observed. Partner module images/endpoints are not implemented or claimed here.
Live M5/M6/M7/M9/M10/M12/M13 integration remains pending; see Phase4 handoff.

## Phase5 current platform work

Added cicd controller and trusted Linux agent/build-daemon infrastructure, not
new product modules. Full inventory requires all eight partner services plus
ingest/evaluate/finetune job images; finetune remains Colab-only. Actual partner
Dockerfiles/manifests are not invented. Full Jenkins mode fails until handoff.
Runtime app objects remain separate from cicd provisioning/build permissions.
