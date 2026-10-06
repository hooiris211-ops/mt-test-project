pipeline {
    agent any

    environment {
        DINGTALK_TOKEN = "YOUR_DINGTALK_ACCESS_TOKEN_HERE"
        PROJECT_DIR = "/root/mini-order-test"
        PYTHON = "/root/miniconda3/bin/python"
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

        stage('Install') {
            steps {
                echo '===== 安装依赖 ====='
                sh '''
                    cd ${PROJECT_DIR}
                    ${PYTHON} -m pip install -r api_test/requirements.txt
                '''
            }
        }

        stage('Run Normal Tests') {
            steps {
                echo '===== 跑常规用例 ====='
                sh '''
                    cd ${PROJECT_DIR}
                    ${PYTHON} -m pytest -m "not concurrent" -v --alluredir=allure-results --clean-alluredir
                '''
            }
        }

        stage('Run Concurrent Tests') {
            steps {
                echo '===== 跑并发用例 ====='
                sh '''
                    cd ${PROJECT_DIR}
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

        success {
            echo '===== 测试通过，发钉钉通知 ====='
            sh '''
                curl -s -X POST "https://oapi.dingtalk.com/robot/send?access_token=${DINGTALK_TOKEN}" \
                    -H "Content-Type: application/json" \
                    -d "{
                        \\"msgtype\\": \\"markdown\\",
                        \\"markdown\\": {
                            \\"title\\": \\"测试通过\\",
                            \\"text\\": \\"## 测试通过\\\\n项目: ${JOB_NAME}\\\\n构建号: #${BUILD_NUMBER}\\\\n详情: [点击查看](${BUILD_URL})\\"
                        }
                    }" || true
            '''
        }

        failure {
            echo '===== 测试失败，发钉钉告警 ====='
            sh '''
                curl -s -X POST "https://oapi.dingtalk.com/robot/send?access_token=${DINGTALK_TOKEN}" \
                    -H "Content-Type: application/json" \
                    -d "{
                        \\"msgtype\\": \\"markdown\\",
                        \\"markdown\\": {
                            \\"title\\": \\"测试失败\\",
                            \\"text\\": \\"## 测试失败\\\\n项目: ${JOB_NAME}\\\\n构建号: #${BUILD_NUMBER}\\\\n详情: [点击查看](${BUILD_URL})\\"
                        }
                    }" || true
            '''
        }
    }
}