# Member1 Phase5 platform handoff

Date:2026-12-06. Phase5 authorized; PR11 merge and branch sync human-reported.
Status IN_PROGRESS. Jenkins is prepared, not an observed running instance.
Do not edit partner services/jobs or GitHub Actions from this Member1 task.

config/platform.json freezes owned/partner inventory. Existing config/images.json
continues to support the verified six-image local replay path. Full delivery
requires config/member-2-platform.json, which is deliberately absent until a real
handoff is available. No placeholder partner Dockerfiles/manifests were invented.

Required handoff shape (all paths repository-relative; no credentials):

```json
{
  "schema_version": "1",
  "acknowledged_by_both": false,
  "images": [
    {"name":"scouts","dockerfile":"services/scouts/Dockerfile","execution":"service"},
    {"name":"tools","dockerfile":"services/tools/Dockerfile","execution":"service"},
    {"name":"kb","dockerfile":"services/kb/Dockerfile","execution":"service"},
    {"name":"analyst","dockerfile":"services/analyst/Dockerfile","execution":"service"},
    {"name":"validators","dockerfile":"services/validators/Dockerfile","execution":"service"},
    {"name":"scorer","dockerfile":"services/scorer/Dockerfile","execution":"service"},
    {"name":"critic","dockerfile":"services/critic/Dockerfile","execution":"service"},
    {"name":"agentops","dockerfile":"services/agentops/Dockerfile","execution":"service"},
    {"name":"ingest","dockerfile":"jobs/ingestion/Dockerfile","execution":"kubernetes-job"},
    {"name":"evaluate","dockerfile":"jobs/evaluation/Dockerfile","execution":"kubernetes-job"},
    {"name":"finetune","dockerfile":"jobs/finetune/Dockerfile","execution":"colab-job"}
  ],
  "kustomize_directory":"k8s/partner",
  "knowledge_migration_manifest":"k8s/partner/migrate-kb.json",
  "model_import_manifest":"k8s/partner/import-model.json",
  "evaluation_job_manifest":"k8s/partner/evaluate.json",
  "ingestion_cronjob_manifest":"k8s/partner/ingest-cronjob.json",
  "model_manifest":"artifacts/weights/model-manifest.json",
  "snapshot_manifest":"data/snapshot-manifest.json",
  "gate_command":["python","-m","jobs.evaluation.predeploy","--output","artifacts/gates/full.json"]
}
```

This is a proposed interface, not an assertion those paths/modules exist. Partner
acknowledges/adjusts it in a focused contract PR. Runtime resources must label
scd.stage=foundation|migration|knowledge-migration|model-import|application.
All images use scd/name before render, matching inventory. Namespaces are restricted
to idea-validator, no Secrets/cluster RBAC embedded. Supply Services, probes,
measured startup deadlines/resource recommendations, artifact/snapshot hashes,
model/traces PVCs and init/import idempotency. Keep finetune out of laptop-cluster
rendered resources. One-off app and knowledge migrations have separate histories;
replicas do not run migrations on startup. Shared delivery lock serializes jobs.

Only M5 gets explicit runtime external HTTPS egress. Domain/redirect/IP validation
remains inside M5, not a claim that IP-based NetworkPolicy filters hostnames. CI
has a separate cicd policy; don't widen app egress to make package builds work.
Model import uses the approved M5/provisioning route. Review actual policy rules
together, including M3 receipts, M13 outbox, scorer readiness and DNS.

Gate command executes on the trusted Linux Jenkins agent, writes a real report
for that exact SHA in artifacts/gates/full.json. Required checks are retrieval,
behavior,model,budget,security,schema,images, each PASS, mode=live, commit=fullSHA,
model_artifact_sha256=actualhash. No old/replay reports qualify. CI independently
builds/scans all images before pushing; results stay tied to their SHA. The
partner supplies actual evaluation command/code, thresholds and safe structured
outputs; Member1 does not invent passing metrics or modify partner internals.

Nightly evaluation Job manifest is JSON, contains the actual CPU evaluation
entrypoint and reads SCD_EVALUATION_COMMIT. Unique Job names prevent immutable
updates. Its final single log line is a safe JSON summary: kind=
REAL_FULL_EVALUATION,commit,dataset_sha256,cases,metrics. No prompts/credentials.
config/nightly-baseline.json records the same dataset hash/cases plus each metric's
direction=min|max,value,tolerance. Harmful false-GO should be a max metric. Human
review/real measurements must establish the baseline; none is generated here.

Jenkins controller:2.580.3-jdk21, zero executors; trusted agent1executor, pod-local
Docker builder, no host Docker socket or hostPath. Namespace-scoped app RBAC,
no Secret read or cluster-admin. Bootstrap Secrets human-created; registry token
via Jenkins scd-ghcr; app pull Secret registry-auth. Main approval is a separate
secret-file credential for the exact final merge SHA in Phase7.

Pending: actual CI image builds/digests/transitive plugin lock, Jenkins syntax
validation and green/failing paths, registry delivery/recovery, nightly baseline/
CronJob, full module/model persistence, policy proof, resource measurements and
partner acknowledgement/review. See phase-5-runbook.md and phase-05 demo notes.
