// 这是模板文件，完整 pipeline，无 TODO（triggers / token 需你替换占位值）
pipeline {
    agent any

    environment {
        // TODO: 替换为实际钉钉机器人 Access Token
        DINGTALK_TOKEN = "YOUR_DINGTALK_ACCESS_TOKEN_HERE"
        ALLURE_REPORT_URL = "http://jenkins.example.com/job/${JOB_NAME}/allure"
    }

    triggers {
        // 每天北京时间 10:00 执行一次
        cron('H 10 * * *')
    }

    stages {
        stage('Checkout') {
            steps {
                echo '拉取代码...'
                checkout scm
                // 或: git branch: 'main', url: 'https://github.com/xxx/xxx.git'
            }
        }

        stage('Install') {
            steps {
                echo '安装依赖...'
                sh '''
                    cd api_test
                    python -m pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Start Services') {
            steps {
                echo '启动被测服务 & 桩服务...'
                // 后台启动三个服务进程
                sh '''
                    cd api_test
                    # 启动被测服务（后台）
                    uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level warning &
                    # 启动桩服务
                    uvicorn mock.inventory_service:app --host 0.0.0.0 --port 8001 --log-level warning &
                    uvicorn mock.payment_service:app --host 0.0.0.0 --port 8002 --log-level warning &
                    # 等待服务就绪
                    sleep 5
                '''
            }
        }

        stage('Run Tests') {
            steps {
                echo '执行测试用例...'
                sh '''
                    cd api_test
                    pytest testcases/ -v -s --alluredir=./allure-results
                '''
            }
        }

        stage('Allure Report') {
            steps {
                echo '生成 Allure 报告...'
                script {
                    allureCommand = 'allure generate ./api_test/allure-results -o ./allure-report --clean'
                    sh "${allureCommand}"
                    allureResultsExist = fileExists './allure-results'
                    if (allureResultsExist) {
                        echo "Allure 报告生成完成，请访问: ${ALLURE_REPORT_URL}"
                    }
                }
            }
        }
    }

    post {
        always {
            echo '清理测试环境...'
            sh '''
                pkill -f "uvicorn app.main:app" || true
                pkill -f "uvicorn mock.inventory_service:app" || true
                pkill -f "uvicorn mock.payment_service:app" || true
            '''
            // 归档 allure 结果
            archiveArtifacts artifacts: 'api_test/allure-results/**/*', allowEmptyArchive: true
        }

        success {
            echo '测试成功，发送通知...'
            // TODO: 替换 DINGTALK_TOKEN 为实际机器人 Access Token
            sh '''
                curl -s -X POST "https://oapi.dingtalk.com/robot/send?access_token=${DINGTALK_TOKEN}" \
                    -H "Content-Type: application/json" \
                    -d "{
                        \"msgtype\": \"markdown\",
                        \"markdown\": {
                            \"title\": \"✅ mini-order-test 自动化测试通过\",
                            \"text\": \"## ✅ 测试通过\\n项目: ${JOB_NAME}\\n构建号: #${BUILD_NUMBER}\\n触发: ${BUILD_URL}\\n报告: [Allure](${ALLURE_REPORT_URL})\"
                        }
                    }"
            '''
        }

        failure {
            echo '测试失败，发送告警...'
            // TODO: 替换 DINGTALK_TOKEN 为实际机器人 Access Token
            sh '''
                curl -s -X POST "https://oapi.dingtalk.com/robot/send?access_token=${DINGTALK_TOKEN}" \
                    -H "Content-Type: application/json" \
                    -d "{
                        \"msgtype\": \"markdown\",
                        \"markdown\": {
                            \"title\": \"❌ mini-order-test 自动化测试失败\",
                            \"text\": \"## ❌ 测试失败\\n项目: ${JOB_NAME}\\n构建号: #${BUILD_NUMBER}\\n触发: ${BUILD_URL}\\n请查看日志定位问题。\"
                        }
                    }"
            '''
        }
    }
}
