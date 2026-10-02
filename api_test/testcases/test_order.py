"""
订单用例。

⚠️ 这是一个模板示例（仅保留 test_create_order_success 1 个示范）。
   自己加新用例时，按这个测试函数复制即可。

X-Mock-Mode 用法：调用 service 时传 mock_mode 参数，可控制下游桩服务（库存桩 / 支付桩）的响应模式。
"""
from __future__ import annotations

import pytest

from api_test.utils.assert_util import assert_code


@pytest.mark.smoke
def test_create_order_success(order_service, token):
    """
    创建订单成功（正常模式）。

    X-Mock-Mode=normal：库存桩正常锁定，支付桩正常创建。
    """
    resp = order_service.create_order(
        token=token["token"],
        user_id=token["user_id"],
        product_id=101,
        quantity=1,
        mock_mode="success",
    )
    assert_code(resp, expected=0)
    assert resp["data"]["order_id"] is not None


