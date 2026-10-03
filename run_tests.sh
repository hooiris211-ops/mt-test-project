#!/bin/bash
# 用法: ./run_tests.sh -m smoke
#       ./run_tests.sh -m payment -v

set -e   # 出错就停止

# 1. 跑 pytest，生成 allure 数据
pytest "$@" --alluredir=allure-results --clean-alluredir

# 2. 生成静态报告到 allure-report/
allure generate allure-results -o allure-report --clean

# 3. 打开浏览器
allure open allure-report