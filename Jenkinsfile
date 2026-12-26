pipeline {
    agent any

    environment {
        DOCKERHUB_USER   = 'ashir1046102'
        IMAGE_NAME       = 'task-manager'
        IMAGE_TAG        = "${BUILD_NUMBER}"
        CONTAINER_NAME   = 'task-app'
        AZURE_TENANT_ID  = '0ac0c72a-7f74-402c-8c7c-2c67b5affbe4'
        AZURE_SUB_ID     = 'b3ce1af6-a9d6-4aff-a173-6dab60131289'
        AZURE_RG         = 'task-manager-rg'
        AZURE_APP_NAME   = 'task-manager-ashir-2026'
        AZURE_URL        = 'https://task-manager-ashir-2026-hbh4ahbqguh5h3at.eastasia-01.azurewebsites.net'
    }

    stages {
        // 1. Source Code Checkout
        stage('1. Source Code Checkout') {
            steps {
                checkout scm
                sh 'echo "Checked out commit: $(git rev-parse --short HEAD)"'
            }
        }

        // 2. Dependency Installation
        stage('2. Dependency Installation') {
            steps {
                sh 'python3 -m venv venv'
                sh '. venv/bin/activate && pip install --no-cache-dir -r requirements.txt'
            }
        }

        // 3. Build (Validate application syntax)
        stage('3. Build') {
            steps {
                sh '. venv/bin/activate && python3 -m py_compile app.py'
            }
        }

        // 4. Testing (Automated application tests)
        stage('4. Testing') {
            steps {
                sh '. venv/bin/activate && pytest test_app.py -v'
            }
        }

        // 5. Docker Build
        stage('5. Docker Build') {
            steps {
                sh 'docker build -t $DOCKERHUB_USER/$IMAGE_NAME:$IMAGE_TAG -t $DOCKERHUB_USER/$IMAGE_NAME:latest .'
            }
        }

        // 6. Image Publishing
        stage('6. Image Publishing') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-credentials', usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
                    sh 'echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin'
                    sh 'docker push $DOCKERHUB_USER/$IMAGE_NAME:$IMAGE_TAG'
                    sh 'docker push $DOCKERHUB_USER/$IMAGE_NAME:latest'
                }
            }
        }

        // 7. Deployment to Microsoft Azure
        stage('7. Deployment to Azure') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'azure-creds',
                        usernameVariable: 'AZURE_CLIENT_ID',
                        passwordVariable: 'AZURE_CLIENT_SECRET'
                    ),
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_PASS'
                    )
                ]) {
                    sh '''
                        az login --service-principal \
                          -u "$AZURE_CLIENT_ID" \
                          -p "$AZURE_CLIENT_SECRET" \
                          --tenant "$AZURE_TENANT_ID"
                        az account set --subscription "$AZURE_SUB_ID"
                        az webapp config container set \
                          --name "$AZURE_APP_NAME" \
                          --resource-group "$AZURE_RG" \
                          --docker-custom-image-name "$DOCKERHUB_USER/$IMAGE_NAME:$IMAGE_TAG" \
                          --docker-registry-server-url "https://index.docker.io/v1/" \
                          --docker-registry-server-user "$DOCKER_USER" \
                          --docker-registry-server-password "$DOCKER_PASS"
                        az webapp restart \
                          --name "$AZURE_APP_NAME" \
                          --resource-group "$AZURE_RG"
                    '''
                }
            }
        }

        // 8. Verification
        stage('8. Verification') {
            steps {
                // Local container verification
                sh 'docker rm -f verify-app || true'
                sh 'docker run -d --name verify-app $DOCKERHUB_USER/$IMAGE_NAME:$IMAGE_TAG'
                sh 'sleep 5'
                sh 'IP=$(docker inspect -f "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}" verify-app); curl -f http://$IP:5000 || (docker logs verify-app && exit 1)'
                sh 'docker stop verify-app && docker rm verify-app'

                // Azure public endpoint verification (allow time to pull new image and restart)
                sh 'sleep 40'
                sh 'curl -f $AZURE_URL/api/health || (echo "Azure health check failed" && exit 1)'
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
        }
    }
}