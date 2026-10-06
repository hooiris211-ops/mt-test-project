pipeline {
    agent any

    environment {
        PYTHON = "/opt/miniconda3/bin/python"
        DINGTALK_TOKEN = "a0d639cf52972d672167b37f2647d56fd81d6f85c34a695062100b4b34b53026"
    }

    tools {
        jdk 'jdk21'
        allure 'allure'
    }

    parameters {
        choice(name: 'TEST_SUITE',
               choices: ['full', 'smoke', 'regression', 'order', 'payment', 'concurrent'],
               description: '''选择要执行的用例集：
- full: 全量测试（常规+并发分两批）
- smoke: 冒烟测试
- regression: 回归测试（排除并发）
- order: 订单模块
- payment: 支付模块
- concurrent: 并发测试''')
        string(name: 'PYTEST_EXTRA',
               defaultValue: '-v',
               description: '额外的 pytest 参数（如 -v、-s、--reruns 2）')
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

        stage('Run Tests') {
            steps {
                script {
                    def markerMap = [
                        'smoke': 'smoke',
                        'regression': 'not concurrent',
                        'order': 'order',
                        'payment': 'payment',
                        'concurrent': 'concurrent'
                    ]

                    echo "当前选择: ${params.TEST_SUITE}"
                    echo "额外参数: ${params.PYTEST_EXTRA}"

                    if (params.TEST_SUITE == 'full') {
                        sh """
                            cd ${WORKSPACE}
                            ${PYTHON} -m pytest -m "not concurrent" ${params.PYTEST_EXTRA} \
                                --alluredir=allure-results-normal --clean-alluredir
                        """
                        sh """
                            cd ${WORKSPACE}
                            ${PYTHON} -m pytest -m "concurrent" ${params.PYTEST_EXTRA} \
                                --alluredir=allure-results-concurrent --clean-alluredir
                        """
                    } else {
                        def marker = markerMap[params.TEST_SUITE]
                        sh """
                            cd ${WORKSPACE}
                            ${PYTHON} -m pytest -m "${marker}" ${params.PYTEST_EXTRA} \
                                --alluredir=allure-results-normal --clean-alluredir
                        """
                    }
                }
            }
        }
    }

    post {
        always {
            echo '===== 生成 Allure 报告 ====='
            script {
                def resultPaths = []
                if (fileExists('allure-results-normal')) {
                    resultPaths.add([path: 'allure-results-normal'])
                }
                if (fileExists('allure-results-concurrent')) {
                    resultPaths.add([path: 'allure-results-concurrent'])
                }

                if (resultPaths.size() > 0) {
                    allure includeProperties: false,
                           jdk: '',
                           results: resultPaths
                }
            }
            archiveArtifacts artifacts: 'allure-results-*/**/*', allowEmptyArchive: true
        }

        success {
            echo '===== 测试通过，发钉钉通知 ====='
            sh '''
                curl -s -X POST "https://oapi.dingtalk.com/robot/send?access_token=${DINGTALK_TOKEN}" \\
                    -H "Content-Type: application/json" \\
                    -d "{
                        \\"msgtype\\": \\"markdown\\",
                        \\"markdown\\": {
                            \\"title\\": \\"测试通过\\",
                            \\"text\\": \\"## 测试通过\\\\n- 项目: ${JOB_NAME}\\\\n- 用例集: ${params.TEST_SUITE}\\\\n- 构建号: #${BUILD_NUMBER}\\\\n- 详情: [点击查看](${BUILD_URL})\\"
                        }
                    }" || true
            '''
        }

        failure {
            echo '===== 测试失败，发钉钉告警 ====='
            sh '''
                curl -s -X POST "https://oapi.dingtalk.com/robot/send?access_token=${DINGTALK_TOKEN}" \\
                    -H "Content-Type: application/json" \\
                    -d "{
                        \\"msgtype\\": \\"markdown\\",
                        \\"markdown\\": {
                            \\"title\\": \\"测试失败\\",
                            \\"text\\": \\"## 测试失败\\\\n- 项目: ${JOB_NAME}\\\\n- 用例集: ${params.TEST_SUITE}\\\\n- 构建号: #${BUILD_NUMBER}\\\\n- 详情: [点击查看](${BUILD_URL})\\"
                        }
                    }" || true
            '''
        }
    }
    }
}