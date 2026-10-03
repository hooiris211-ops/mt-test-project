"""
订单用例。

⚠️ 这是一个模板示例（仅保留 test_create_order_success 1 个示范）。
   自己加新用例时，按这个测试函数复制即可。

X-Mock-Mode 用法：调用 service 时传 mock_mode 参数，可控制下游桩服务（库存桩 / 支付桩）的响应模式。
"""
from __future__ import annotations

import pytest
import allure

from api_test.utils.assert_util import assert_code



@pytest.mark.parametrize("product_id,quantity,mock_mode,expected_code", [
    (101, 1, "success", 0), (102, 5, "success", 0),
    (101, 1, "insufficient", 1001),], ids=["正常下单", "多数量下单", "库存不足"])
@pytest.mark.smoke
def test_create_order(order_service, token, product_id, quantity, mock_mode, expected_code):
    resp = order_service.create_order(
        token=token["token"],
        user_id=token["user_id"],
        product_id=product_id,
        quantity=quantity,
        mock_mode=mock_mode,
    )
    assert_code(resp, expected=expected_code)
    if resp["code"] == 0:
        assert "order_id" in resp["data"]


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


def test_query_order_not_exist(order_service, token):
    """
    示例 4：查询不存在的订单。

    流程：order_service.query_order() → 断言 code=3001
    """
    resp = order_service.query_order(token=token["token"], order_id="AAAAA")
    assert_code(resp, expected=3001)
    assert "订单不存在" in resp["msg"]


def test_inventory_insufficient(order_service, token):
    """
    异常用例：库存不足时下单失败。

    X-Mock-Mode=insufficient：模拟库存桩返回库存不足。
    断言：code=1001，msg 提示库存不足。
    """
    resp = order_service.create_order(
        token=token["token"],
        user_id=token["user_id"],
        product_id=101,
        quantity=1,
        mock_mode="insufficient",
    )
    assert_code(resp, expected=1001)
    assert "库存不足" in resp["msg"]
