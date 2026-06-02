pipeline {
    agent any

    environment {
        DOCKER_IMAGE      = "qasimsaddiquii/fraud-detection"
        DOCKER_TAG        = "${BUILD_NUMBER}"
        MLFLOW_TRACKING_URI = "file:${WORKSPACE}/mlruns"
        DATA_PATH         = "${WORKSPACE}/data/creditcard.csv"
        KUBECONFIG        = "/var/lib/jenkins/.kube/config"
    }

    stages {
        stage('Setup Python Environment') {
            steps {
                sh '''
                    python3 -m venv venv
                    ./venv/bin/pip install --upgrade pip
                    ./venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Download Dataset') {
            steps {
                withCredentials([file(credentialsId: 'kaggle-json', variable: 'KAGGLE_JSON')]) {
                    sh '''
                        mkdir -p /root/.kaggle
                        cp $KAGGLE_JSON /root/.kaggle/kaggle.json
                        chmod 600 /root/.kaggle/kaggle.json
                        mkdir -p data
                        
                        if [ ! -f data/creditcard.csv ]; then
                            ./venv/bin/pip install kaggle --quiet
                            ./venv/bin/kaggle datasets download -d mlg-ulb/creditcardfraud -p data/ --unzip
                        fi
                    '''
                }
            }
        }

        stage('Train Model') {
            steps {
                sh '''
                    ./venv/bin/python src/train.py
                '''
            }
        }

        stage('Test API') {
            steps {
                sh '''
                    ./venv/bin/pytest tests/ -v --tb=short
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh "docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} ."
                sh "docker tag ${DOCKER_IMAGE}:${DOCKER_TAG} ${DOCKER_IMAGE}:latest"
            }
        }

        stage('Push to DockerHub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {
                    sh '''
                        echo $DOCKER_PASS | docker login -u $DOCKER_USER --password-stdin
                        docker push ${DOCKER_IMAGE}:${DOCKER_TAG}
                        docker push ${DOCKER_IMAGE}:latest
                    '''
                }
            }
        }

        stage('Terraform Apply') {
            steps {
                dir('terraform') {
                    sh 'terraform init'
                    sh "terraform apply -auto-approve -var='docker_image=${DOCKER_IMAGE}:${DOCKER_TAG}'"
                }
            }
        }

        stage('Verify Deployment') {
            steps {
                sh '''
                    kubectl rollout status deployment/fraud-detection -n fraud-detection --timeout=120s
                    kubectl get pods -n fraud-detection
                '''
            }
        }
    }

    post {
        success {
            echo '✓ Pipeline completed successfully!'
        }
        failure {
            echo 'X Pipeline failed'
        }
    }
}
                    
