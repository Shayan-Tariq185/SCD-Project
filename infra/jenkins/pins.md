# Jenkins bootstrap pins and verification boundary

Prepared2026-12-05/06. Not yet built/installed by the human.

Controller2.580.3-jdk21 is the LTS version shown on the official
[Jenkins download page](https://www.jenkins.io/download/). Bootstrap follows the
[official Docker](https://www.jenkins.io/doc/book/installing/docker/) and
[Kubernetes documentation](https://www.jenkins.io/doc/book/installing/kubernetes/),
with namespace-scoped app RBAC rather than their broad sample cluster-admin role.

Direct plugin pins are workflow-aggregator608.v67378e9d3db_1,
git5.11.0, credentials-binding728.v902a_273b_8947,
lockable-resources1615.vda_dd7556473b_, junit1455.v5c1b_eed56292.
Sources: [Pipeline](https://plugins.jenkins.io/workflow-aggregator/),
[Git](https://plugins.jenkins.io/git/releases/),
[credential binding](https://plugins.jenkins.io/credentials-binding/),
[locks](https://plugins.jenkins.io/lockable-resources/),
[JUnit compatibility](https://plugins.jenkins.io/junit/healthscore/).
JUnit's current newest release requires newer weekly Jenkins, so it is not used
with this LTS. Pinning versions is preparation, not a verified compatibility or
security scan result. Record the actual plugin resolver/build output and the
complete transitive plugin list before freezing the final controller image.

Agent tool stages pin existing project Python3.12.14/Node26.13.1,
Docker29.9.3/kubectl1.36.1 and Trivy0.76.0; remoting image3355.v388858a_47b_33-20-jdk21.
Sources for additional tool versions: [official Docker agents release](https://github.com/jenkinsci/docker-agents/releases/tag/3355.v388858a_47b_33-20),
[Trivy changelog](https://github.com/aquasecurity/trivy/blob/main/CHANGELOG.md).
Base references use version tags at this bootstrap checkpoint. Actual pulled
RepoDigests and resolved Debian package revisions still need human capture/freeze.
The final setup is not fully immutable until that freeze has been verified.

Human records controller/agent image IDs after build and their registry digests
after push. Manage Jenkins -> Plugins lists actual installed dependencies; retain
that version list and rebuild with a complete reviewed plugin lock for final
reproduction. Never publish admin/agent/registry credentials as "version evidence".

Pipeline behavior reference: [Jenkins Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/).
Static tests cannot validate installed plugins, Jenkins Groovy parsing, agent
connection, credentials, registry access, green/failing builds or actual rollback.
Those remain explicit Phase5 human verification tasks.
