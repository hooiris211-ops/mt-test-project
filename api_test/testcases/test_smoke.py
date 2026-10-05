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
from api_test.utils.decorators import log_time


# @pytest.mark.smoke
@allure.feature("用户模块")
@allure.story("用户登录")
@pytest.mark.smoke
@pytest.mark.parametrize("username,password,expected_code",
                         [("user01", "123456", 0), ("user05", "123456", 401), ("user01", "654321", 401)],
                         ids=["正确的用户名密码", "错误账号", "账号正确 密码错误"])
def test_login(auth_service, username, password, expected_code):
    """
        用户登录测试。

        覆盖 3 种场景：正确账号密码、错误账号、密码错误。
    """
    resp = auth_service.login(username=username, password=password)
    assert_code(resp, expected=expected_code)


@allure.feature("桩单测模块")
@allure.story("桩服务响应")
@pytest.mark.smoke
@log_time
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

#
# @pytest.mark.smoke
# @allure.feature("订单模块")
# @allure.story("查询订单详情")
# def test_query_order_detail(order_service, token):
#     """
#     示例 3：查询订单状态。
#
#     流程：order_service.query_order() → 断言 code=0 / token / order_id，status正确
#     """
#     resp = order_service.query_order(token=token["token"], order_id="ord_ee22ac0c453e41f0", mock_mode="success")
#     assert_code(resp, expected=0)
#     assert resp["msg"] == "查询成功"
#     assert resp["data"]["order_id"] == "ord_ee22ac0c453e41f0", f"实际订单号:ord_ee22ac0c453e41f0,预期{resp['order_id']}"
#     assert resp["data"]["status"] == "PENDING_PAYMENT"
