"""
冒烟测试：覆盖登录、下单、锁库存、支付、回调、查单这条主链路。

服务依赖（fixture）由 conftest.py 提供：
  - auth_service / order_service / payment_service / inventory_service
  - token（已登录的 dict，含 token / user_id）
"""
from __future__ import annotations

import pytest
import allure
from api_test.utils.assert_util import assert_code
from api_test.utils.decorators import log_time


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


@allure.feature("订单模块")
@allure.story("创建订单")
@pytest.mark.smoke
def test_create_order_success(order_service, token):
    """
    创建订单成功。

    流程：已登录 → create_order(mock_mode=success) → 断言 code=0，返回 order_id。
    """
    resp = order_service.create_order(
        token=token["token"],
        user_id=token["user_id"],
        product_id=101,
        quantity=1,
        mock_mode="success",
    )
    assert_code(resp, expected=0)
    assert resp["msg"] == "订单创建成功"
    assert resp["data"]["order_id"], f"未返回 order_id，响应：{resp}"


@allure.feature("支付模块")
@allure.story("创建支付")
@pytest.mark.smoke
def test_create_payment_success(order_service, payment_service, token):
    """
    支付创建成功。

    流程：创建待支付订单 → create_payment → 断言 code=0，返回 payment_id。
    订单金额 = quantity * 100，这里下 1 件，支付金额为 100。
    """
    order_resp = order_service.create_order(
        token=token["token"],
        user_id=token["user_id"],
        product_id=101,
        quantity=1,
        mock_mode="success",
    )
    assert_code(order_resp, expected=0)
    order_id = order_resp["data"]["order_id"]

    pay_resp = payment_service.create_payment(
        token=token["token"],
        order_id=order_id,
        amount=100,
        mock_mode="success",
    )
    assert_code(pay_resp, expected=0)
    assert pay_resp["msg"] == "支付创建成功"
    assert pay_resp["data"]["payment_id"], f"未返回 payment_id，响应：{pay_resp}"


@allure.feature("支付模块")
@allure.story("支付回调")
@pytest.mark.smoke
def test_payment_callback_success(order_service, payment_service, token):
    """
    支付回调成功。

    流程：下单 → 创建支付 → 回调 SUCCESS → 断言 code=0。
    """
    order_resp = order_service.create_order(
        token=token["token"],
        user_id=token["user_id"],
        product_id=101,
        quantity=1,
        mock_mode="success",
    )
    assert_code(order_resp, expected=0)
    order_id = order_resp["data"]["order_id"]

    pay_resp = payment_service.create_payment(
        token=token["token"],
        order_id=order_id,
        amount=100,
        mock_mode="success",
    )
    assert_code(pay_resp, expected=0)
    payment_id = pay_resp["data"]["payment_id"]

    callback_resp = payment_service.payment_callback(
        token=token["token"],
        payment_id=payment_id,
        status="SUCCESS",
    )
    assert_code(callback_resp, expected=0)
    assert callback_resp["msg"] == "回调处理成功"


@allure.feature("订单模块")
@allure.story("查询订单详情")
@pytest.mark.smoke
def test_query_paid_order(order_service, payment_service, token):
    """
    查询已支付订单。

    流程：下单 → 支付 → 回调 SUCCESS → query_order。
    断言 status=PAID，金额、商品、数量与下单参数一致。
    """
    product_id = 101
    quantity = 1
    amount = 100.0

    order_resp = order_service.create_order(
        token=token["token"],
        user_id=token["user_id"],
        product_id=product_id,
        quantity=quantity,
        mock_mode="success",
    )
    assert_code(order_resp, expected=0)
    order_id = order_resp["data"]["order_id"]

    pay_resp = payment_service.create_payment(
        token=token["token"],
        order_id=order_id,
        amount=amount,
        mock_mode="success",
    )
    assert_code(pay_resp, expected=0)

    callback_resp = payment_service.payment_callback(
        token=token["token"],
        payment_id=pay_resp["data"]["payment_id"],
        status="SUCCESS",
    )
    assert_code(callback_resp, expected=0)

    resp = order_service.query_order(token=token["token"], order_id=order_id)
    assert_code(resp, expected=0)
    assert resp["msg"] == "查询成功"
    data = resp["data"]
    assert data["order_id"] == order_id
    assert data["user_id"] == token["user_id"]
    assert data["product_id"] == product_id
    assert data["quantity"] == quantity
    assert data["amount"] == amount
    assert data["status"] == "PAID"
