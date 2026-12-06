# Phase5 human runbook

Status: IN_PROGRESS. User authorized Phase5 after merging PR11. Do not run this
whole document at once. The assistant will guide one checkpoint at a time; stop
on the first error. All installs, Git, Docker, Jenkins and Kubernetes actions are
human-run. Keep credentials out of chat/screenshots. Existing app data stays.

## Source and first Jenkins bootstrap

Use the child SCD-Project repository. Review/commit Phase5 files on member-1,
then set $scdCiTag from that source commit. Keep the earlier app image tag
e38a4b0e9e06 for the working Phase4 release until a new app release is verified.
Jenkins CI images and application images have distinct tags/purposes.

```powershell
Set-Location 'C:\Users\PC\Desktop\5th Semester\Software Construction and Development\Project\SCD-Project'
```

```powershell
$scdCiTag = git rev-parse --short=12 HEAD
```

Open Docker Desktop and wait for the engine. Stop Compose, preserving volumes:

```powershell
docker compose stop
```

```powershell
.\scripts\build-jenkins.ps1 -Tag $scdCiTag
```

The two CI images install pinned top-level plugins/tool versions. This first
build needs Internet access and can take several minutes. It does not start
Jenkins. Stop on a missing image/plugin/dependency; report the first failure.
Resolved transitive plugin versions and base-image digests must still be frozen
from this actual build before claiming a reproducible final setup.

```powershell
minikube start -p scd
```

```powershell
minikube -p scd image load "scd/jenkins-controller:$scdCiTag"
```

```powershell
minikube -p scd image load "scd/jenkins-agent:$scdCiTag"
```

```powershell
.\scripts\render-jenkins.ps1 -Tag $scdCiTag
```

```powershell
kubectl --context scd apply -f artifacts/jenkins-rendered.yaml --dry-run=server
```

```powershell
kubectl --context scd apply -f artifacts/jenkins-rendered.yaml
```

Agent is intentionally zero replicas until its Jenkins connection credential
exists. Controller has no executors or mounted Kubernetes service-account token.

```powershell
kubectl --context scd -n cicd rollout status deployment/jenkins --timeout=360s
```

```powershell
kubectl --context scd -n cicd get pods,svc,pvc
```

In a separate terminal kept open:

```powershell
kubectl --context scd -n cicd port-forward svc/jenkins 8081:8080
```

Open http://localhost:8081. Retrieve the initial administrator password privately:

```powershell
kubectl --context scd -n cicd exec deploy/jenkins -- cat /var/jenkins_home/secrets/initialAdminPassword
```

Do not send that output or include it in a screenshot. Complete the setup wizard,
create your own admin account, retain security/CSRF protections, and use the
preinstalled plugins rather than an unreviewed "upgrade all". Controller executors
remain0. Actual controller startup, plugin compatibility and resource use must
be observed; manifests alone are not a working Jenkins installation.

## Connect the trusted Linux agent

Manage Jenkins -> Nodes -> New Node: name scd-linux, permanent agent,1executor,
remote root /home/jenkins/agent, label scd-linux. Launch by connecting the agent
to the controller. Use WebSocket; no public inbound agent port is exposed.
Copy the node's private agent secret, then run:

```powershell
.\scripts\create-ci-secret.ps1 -Kind Agent
```

Paste it only into the hidden prompt. The script refuses to overwrite an existing
Secret. Do not copy the whole launch command or expose the token in chat.

```powershell
kubectl --context scd -n cicd scale deployment/jenkins-agent --replicas=1
```

```powershell
kubectl --context scd -n cicd rollout status deployment/jenkins-agent --timeout=360s
```

Verify scd-linux is Online in Jenkins. There is one trusted build executor and a
pod-local Docker-in-Docker daemon. Only the builder sidecar is privileged, in
cicd, with no host Docker socket or hostPath mount. Its Docker API binds to
127.0.0.1 inside that pod, not an exposed Service. This is a trusted merged-code
builder, not an environment for arbitrary/unreviewed PR code.

## Credentials, pipeline job and first validation build

After a reviewed/deferred-review-arrangement member-1->dev platform PR is merged,
configure Pipeline from SCM for the repository's dev branch and root Jenkinsfile.
Use the same repository URL as this project; do not make a member-branch job on
the credentialed agent. Use a separate main SCM job only for the final Phase7
release. Do not configure a duplicate cron/poll trigger in the UI: Jenkinsfile
sets dev polling and one nightly timer; main has none.

Initial Build with Parameters: VALIDATION_ONLY=true, NEGATIVE_TEST=false,
MODE=owned-replay. This must pass actual Python/UI checks; no registry/deployment
credential is needed for a validation-only build. Jenkins syntax/linter and
actual stage execution are not verified by reading the Jenkinsfile. Capture the
actual green job/stages/test reports; record build URL/number/exact source SHA.

Next run VALIDATION_ONLY=true, NEGATIVE_TEST=true, MODE=owned-replay. The actual
SHA gate must reject its deliberately invalid input before any push/deploy.
Capture E07/stopped delivery stage and cause. Return NEGATIVE_TEST=false and
verify green again (E06). A real failing path must not be shown as successful.

For delivery, add Jenkins Username/Password credential scd-ghcr: GitHub username
and token with the necessary GHCR package-write access. Keep it private. Create
the application's pull credential separately using a read-capable GHCR token:

```powershell
.\scripts\create-ci-secret.ps1 -Kind RegistryPull
```

Bootstrap CI access to the existing application UI before automated delivery:

```powershell
kubectl --context scd -n idea-validator apply -f k8s/base/ci-access.yaml
```

In Jenkins run VALIDATION_ONLY=false, NEGATIVE_TEST=false, MODE=owned-replay.
All images must build and scan before any are pushed. A high/critical finding
fails promotion; fix it rather than suppressing the gate to obtain green.
Registry pull, image digest, actual staged rollout and authenticated smoke/SSE
must pass. Keep artifacts/ci reports in Jenkins, not fabricated local evidence.

The pipeline first snapshots the previous release's pod specs/configs/services/
policies, never Secrets or volume contents. A post-apply failure restores those
and checks old-release health. It cleans newly introduced non-storage resources,
never deletes PVCs or downgrades migrations. Database/model changes therefore
must be backward-compatible. Failure remains red even when recovery succeeds.
Initial unknown/unverified environments must be manually bootstrapped and verified.

## Measurements, SSE, policy and controlled rollback

Human workload: run normal Validate/Discover/profile/history journeys in another
window while collecting actual samples; include startup and build/model peaks in
separate runs. No sample report or resource limit has been invented or applied.

```powershell
.\scripts\sample-resources.ps1 -WorkloadNotes 'Owned replay: repeated Validate and Discover; no real model loaded'
```

```powershell
.\scripts\sample-resources.ps1 -Namespace cicd -WorkloadNotes 'One real Jenkins validation/image build; record its build number'
```

Inspect HPA/metrics and the actual ingress path:

```powershell
kubectl --context scd -n idea-validator get hpa
```

```powershell
kubectl --context scd -n idea-validator top pods
```

Use a dedicated Windows terminal for port-forward, separate from Minikube tunnel:

```powershell
kubectl --context scd -n idea-validator port-forward svc/ui 8080:80
```

Then in a project terminal (Compose remains stopped):

```powershell
.\.venv\Scripts\python.exe -m scripts.smoke_http --base-url http://localhost:8080/api --verify-sse
```

This performs real authenticated smoke and explicitly disconnects/reconnects SSE
using Last-Event-ID, rather than inferring SSE from polling-driven UI updates.
Test ingress at http://127.0.0.1 separately while minikube tunnel is running.

Policy diagnostic, ONLY when both same-destination tests and M5 exist:

```powershell
kubectl --context scd -n idea-validator exec deploy/orchestrator -- python -m scd_shared.netcheck --url https://api.github.com --timeout 5
```

Expected nonzero with DNS working and connection denied. M5's image must include
the shared diagnostic, then run:

```powershell
kubectl --context scd -n idea-validator exec deploy/tools -- python -m scd_shared.netcheck --url https://api.github.com --timeout 5
```

Expected reachable at the same destination. Two failures are not policy proof.
Shared diagnostic module path scd_shared.netcheck is the actual package path;
partner acknowledgement is pending for the appendix's earlier src.netcheck alias.
Normal provider calls still use M5; this explicit human test is not a bypass.

Controlled rollout/rollback needs two genuinely built compatible SHA image sets
and the previous-release snapshot, plus storage/headroom. Do not invent a bad
image tag or delete pods as rollback evidence. After an actual successful dev
delivery, use a reviewed isolated failure demonstration/parameterized test job,
verify restoration and rerun green. Retain old images and forward-compatible DB.

## Full modules, nightly and final main release

Full mode requires config/member-2-platform.json, both humans' acknowledgement,
every Dockerfile/service/job/manifest, actual model/snapshot artifacts and a
reviewed Python gate command. See handoff. Missing items fail before deployment.
Finetuning runs in the agreed Colab route; the laptop cluster must not schedule
GPU training as a fake CPU Job. Scorer startup/resources must use real measurements.

Nightly dev delivery uses a real unique evaluation Job, waits for completion,
collects its structured report and checks baseline/dataset identity, case counts,
minimum metrics and maximum harmful errors. Baseline is not fabricated. While
VALIDATION_ONLY=true, scheduled nightly attempts fail with an explicit disabled
gate rather than pretending evaluation ran. Once partner data and actual full
evaluation are verified, change the trusted job's checked-in defaults deliberately
to enable nightly full evaluation; keep only one timer. This is still pending.

Final main release is Phase7 work. Main seed/replay release is rejected. Both
humans approve the accepted dev SHA and the actual new main merge SHA. Store
that JSON as Jenkins secret-file credential scd-final-release-approval; never try
to commit a file containing its own future Git SHA. Main job binds it privately
and verifies the exact checkout. Do not create/fabricate it during Phase5.

## Fresh clone / evidence / stopping

On a separate clean machine, clone the shared repository, use the agreed dev
commit, create the Python environment/install requirements-dev.lock, npm ci,
follow Phase4 bootstrap for the first known-good app release, create private
Secrets and then follow this bootstrap. Do not clone over this existing repo or
delete its data. Stock Jenkins lacks the required build tooling; use this agent.

Save E06/E07/E08/E09/E10/E11/E24 as their actual actions occur, in your separate
local folder as agreed. Record real source/image/plugin revisions, metrics,
failure causes and Jenkins build IDs. Until the instance/builds/registry/rollout/
rollback/nightly/policy/resources are observed, Phase5 remains IN_PROGRESS.
Phase6 needs separate explicit approval after the Phase5 gate review.

## Opt-in controlled replay rollback demonstration (Phase6 addition)

This is human-run and still pending. First commit and merge the checked source
into dev through the member PR. Keep the previous verified owned replay release
and images available; preserve its storage and use compatible forward-only schema.

1. In scd-dev, run Build with Parameters with VALIDATION_ONLY=true,
   NEGATIVE_TEST=false, ROLLBACK_DEMO=false and MODE=owned-replay. Jenkins must load
   the new Jenkinsfile before the new parameter appears. This validates source;
   a Docker mypy result does not validate Groovy or the running Jenkins pipeline.
2. Confirm the previous release is verified and passes authenticated smoke. The
   next dev checkout must have a different full SHA and built image set. If this
   exact SHA is already deployed, use the next genuine compatible source change;
   do not forge a bad image, reset history or delete working data. The preflight
   rejects a missing/unverified prior receipt or the same release before apply.
3. Run delivery with VALIDATION_ONLY=false, NEGATIVE_TEST=false,
   ROLLBACK_DEMO=true and MODE=owned-replay. Do not enable nightly or full mode.
   Expect an intentional RED result after the attempted release passes smoke.
4. Inspect archived delivery.json: controlled_failure must be true,
   failed_phase must be controlled_postdeploy_gate, and rollback must be PASS.
   Check the previous and attempted SHAs/images, rollback-attempted-smoke.json,
   rollback-restored-smoke.json and rollback-restored-release.json. The restored
   verified receipt/images and explicit persistent-claim references must match.
   A red icon alone is not success evidence. If recovery fails, stop and diagnose;
   do not blindly rerun, delete PVCs or downgrade the database.
5. Run a separate normal delivery with ROLLBACK_DEMO=false and the other delivery
   settings unchanged, and retain its GREEN result and authenticated smoke.

The demonstration proves only what the observed artifacts support. It does not
prove database content backup/restore, volume UID identity, real model quality or
full/live acceptance. Actual Jenkins execution and source/image checks may still
find failures; no successful recovery is claimed before seeing those results.
