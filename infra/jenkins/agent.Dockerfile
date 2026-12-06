FROM jenkins/agent:3355.v388858a_47b_33-20-jdk21 AS remoting
FROM node:26.13.1-bookworm AS node
FROM docker:29.9.3-cli AS dockercli
FROM registry.k8s.io/kubectl:v1.36.1 AS kubectl
FROM ghcr.io/aquasecurity/trivy:0.76.0 AS scanner
FROM python:3.12.14-bookworm
COPY --from=remoting /opt/java/openjdk /opt/java/openjdk
COPY --from=remoting /usr/share/jenkins/agent.jar /usr/share/jenkins/agent.jar
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
COPY --from=dockercli /usr/local/bin/docker /usr/local/bin/docker
COPY --from=dockercli /usr/local/libexec/docker/cli-plugins/ /usr/local/libexec/docker/cli-plugins/
COPY --from=kubectl /bin/kubectl /usr/local/bin/kubectl
COPY --from=scanner /usr/local/bin/trivy /usr/local/bin/trivy
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates && rm -rf /var/lib/apt/lists/* \
    && ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && groupadd --gid 1000 jenkins && useradd --uid 1000 --gid jenkins --create-home jenkins
COPY requirements-dev.lock /tmp/requirements-dev.lock
RUN python -m pip install --no-cache-dir -r /tmp/requirements-dev.lock
COPY infra/jenkins/start-agent.sh /usr/local/bin/start-scd-agent
RUN chmod 755 /usr/local/bin/start-scd-agent
ENV JAVA_HOME=/opt/java/openjdk PATH="/opt/java/openjdk/bin:${PATH}" DOCKER_HOST=tcp://127.0.0.1:2375
RUN java -version && node --version && npm --version && docker --version && kubectl version --client=true && trivy --version
WORKDIR /home/jenkins/agent
USER 1000:1000
ENTRYPOINT ["/usr/local/bin/start-scd-agent"]
