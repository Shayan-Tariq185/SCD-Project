// Trusted SCM jobs only: dev integration and separately configured final main release.
pipeline {
  agent { label 'scd-linux' }
  options {
    skipDefaultCheckout(true)
    disableConcurrentBuilds()
    timeout(time: 90, unit: 'MINUTES')
    buildDiscarder(logRotator(numToKeepStr: '15', artifactNumToKeepStr: '10'))
  }
  parameters {
    booleanParam(name: 'VALIDATION_ONLY', defaultValue: true, description: 'No images pushed, deployment or nightly job')
    booleanParam(name: 'NEGATIVE_TEST', defaultValue: false, description: 'Fail the actual SHA gate before promotion; dev validation-only job')
    booleanParam(name: 'ROLLBACK_DEMO', defaultValue: false, description: 'Dev owned-replay only: intentional post-smoke failure and verified recovery; build stays red')
    choice(name: 'MODE', choices: ['owned-replay', 'full'], description: 'Replay never counts as full/live acceptance')
  }
  environment {
    PYTHONPATH = '.'
    PYTHONDONTWRITEBYTECODE = '1'
    NODE_OPTIONS = '--max-old-space-size=512'
  }
  stages {
    stage('Checkout exact SCM revision') {
      steps {
        deleteDir()
        script {
          def checkoutVars = checkout scm
          env.SCD_BRANCH = checkoutVars.GIT_BRANCH?.replaceFirst('^(refs/remotes/)?origin/', '')
          if (!(env.SCD_BRANCH in ['dev', 'main'])) {
            error('Only trusted dev/main SCM jobs run on the credentialed build agent')
          }
          env.SCD_DELIVERY_MODE = params.MODE
          env.SCD_ROLLBACK_DEMO = params.ROLLBACK_DEMO ? 'true' : 'false'
          // SCM polling belongs only to dev. One timer, not duplicate UI schedules.
          properties([pipelineTriggers(env.SCD_BRANCH == 'dev' ? [pollSCM('H/5 * * * *'), cron('TZ=Asia/Karachi\nH 2 * * *')] : [])])
          env.SCD_NIGHTLY = currentBuild.getBuildCauses('hudson.triggers.TimerTrigger$TimerTriggerCause').isEmpty() ? 'false' : 'true'
        }
      }
    }
    stage('Branch and promotion guard') {
      steps {
        script {
          if (env.SCD_NIGHTLY == 'true' && params.VALIDATION_ONLY) {
            error('Nightly evaluation is not enabled while the job is validation-only; real partner baseline/handoff still required')
          }
          def guardCommand = "python -m scripts.platform_delivery guard --mode ${params.MODE} ${params.VALIDATION_ONLY ? '--validation-only' : ''}"
          if (env.SCD_BRANCH == 'main') {
            withCredentials([file(credentialsId: 'scd-final-release-approval', variable: 'SCD_RELEASE_APPROVAL_FILE')]) { sh guardCommand }
          } else { sh guardCommand }
          if (params.NEGATIVE_TEST && (!params.VALIDATION_ONLY || env.SCD_BRANCH != 'dev')) {
            error('Negative test is restricted to validation-only dev builds')
          }
        }
      }
    }
    stage('Offline checks') {
      steps {
        sh 'mkdir -p artifacts/ci'
        sh 'python -m ruff check contracts scd_shared services eval tests scripts/platform_delivery.py scripts/smoke_http.py'
        sh 'python -m pytest -q --junitxml=artifacts/ci/backend-tests.xml'
        sh 'python -m mypy --no-incremental --cache-dir=/tmp/scd-mypy'
        sh 'npm ci --prefix services/ui'
        sh 'npm test --prefix services/ui -- --run'
        sh 'npm run build --prefix services/ui'
      }
    }
    stage('Intentional validation failure') {
      when { expression { params.NEGATIVE_TEST } }
      steps { sh 'python -m scripts.platform_delivery negative --validation-only' }
    }
    stage('Partner full predeploy gates') {
      when { expression { !params.VALIDATION_ONLY && params.MODE == 'full' } }
      steps {
        script {
          if (env.SCD_BRANCH == 'main') {
            withCredentials([file(credentialsId: 'scd-final-release-approval', variable: 'SCD_RELEASE_APPROVAL_FILE')]) {
              sh 'python -m scripts.platform_delivery predeploy --mode full'
            }
          } else { sh 'python -m scripts.platform_delivery predeploy --mode full' }
        }
      }
    }
    stage('Build, scan, SHA push and delivery') {
      when { expression { !params.VALIDATION_ONLY && env.SCD_NIGHTLY != 'true' } }
      steps {
        lock(resource: 'scd-cluster-delivery') {
          script {
          def bindings = [usernamePassword(credentialsId: 'scd-ghcr', usernameVariable: 'SCD_REGISTRY_USER', passwordVariable: 'SCD_REGISTRY_TOKEN')]
          if (env.SCD_BRANCH == 'main') { bindings.add(file(credentialsId: 'scd-final-release-approval', variable: 'SCD_RELEASE_APPROVAL_FILE')) }
          withCredentials(bindings) {
            sh '''#!/bin/sh
set -eu
set +x
export DOCKER_CONFIG="$(mktemp -d /tmp/scd-docker-auth.XXXXXX)"
cleanup_registry_auth() {
  scd_exit=$?
  trap - EXIT
  python -c "import os, shutil; shutil.rmtree(os.environ['DOCKER_CONFIG'])"
  exit "$scd_exit"
}
trap cleanup_registry_auth EXIT
printf '%s' "$SCD_REGISTRY_TOKEN" | docker login ghcr.io --username "$SCD_REGISTRY_USER" --password-stdin
python -m scripts.platform_delivery images --mode "$MODE"
python -m scripts.platform_delivery deploy --mode "$MODE"
'''
          }
          }
        }
      }
    }
    stage('Nightly dev evaluation and baseline comparison') {
      when { expression { env.SCD_NIGHTLY == 'true' } }
      steps {
        lock(resource: 'scd-cluster-delivery') {
          sh 'python -m scripts.platform_delivery nightly --mode full'
        }
      }
    }
  }
  post {
    always {
      junit testResults: 'artifacts/ci/backend-tests.xml', allowEmptyResults: true
      archiveArtifacts artifacts: 'artifacts/ci/*.json,artifacts/ci/*.xml', allowEmptyArchive: true, fingerprint: true
    }
  }
}
