FROM jenkins/jenkins:2.580.3-jdk21
COPY infra/jenkins/plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt --latest=false
# Preserve exact resolved transitive plugin files in this image; human freezes its RepoDigest.
COPY infra/jenkins/00-executors.groovy /usr/share/jenkins/ref/init.groovy.d/00-executors.groovy
ENV JAVA_OPTS="-Xms128m -Xmx512m"
