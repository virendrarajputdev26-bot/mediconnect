pipeline {
    agent any
    options { disableConcurrentBuilds(); timestamps() }

    environment {
        ACR = 'ACR_NAME'
        REGISTRY = 'ACR_LOGIN_SERVER'
        IMAGE = "${REGISTRY}/mediconnect:${BUILD_NUMBER}-${JOB_BASE_NAME}"
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Build and test') {
            steps {
                sh '''
                  set -eu
                  docker build -t "$IMAGE" .
                  name="med-test-$BUILD_NUMBER"
                  trap 'docker rm -f "$name" >/dev/null 2>&1 || true' EXIT
                  docker run -d --name "$name" -p 127.0.0.1:18081:8080 "$IMAGE"
                  curl --retry 10 --retry-connrefused --retry-delay 2 -fsS \
                      http://127.0.0.1:18081/health
                '''
            }
        }

        stage('Publish') {
            steps {
                sh 'az login --identity && az acr login -n "$ACR" && docker push "$IMAGE"'
            }
        }

        stage('Dev') {
            steps { sh 'bash deploy.sh med-dev "$IMAGE"' }
        }

        stage('QA') {
            steps { sh 'bash deploy.sh med-qa "$IMAGE"' }
        }

        stage('Approval') {
            steps {
                timeout(time: 15, unit: 'MINUTES') {
                    input 'Promote tested image to production simulation?'
                }
            }
        }

        stage('Prod') {
            steps { sh 'bash deploy.sh med-prod "$IMAGE"' }
        }
    }

    post {
        always { sh 'docker logout "$REGISTRY" || true' }
    }
}
