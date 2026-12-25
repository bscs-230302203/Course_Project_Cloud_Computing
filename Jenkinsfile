pipeline {
    agent any

    environment {
        DOCKERHUB_USER = 'ashir1046102'
        IMAGE_NAME     = 'task-manager'
        IMAGE_TAG      = "${BUILD_NUMBER}"
        CONTAINER_NAME = 'task-app'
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
                echo 'Deploying to Azure App Service (will update once Azure target is ready in Step 9/10)'
                // Example for Azure App Service when ready:
                // sh 'az webapp config container set --name <app-name> --resource-group <rg> --docker-custom-image-name $DOCKERHUB_USER/$IMAGE_NAME:$IMAGE_TAG'
            }
        }

        // 8. Verification (Fixed: use container internal IP on port 5000)
        stage('8. Verification') {
            steps {
                sh 'docker rm -f verify-app || true'
                sh 'docker run -d --name verify-app $DOCKERHUB_USER/$IMAGE_NAME:$IMAGE_TAG'
                sh 'sleep 5'
                sh 'IP=$(docker inspect -f "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}" verify-app); curl -f http://$IP:5000 || (docker logs verify-app && exit 1)'
                sh 'docker stop verify-app && docker rm verify-app'
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
        }
    }
}