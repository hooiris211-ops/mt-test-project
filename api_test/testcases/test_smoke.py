"""
冒烟测试示例（仅保留 1 个示范用例）。

⚠️ 这是一个模板示例（仅保留 test_login_success 1 个示范）。
   自己加新用例时，按 test_login_success 这个测试函数复制即可：
   - 改函数名、函数参数
   - 内部改用对应的 service

服务依赖（fixture）由 conftest.py 提供：
  - auth_service / order_service / payment_service / inventory_service
  - token（已登录的 dict，含 token / user_id）
"""
from __future__ import annotations

import pytest
import allure
from api_test.utils.assert_util import assert_code


# @pytest.mark.smoke
@pytest.mark.smoke
def test_login_success(auth_service):
    """
    示例 1：登录接口，验证 token 到手。

    流程：auth_service.login() → 断言 code=0 / token / user_id 存在
    """
    resp = auth_service.login(username="user01", password="123456")
    assert_code(resp, expected=0)
    assert resp["data"]["token"] == "token_1_user01"
    assert resp["data"]["user_id"] == 1


@pytest.mark.smoke
@allure.feature("桩单测模块")
@allure.story("桩服务响应")
def test_lock_inventory_success(inventory_service):
    """
    示例 2：桩服务单测接口，桩服务响应。

    流程：inventory_service.lock_inventory() → 断言 code=0 / token / user_id 存在
    """
    resp = inventory_service.lock_inventory(product_id=101, quantity=2, mock_mode="success")
    assert_code(resp, expected=0)
    assert resp["msg"] == "库存锁定成功"
    assert resp["data"]["locked"] is True, f"库存未锁定成功，响应：{resp}"
    assert resp["data"]["product_id"] == 101


@pytest.mark.smoke
@allure.feature("订单模块")
@allure.story("查询订单详情")
def test_query_order_detail(order_service, token):
    """
    示例 3：查询订单状态。

    流程：order_service.query_order() → 断言 code=0 / token / order_id，status正确
    """
    resp = order_service.query_order(token=token["token"], order_id="ord_ee22ac0c453e41f0", mock_mode="success")
    assert_code(resp, expected=0)
    assert resp["msg"] == "查询成功"
    assert resp["data"]["order_id"] == "ord_ee22ac0c453e41f0", f"实际订单号:ord_ee22ac0c453e41f0,预期{resp['order_id']}"
    assert resp["data"]["status"] == "PENDING_PAYMENT"
