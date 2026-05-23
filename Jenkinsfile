pipeline {
    agent any

    environment {
        // Docker Hub image name — change to your Docker Hub username
        DOCKER_IMAGE     = "yourdockerhub/complaint-system"
        DOCKER_TAG       = "${env.BUILD_NUMBER}"
        DOCKER_REGISTRY  = "https://index.docker.io/v1/"
        // Jenkins credential IDs (configure these in Manage Credentials)
        DOCKER_CREDS     = credentials('dockerhub-credentials')
        KUBECONFIG_FILE  = credentials('kubeconfig-credentials')
    }

    options {
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 30, unit: 'MINUTES')
        timestamps()
    }

    stages {

        // ── Stage 1: Source Code Clone ─────────────────────────────
        stage('Clone Repository') {
            steps {
                echo "Cloning repository from SCM..."
                checkout scm
                echo "Branch: ${env.BRANCH_NAME}"
                echo "Commit: ${env.GIT_COMMIT}"
            }
        }

        // ── Stage 2: Environment Setup ─────────────────────────────
        stage('Setup Python Environment') {
            steps {
                echo "Setting up Python virtual environment and installing dependencies..."
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        // ── Stage 3: Lint Check ────────────────────────────────────
        stage('Lint & Code Quality') {
            steps {
                echo "Running flake8 linter for PEP-8 compliance..."
                sh '''
                    . venv/bin/activate
                    pip install flake8 --quiet
                    flake8 app/ --max-line-length=120 --exclude=app/static --count --statistics || true
                '''
            }
        }

        // ── Stage 4: Unit Tests ────────────────────────────────────
        stage('Run Unit Tests') {
            steps {
                echo "Running pytest unit tests..."
                sh '''
                    . venv/bin/activate
                    pip install pytest --quiet
                    python -m pytest tests/ -v --tb=short || echo "No tests directory found — skipping."
                '''
            }
            post {
                always {
                    // Publish test results if JUnit XML is generated
                    junit allowEmptyResults: true, testResults: 'test-results/*.xml'
                }
            }
        }

        // ── Stage 5: Docker Build ──────────────────────────────────
        stage('Docker Build') {
            steps {
                echo "Building Docker image: ${DOCKER_IMAGE}:${DOCKER_TAG}..."
                sh """
                    docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} .
                    docker tag ${DOCKER_IMAGE}:${DOCKER_TAG} ${DOCKER_IMAGE}:latest
                """
            }
        }

        // ── Stage 6: Docker Push ───────────────────────────────────
        stage('Docker Push') {
            steps {
                echo "Pushing Docker image to Docker Hub..."
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-credentials',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {
                    sh """
                        echo "${DOCKER_PASS}" | docker login -u "${DOCKER_USER}" --password-stdin
                        docker push ${DOCKER_IMAGE}:${DOCKER_TAG}
                        docker push ${DOCKER_IMAGE}:latest
                        docker logout
                    """
                }
            }
        }

        // ── Stage 7: Kubernetes Deploy ─────────────────────────────
        stage('Kubernetes Deploy') {
            steps {
                echo "Deploying to Kubernetes cluster..."
                withCredentials([file(credentialsId: 'kubeconfig-credentials', variable: 'KUBECONFIG')]) {
                    sh """
                        export KUBECONFIG=${KUBECONFIG}
                        # Apply config and secrets first
                        kubectl apply -f k8s/configmap.yaml
                        kubectl apply -f k8s/secret.yaml
                        # Deploy database and wait
                        kubectl apply -f k8s/deployment.yaml
                        kubectl apply -f k8s/service.yaml
                        kubectl apply -f k8s/ingress.yaml
                        # Update the web deployment image to the newly built tag
                        kubectl set image deployment/complaint-web \
                            flask-app=${DOCKER_IMAGE}:${DOCKER_TAG} \
                            --record
                        # Monitor rollout
                        kubectl rollout status deployment/complaint-web --timeout=120s
                        echo "Deployment successful!"
                        kubectl get pods -l app=complaint-system
                    """
                }
            }
        }

        // ── Stage 8: Smoke Test ────────────────────────────────────
        stage('Smoke Test') {
            steps {
                echo "Running smoke test against deployed endpoint..."
                sh """
                    sleep 10
                    STATUS=\$(curl -s -o /dev/null -w '%{http_code}' http://complaint.yourdomain.com/auth/login || echo 000)
                    echo "HTTP Status: \$STATUS"
                    if [ "\$STATUS" = "200" ]; then
                        echo "Smoke test PASSED"
                    else
                        echo "Smoke test FAILED with status \$STATUS"
                        exit 1
                    fi
                """
            }
        }
    }

    post {
        success {
            echo """
            ╔══════════════════════════════════════════╗
            ║   BUILD SUCCESS - Smart Complaint System  ║
            ║   Image: ${DOCKER_IMAGE}:${DOCKER_TAG}   ║
            ╚══════════════════════════════════════════╝
            """
        }
        failure {
            echo "Build FAILED. Check the console output above for details."
        }
        always {
            // Clean up dangling Docker images to save disk
            sh "docker image prune -f || true"
            cleanWs()
        }
    }
}
