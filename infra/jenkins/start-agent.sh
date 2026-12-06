#!/bin/sh
set -eu
# Secret file avoids putting the agent credential in a shell command line or log.
exec java -Xms64m -Xmx256m -jar /usr/share/jenkins/agent.jar -url http://jenkins:8080/ -webSocket \
  -secret @/run/jenkins-secret/secret -name scd-linux -workDir /home/jenkins/agent
