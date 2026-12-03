# Jenkins readiness checklist (Phase1 planning, not a running instance)

Member1 implementation owner. Full tested controller/agent manifests, plugin pins,
RBAC/credentials and Jenkinsfile arrive in Phase5. Do not count this file as a run.

- Deployment route: separate cicd namespace on the measured scd cluster, or a
  documented second-laptop controller/agent with secure cluster access.
- Trusted Linux build agent: Docker CLI plus a measured builder, git/kubectl,
  registry auth and namespace-scoped deployment credentials. Stock Jenkins alone
  cannot build/push/deploy this inventory. No host Windows kubeconfig paths in Linux.
- Runtime app namespace retains default-deny; CI provisioning uses its own scoped
  egress/credentials. Never open app internet access to fix a build.
- Pipeline branch guard: merged dev integrates; final main release verifies/builds
  exact new main SHA. Member branches are validation-only, never promoted.
- Stages: offline checks -> all images/scans -> SHA push -> staged DB/migration/
  model-import/workload readiness -> authenticated smoke -> archive. Predeploy
  failure stops delivery; postdeploy failure restores previous image set and checks
  health. No false "nothing deployed" after a failed smoke.
- SCM polling and one nightly evaluation trigger on dev; unique K8s Job name,
  wait/logs/results and real baseline comparison required.
- Measure peak build CPU/RAM separately from runtime; one build at a time on16GB.
- Needed handoff from Mahrukh: workflow check names, every image/job Dockerfile,
  retrieval/behavior eval commands and baselines, artifact manifests and resources.

Open: all actual installation/registry/cluster/pipeline runs, credentials, pinned
image/plugin digests and green/failing E06/E07 screenshots. Human-run only.
