pipeline {
  agent any

  environment {
    IMAGE_NAME = "myacr.azurecr.io/genai-rag-app:${env.BUILD_NUMBER}"
    REGISTRY = "myacr.azurecr.io"
    DATABRICKS_HOST = credentials('DATABRICKS_HOST')   // set in Jenkins credentials
    DATABRICKS_TOKEN = credentials('DATABRICKS_TOKEN')
  }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
    }

    stage('Unit Tests') {
      steps {
        sh 'python -m pytest app/tests -q'
      }
    }

    stage('Build Docker') {
      steps {
        sh "docker build -t ${env.IMAGE_NAME} -f docker/Dockerfile ."
      }
    }

    stage('Push to ACR') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'ACR_CREDENTIALS', usernameVariable: 'ACR_USER', passwordVariable: 'ACR_PWD')]) {
          sh "echo \$ACR_PWD | docker login ${env.REGISTRY} -u \$ACR_USER --password-stdin"
          sh "docker push ${env.IMAGE_NAME}"
        }
      }
    }

    stage('Deploy to VM') {
      steps {
        withCredentials([sshUserPrivateKey(credentialsId: 'SSH_VM', keyFileVariable: 'SSH_KEY', usernameVariable: 'SSH_USER')]) {
          sh "ssh -i ${SSH_KEY} -o StrictHostKeyChecking=no ${SSH_USER}@your-remote-host 'docker pull ${env.IMAGE_NAME} && docker rm -f genai_rag_app || true && docker run -d --name genai_rag_app -v /opt/genai/model:/data/model -p 80:8000 ${env.IMAGE_NAME}'"
        }
      }
    }

    stage('Trigger Databricks Job') {
      steps {
        script {
          // call Databricks REST API to trigger job that creates index/artifacts
          sh """
          curl -X POST ${DATABRICKS_HOST}/api/2.1/jobs/run-now \
            -H "Authorization: Bearer ${DATABRICKS_TOKEN}" \
            -H "Content-Type: application/json" \
            -d '{"job_id": <YOUR_JOB_ID>}' 
          """
        }
      }
    }
  }

  post {
    success {
      echo 'Deployed successfully'
    }
    failure {
      echo 'Pipeline failed'
    }
  }
}
