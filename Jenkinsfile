pipeline {
    agent any

    environment {
        PYTHON = "/opt/miniconda3/bin/python"
    }

    tools {
        jdk 'jdk21'
        allure 'allure'
    }

    triggers {
        cron('H 10 * * *')
    }

    stages {
        stage('Checkout') {
            steps {
                echo '===== 拉取最新代码 ====='
                checkout scm
            }
        }

        stage('Prepare .env') {
            steps {
                echo '===== 生成 .env 文件 ====='
                sh '''
                    cat > ${WORKSPACE}/.env << 'ENVEOF'
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=MiniOrder#2026
DB_NAME=mini_order_test

BASE_URL=http://localhost:8000
INVENTORY_URL=http://localhost:8001
PAYMENT_URL=http://localhost:8002

ENV=dev
ENVEOF
                    cat ${WORKSPACE}/.env
                '''
            }
        }

        stage('Install') {
            steps {
                echo '===== 安装依赖 ====='
                sh '''
                    cd ${WORKSPACE}
                    ${PYTHON} -m pip install -r api_test/requirements.txt
                '''
            }
        }

        stage('Run Normal Tests') {
            steps {
                echo '===== 跑常规用例 ====='
                sh '''
                    cd ${WORKSPACE}
                    ${PYTHON} -m pytest -m "not concurrent" -v --alluredir=allure-results --clean-alluredir
                '''
            }
        }

        stage('Run Concurrent Tests') {
            steps {
                echo '===== 跑并发用例 ====='
                sh '''
                    cd ${WORKSPACE}
                    ${PYTHON} -m pytest -m concurrent -v --alluredir=allure-results
                '''
            }
        }
    }

    post {
        always {
            echo '===== 生成 Allure 报告 ====='
            allure includeProperties: false,
                   jdk: '',
                   results: [[path: 'allure-results']]

            archiveArtifacts artifacts: 'allure-results/**/*', allowEmptyArchive: true
        }
    }
}