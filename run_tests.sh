#!/bin/bash
set -e

if [ $# -eq 0 ]; then
    # 无参数 → 跑全量（常规并行 + 并发串行）
    echo "===== 跑常规用例（并行）====="
    pytest -n auto -m "not concurrent" -v --alluredir=allure-results --clean-alluredir

    echo ""
    echo "===== 跑并发用例（串行）====="
    pytest -m concurrent -v --alluredir=allure-results
else
    # 有参数 → 按参数跑（比如 -m smoke）
    pytest "$@" --alluredir=allure-results --clean-alluredir
fi

# 生成报告
allure generate allure-results -o allure-report --clean

# 打开浏览器
allure open allure-report