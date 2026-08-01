// Jenkinsfile
// Complete CI/CD for OpenShift Sandbox

pipeline {
    agent any

    environment {
        // App config
        APP_NAME      = "flask-cicd-app"
        NAMESPACE     = "murthychiluka-dev"

        // OpenShift config
        OC_SERVER     = "https://api.sandbox-m2.ll9k.p1.openshiftapps.com:6443"

        // GitHub config
        GITHUB_REPO   = "https://github.com/murthychiluka/openshift-cicd.git"

        // Notification
        SLACK_CHANNEL = "#openshift-cicd"
    }

    options {
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 30, unit: 'MINUTES')
        disableConcurrentBuilds()
        timestamps()
    }

    stages {

        // ─────────────────────────────
        // STAGE 1: Checkout
        // ─────────────────────────────
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    env.GIT_COMMIT_SHORT = sh(
                        script: 'git rev-parse --short HEAD',
                        returnStdout: true
                    ).trim()
                    env.VERSION = "1.0.${env.BUILD_NUMBER}-${env.GIT_COMMIT_SHORT}"
                }
                echo "========================================="
                echo "Branch:  ${env.BRANCH_NAME}"
                echo "Commit:  ${env.GIT_COMMIT_SHORT}"
                echo "Version: ${env.VERSION}"
                echo "========================================="
            }
        }

        // ─────────────────────────────
        // STAGE 2: Unit Tests
        // ─────────────────────────────
        stage('Unit Tests') {
            steps {
                sh '''
                    pip3 install -r requirements.txt
                    python3 -m pytest tests/ \
                        -v \
                        --junitxml=test-results.xml \
                        --cov=. \
                        --cov-report=xml:coverage.xml
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true,
                          testResults: 'test-results.xml'
                }
            }
        }

        // ─────────────────────────────
        // STAGE 3: Code Quality
        // ─────────────────────────────
        stage('Code Quality') {
            parallel {
                stage('Lint') {
                    steps {
                        sh '''
                            pip3 install flake8
                            flake8 app.py \
                                --max-line-length=120 \
                                --ignore=E501 \
                                || true
                        '''
                    }
                }
                stage('Security') {
                    steps {
                        sh '''
                            pip3 install bandit safety
                            bandit -r app.py || true
                            safety check \
                                -r requirements.txt \
                                || true
                        '''
                    }
                }
            }
        }

        // ─────────────────────────────
        // STAGE 4: Login to OpenShift
        // ─────────────────────────────
        stage('OpenShift Login') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'openshift-token',
                        variable: 'OC_TOKEN'
                    )
                ]) {
                    sh """
                        # Login to OpenShift
                        oc login \
                            --token=${OC_TOKEN} \
                            --server=${OC_SERVER} \
                            --insecure-skip-tls-verify=true

                        # Switch to project
                        oc project ${NAMESPACE}

                        # Verify login
                        oc whoami
                        echo "Logged into OpenShift! ✅"
                    """
                }
            }
        }

        // ─────────────────────────────
        // STAGE 5: Apply OpenShift
        //          Configurations
        // ─────────────────────────────
        stage('Apply OpenShift Config') {
            steps {
                sh """
                    # Apply all OpenShift configs
                    echo "Applying ImageStream..."
                    oc apply -f openshift/imagestream.yaml \
                        -n ${NAMESPACE}

                    echo "Applying ConfigMap..."
                    oc apply -f openshift/configmap.yaml \
                        -n ${NAMESPACE}

                    echo "Applying Secret..."
                    oc apply -f openshift/secret.yaml \
                        -n ${NAMESPACE}

                    echo "Applying BuildConfig..."
                    oc apply -f openshift/buildconfig.yaml \
                        -n ${NAMESPACE}

                    echo "Applying DeploymentConfig..."
                    oc apply -f openshift/deploymentconfig.yaml \
                        -n ${NAMESPACE}

                    echo "Applying Service..."
                    oc apply -f openshift/service.yaml \
                        -n ${NAMESPACE}

                    echo "Applying Route..."
                    oc apply -f openshift/route.yaml \
                        -n ${NAMESPACE}

                    echo "All configs applied! ✅"
                """
            }
        }

        // ─────────────────────────────
        // STAGE 6: Build on OpenShift
        // ─────────────────────────────
        stage('OpenShift Build') {
            steps {
                sh """
                    echo "Starting OpenShift build..."

                    # Start build with version label
                    oc start-build ${APP_NAME} \
                        --from-dir=. \
                        --follow \
                        --wait \
                        -n ${NAMESPACE} \
                        -e APP_VERSION=${VERSION}

                    echo "Build completed! ✅"

                    # Tag image with version
                    oc tag \
                        ${APP_NAME}:latest \
                        ${APP_NAME}:${VERSION} \
                        -n ${NAMESPACE}

                    echo "Image tagged as ${VERSION} ✅"
                """
            }
        }

        // ─────────────────────────────
        // STAGE 7: Verify Deployment
        // ─────────────────────────────
        stage('Verify Deployment') {
            steps {
                sh """
                    echo "Waiting for deployment..."

                    # Wait for rollout
                    oc rollout status \
                        dc/${APP_NAME} \
                        -n ${NAMESPACE} \
                        --timeout=5m

                    echo "Deployment successful! ✅"

                    # Show running pods
                    echo "Running pods:"
                    oc get pods \
                        -l app=${APP_NAME} \
                        -n ${NAMESPACE}
                """
            }
        }

        // ─────────────────────────────
        // STAGE 8: Get Route URL
        // ─────────────────────────────
        stage('Get App URL') {
            steps {
                script {
                    env.APP_URL = sh(
                        script: """
                            oc get route ${APP_NAME} \
                                -n ${NAMESPACE} \
                                -o jsonpath='{.spec.host}'
                        """,
                        returnStdout: true
                    ).trim()
                    echo "App URL: https://${env.APP_URL}"
                }
            }
        }

        // ─────────────────────────────
        // STAGE 9: Smoke Tests
        // ─────────────────────────────
        stage('Smoke Tests') {
            steps {
                sh """
                    echo "Running smoke tests..."

                    # Wait for app to be ready
                    sleep 10

                    # Test home endpoint
                    echo "Testing home endpoint..."
                    curl -f https://${APP_URL}/ || exit 1

                    # Test health endpoint
                    echo "Testing health endpoint..."
                    curl -f https://${APP_URL}/health || exit 1

                    # Test ready endpoint
                    echo "Testing ready endpoint..."
                    curl -f https://${APP_URL}/ready || exit 1

                    # Test tasks endpoint
                    echo "Testing tasks endpoint..."
                    curl -f https://${APP_URL}/tasks || exit 1

                    echo "All smoke tests passed! ✅"
                """
            }
        }

        // ─────────────────────────────
        // STAGE 10: Update Version
        // ─────────────────────────────
        stage('Update Version Label') {
            steps {
                sh """
                    # Update app version in ConfigMap
                    oc patch configmap ${APP_NAME}-config \
                        -n ${NAMESPACE} \
                        --type merge \
                        -p '{"data":{"APP_VERSION":"${VERSION}"}}'

                    echo "Version updated to ${VERSION} ✅"
                """
            }
        }
    }

    // ─────────────────────────────────
    // POST ACTIONS
    // ─────────────────────────────────
    post {
        always {
            echo "Pipeline finished!"
            sh """
                # Show final status
                oc get all \
                    -l app=${APP_NAME} \
                    -n ${NAMESPACE} \
                    || true
            """
            cleanWs()
        }

        success {
            echo "✅ Pipeline SUCCESS!"
            slackSend(
                channel: env.SLACK_CHANNEL,
                color: 'good',
                message: """
                    ✅ *OpenShift Deployment SUCCESS*
                    App:     ${env.APP_NAME}
                    Version: ${env.VERSION}
                    Branch:  ${env.BRANCH_NAME}
                    URL:     https://${env.APP_URL}
                    Build:   #${env.BUILD_NUMBER}
                """
            )
        }

        failure {
            echo "❌ Pipeline FAILED!"
            sh """
                # Show failed pods for debugging
                oc get pods \
                    -l app=${APP_NAME} \
                    -n ${NAMESPACE} \
                    || true

                # Show events
                oc get events \
                    -n ${NAMESPACE} \
                    --sort-by='.lastTimestamp' \
                    | tail -20 \
                    || true
            """
            slackSend(
                channel: env.SLACK_CHANNEL,
                color: 'danger',
                message: """
                    ❌ *OpenShift Deployment FAILED*
                    App:    ${env.APP_NAME}
                    Branch: ${env.BRANCH_NAME}
                    Build:  #${env.BUILD_NUMBER}
                    URL:    ${env.BUILD_URL}
                    @here Please check!
                """
            )
        }
    }
}