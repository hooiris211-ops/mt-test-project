# TODO: 补全并发测试用例（需要 pytest-xdist）
# 建议用例:
#   test_concurrent_order_creation    - 多用户同时下单，验证库存不超卖
#   test_concurrent_payment            - 同一订单多次支付，验证幂等性
# 使用 @pytest.mark.concurrent 标记，运行时加 -n auto 参数
