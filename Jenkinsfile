pipeline {
  agent any

  options {
    timestamps()
    ansiColor('xterm')
  }

  parameters {
    booleanParam(
      name: 'DEPLOY',
      defaultValue: false,
      description: 'Deploy with docker compose after successful build (main/master only)'
    )
  }

  environment {
    COMPOSE_DOCKER_CLI_BUILD = '1'
    DOCKER_BUILDKIT = '1'
  }

  stages {
    stage('Backend Test') {
      steps {
        dir('backend') {
          sh '''
            python3 -m venv .venv-ci
            . .venv-ci/bin/activate
            pip install --upgrade pip
            pip install -r requirements-dev.txt
            pytest -q
          '''
        }
      }
    }

    stage('Frontend Test') {
      steps {
        dir('frontend') {
          sh '''
            npm ci
            npm run test
          '''
        }
      }
    }

    stage('Frontend Build') {
      steps {
        dir('frontend') {
          sh 'npm run build'
        }
      }
    }

    stage('Docker Build') {
      steps {
        sh 'docker compose build'
      }
    }

    stage('Deploy') {
      when {
        allOf {
          expression { return params.DEPLOY }
          anyOf {
            branch 'main'
            branch 'master'
          }
        }
      }
      steps {
        sh 'docker compose up -d --remove-orphans'
      }
    }
  }

  post {
    always {
      archiveArtifacts artifacts: 'frontend/dist/**', allowEmptyArchive: true
    }
    success {
      echo 'Pipeline completed successfully.'
    }
    failure {
      echo 'Pipeline failed. Check stage logs for details.'
    }
  }
}
