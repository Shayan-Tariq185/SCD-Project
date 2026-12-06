# Member1 Phase05 demo notes

Date:2026-12-06. Status:IN_PROGRESS. Phase5 explicitly authorized; PR11 merged
and member-1 synchronized per human report. No Phase6 approval. Runtime evidence
below is limited to what has actually been supplied, not what files promise.

## 1. What this adds and why

Phase4 proved our owned workflows using synthetic replay. Phase5 prepares
repeatable delivery and measurements: a separate Jenkins controller/build agent,
registry image delivery, staged Kubernetes rollout, authenticated smoke/SSE,
rollback, nightly comparison and diagnostics. Full partner deployment stays gated
until actual runnable services/jobs/model/snapshot/evaluation handoffs exist.

## 2. Starting situation and current behavior

Six owned images already ran on Compose and Minikube at e38a4b0e9e06, including
restart recovery and browser replay. A Python type-check container is not a
Jenkins instance. We added a real controller/agent setup definition, but its
build/install/credentials/jobs have not yet been observed. Docker/Jenkins/cluster
operations remain human-run; independent offline implementation can proceed.

Jenkins dev job checks the exact remote branch SHA, runs offline checks, builds
and scans every selected image before pushing, records registry digests, renders
those images and deploys in stages. The known-good release is checked first.
After apply, it waits for actual readiness and authenticated smoke/SSE. A later
failure restores prior pod specs/config/services/policies and verifies recovery;
the failed build remains red. Storage is preserved and migrations are never
automatically reversed. Main seed and member-branch deployments are rejected.

## 3. Files and function walkthroughs

| File | Purpose |
|---|---|
| Jenkinsfile | Trusted dev/main jobs, serialized delivery, timeouts, retention, validation failure, nightly gate |
| infra/jenkins | Pinned bootstrap controller/agent definitions, separated build daemon, RBAC/network/storage |
| scd_shared/platform.py | Offline inventory, exact-SHA/approval/full-report and nightly comparison gates |
| scd_shared/delivery.py | Staged delivery state and rollback semantics, testable without Kubernetes |
| scripts/platform_delivery.py | Human/Jenkins executor; never invoked by assistant tests |
| scripts/smoke_http.py | Real authenticated HTTP and explicit SSE reconnect diagnostic |
| scripts/sample-resources.ps1 / resources.py | Actual metrics capture and offline provisional recommendations |
| scd_shared/netcheck.py | Explicit human network-policy diagnostic, separate from normal M5 traffic |
| config/platform.json | Full inventory and missing partner handoff/baseline contracts |
| scripts/build-jenkins/render-jenkins/create-ci-secret | Human bootstrap helpers; no silent credential overwrite |

The Jenkins controller has0executors and no mounted cluster token. Its single
trusted agent has namespace-scoped deployment permissions and no Secret read or
cluster-admin. Only its pod-local builder is privileged; no host Docker socket
or hostPath is mounted. Application pods do not get CI's network/build privileges.

## 4. Kubernetes objects in our app, with a worked example

Deployment keeps gateway/profile/agents/UI running and rolls new images out.
StatefulSet gives PostgreSQL a stable identity; PVC retains its database after
pod replacement. Service gives stable internal DNS/ports; Ingress routes the
host request to UI, which forwards /api to gateway. ConfigMap carries URLs and
verdict rules; Secret carries private passwords or pull credentials. Job runs a
bounded migration/import/evaluation once; CronJob schedules ingestion without
overlap. HPA uses observed gateway CPU relative to its request. NetworkPolicy
denies unintended connections and allows DNS/dependencies; M5 enforces domains.

Example: a proposed four-validator batch needs4requests, and Phase4 reserves them
atomically before dispatch. Jenkins does something analogous at delivery scope:
one lock prevents two jobs changing the same cluster concurrently. It checks
every image before pushing, and checks readiness before declaring a release.
A failed smoke cannot be made green merely because Kubernetes accepted the YAML.

If an actual sample later shows40MiB peak for a container, the current reporting
heuristic suggests50MiB provisional request and70MiB provisional limit. That is
an explanation of the formula, not a measured result. Startup, model/build peaks,
node headroom and workload scope still need real samples and human review. The
report never applies limits automatically or claims these values prove capacity.

## 5. Checks actually run and next human checks

The full offline checkpoint passed127tests, including20platform cases. After
adding renderer-digest and SSE reconnect cases, the final focused platform suite
passed22tests. These exercise guards, provenance, resource parsing and simulated
failure/recovery; no infrastructure commands are invoked by those fakes.
Human Linux mypy reported60sourcefiles without errors. PowerShell syntax parser
reported0errors. Final offline counts/check details are maintained in
docs/progress/phase-05-local-checks.json; do not substitute these for Jenkins runs.
Existing non-failing Starlette/httpx warning remains recorded.

Next: human source review/commit, CI image builds, controller startup, private
agent registration, Jenkins syntax validation and green/negative/green builds.
Then actual registry delivery, smoke/SSE, controlled compatible rollback, resource
samples, policy pair, manual scheduled Job and real nightly baseline comparison.
Do not run all setup commands at once; follow phase-5-runbook.md step by step.

## 6. Limits, dependencies and failure handling

No partner images, KB/model-import jobs, model PVC measurements, live acceptance
reports, ingestion schedule or nightly baseline were invented. Full mode fails
when these are absent. A declaration of fine-tuned provenance still needs actual
artifact/trace verification in the integrated system. Colab training must not be
silently run as an unbounded CPU Job on the laptop. Default resource values and
CI memory limits are provisional until measured on this machine.

Bootstrap version tags/top-level plugin pins are prepared; actual base-image
digests, transitive plugin lock and Debian tool versions must be captured/frozen.
Jenkins Groovy/plugin behavior and registry credentials are not validated by
Python tests. Nightly is explicitly disabled/failing while validation-only;
it cannot count a synthetic replay as real model evaluation. The same dataset
hash/case accounting and real baseline are required before comparing metrics.

A rollback restores the previous tested workload/configuration, not database
history or deleted data. It relies on forward-compatible migrations/artifacts
and retained old images. Failure to recover remains FAILED. Deleting pods only
restarts the current desired image; it does not restore the previous release.

## 7. Questions and answers

1. Why both Actions and Jenkins? Partner Actions validate PRs; Jenkins delivers merged trusted dev code.
2. Why not build on the controller? Separate trusted tooling/resources from Jenkins state and UI.
3. Why registry digests? A SHA-shaped tag alone can still be overwritten; digest identifies the bytes.
4. Why a separate cicd namespace? Build downloads must not widen normal application egress.
5. Why wait for Jobs? Creating a migration/evaluation object does not mean it succeeded.
6. Why might HPA show unknown? Metrics need a working metrics-server and CPU requests; unknown is not proof.
7. Why does a recovered build stay red? Delivery failed even if users were restored to a healthy old version.
8. Why keep main at its seed? Final release waits for both humans and the exact approved main merge SHA.
9. Why not commit that future SHA in its own approval file? Git's SHA depends on the file; use a private post-merge Jenkins credential.

## 8. Commit-to-cluster story and demo sequence

Explain the intended chain: member change -> actual Actions checks -> agreed
review/merge into dev -> Jenkins checks exact SHA -> build/scan/push image set ->
digest-pinned render -> staged migrations/import -> rollout/readiness ->
authenticated smoke/SSE -> archived evidence. Deferred dev batch review is the
explicit user/partner arrangement, not a claim of already performed PR review.
Main's separate final job has no nightly trigger and requires both approvals.

Human demo: show one successful Jenkins validation, the deliberately failing SHA
gate with delivery stopped, and the restored green run. Show actual image digest,
deployment revision, readiness, persistent data, measured CPU/RAM/HPA and a paired
network test where M5 succeeds but non-M5 is blocked. Then show controlled
compatible rollback and real nightly Job/report once partner prerequisites exist.
Capture E06-E11/E24 at the actual actions. Keep the known-good demo release.

## 9. Gate and stop

Jenkins owned-replay delivery subsequently finished SUCCESS at
aae21b439d78b5de2352a5b10643fe5b5124cf98. All six image scan gates, GHCR pushes,
rendering, staged delivery and configured authenticated workflow/SSE checks ran
successfully. The console also confirms 129 backend tests and mypy on 60 files.
Detailed receipt downloads remain to be collected. This is owned synthetic replay;
partner live integration, controlled rollback proof and full nightly evaluation
remain separate. See docs/evidence/phase-05-jenkins-delivery-success.json.

The subsequent validation returned to SUCCESS on the same dev commit, with 129
backend tests, mypy on 60 files, 19 UI tests, lint and production UI build passing.
The green -> intentional failure -> green sequence is now observed. It covers
validation and pre-delivery rejection, not an actual image promotion or rollback.

The human also ran NEGATIVE_TEST=true on the same dev commit. All checks passed
before the intentional invalid-SHA guard raised GateError and Jenkins ended
FAILURE (exit 1). Delivery and nightly stages were skipped due to that failure.
This demonstrates a failed gate prevents subsequent delivery; rollback after an
actual deployment remains separate. See phase-05-jenkins-negative.json in evidence.

Actual Jenkins validation subsequently passed at dev commit
052aba99fa33957c4d372931e5f14110646d37e1: lint, 129 backend tests, mypy on
60 source files, 19 UI tests and UI typecheck/production build. npm reported zero
vulnerabilities. Validation-only delivery and nightly stages were skipped as
intended. The supplied console log does not identify its build number. Evidence:
docs/evidence/phase-05-jenkins-validation.json. Negative and restored-green runs
remain pending; this green validation is not a full delivery acceptance result.

Observed bootstrap checkpoint (2026-12-06): controller 1/1 and agent 2/2 Running;
the scd-linux node connected after the human replaced its incorrect credential.
The dind listener conflict was fixed by explicitly passing dockerd before its
arguments. Build #1 checked out dev at 917d860e9935f08eb815689f81cc1ab9fc8b0f81
but failed before checks because the pipeline read an unpopulated branch
environment variable. The fix reads the checkout return map; a real rerun is
still required. See docs/evidence/phase-05-jenkins-bootstrap.json.

Phase5 remains IN_PROGRESS until actual Jenkins/registry/rollout/recovery/nightly,
full-module persistence/policy and resource evidence are observed or explicitly
unresolved. Local files do not make a missing CI instance complete. Mahrukh owns
her service/job/evaluation/Actions handoff and policy review, not Member1's laptop
troubleshooting. Screenshots stay in the agreed separate local folder until final
copy. Stop for the user's explicit transition approval before Phase6.
