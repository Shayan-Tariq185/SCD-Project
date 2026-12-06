# Jenkins Phase5 setup

Status: prepared, not yet a running/verified instance. Updated2026-12-06.

Controller and trusted agent run in separate cicd namespace on the scd cluster.
The controller has0executors/no cluster token. One Linux agent builds against a
pod-local Docker daemon, uses namespace-scoped app RBAC and has no Secret-read
or cluster-admin role. No host Docker socket is mounted. The builder sidecar is
privileged; keep it restricted to reviewed trusted dev/main SCM jobs.

- [Human setup/runbook](../../docs/phase-5-runbook.md)
- [Pins and official sources](pins.md)
- [Partner platform contract](../../docs/handoffs/member-1-phase-05.md)
- [Teaching/demo notes](../../docs/demo/member-1/phase-05.md)
- [Current checklist](../../docs/progress/member-1-phase-05-checklist.md)

Human builds source-tagged controller/agent images, imports them into Minikube,
renders/apply manifests, completes local setup wizard and privately creates the
agent credential. Agent replicas initially0. A local8081port-forward exposes the
controller only for setup; no public webhook/agent port is needed.

Jenkinsfile defaults validation-only. Delivery builds/scans all images before
push and records actual registry digests. It verifies the prior release, stages
migrations/import/workloads, waits, checks authenticated HTTP/SSE and archives
reports. Failure after apply restores previous specs/configs/policies and keeps
the build red. No data/PVC deletion or migration downgrade. Nightly full dev
Job/baseline and final-main credential gates reject missing/replay/stale inputs.

The complete transitive plugin/base-image digest lock, actual instance/plugin
syntax, image scans, green/failing/recovery builds, registry and resource behavior
remain human verification. Partner full modules/baselines and policy review are
still pending. Six owned replay images do not equal full project acceptance.
