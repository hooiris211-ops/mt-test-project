"""
支付用例。

⚠️ 这是一个模板示例（仅保留 test_create_payment_success 1 个示范）。
   自己加新用例时，按这个测试函数复制即可。

X-Mock-Mode 用法：调用 service 时传 mock_mode 参数，可控制下游支付桩的响应模式。
"""
from __future__ import annotations
from api_test.utils.assert_util import assert_code, assert_db_equal
import pytest
from api_test.utils.assert_util import assert_code


@pytest.mark.smoke
def test_create_payment_success(payment_service, order_service, token):
    """
    创建支付成功（正常模式）。

    X-Mock-Mode=success：支付桩正常创建支付。
    """
    # 先创建订单
    order_resp = order_service.create_order(
        token=token["token"],
        user_id=token["user_id"],
        product_id=101,
        quantity=1,
    )
    order_id = order_resp["data"]["order_id"]

    # 创建支付
    resp = payment_service.create_payment(
        token=token["token"],
        order_id=order_id,
        amount=99,
        mock_mode="success",
    )
    assert_code(resp, expected=0)
    assert resp["data"]["payment_id"] is not None


# 发起支付
# @pytest.mark.smoke
# def test_create_payment(order_service, payment_service, token):
#     # 创建订单
#     resp_order = order_service.create_order(token=token["token"], user_id=token["user_id"], product_id=101, quantity=1,
#                                             mock_mode="normal")
#     # 发起支付
#     resp_payment = payment_service.create_payment(token=token["token"], order_id=resp_order["data"]["order_id"],
#                                                   amount=99,
#                                                   mock_mode="success")
#     assert_code(resp_payment, expected=0)
#     assert resp_payment["data"]["payment_id"] is not None
#     assert resp_payment["data"]["msg"] == "支付创建成功"
#

# 支付回调成功
@pytest.mark.smoke
def test_payment_callback_success(order_service, payment_service, token, db):
    """
        1、创建订单
        2、发起支付
        3、支付回调成功
    :return:
    """
    # 创建订单
    resp_order = order_service.create_order(token=token["token"], user_id=token["user_id"], product_id=101, quantity=1,
                                            mock_mode="success")
    # 发起支付
    resp_payment = payment_service.create_payment(token=token["token"], order_id=resp_order["data"]["order_id"],
                                                  amount=99,
                                                  mock_mode="success")
    assert_code(resp_payment, expected=0)
    assert resp_payment["data"]["payment_id"] is not None
    assert resp_payment["msg"] == "支付创建成功"
    # 支付回调
    resp_callback = payment_service.payment_callback(token=token["token"],
                                                     payment_id=resp_payment["data"]["payment_id"],
                                                     status="SUCCESS")
    # 查库比较数据
    query_record = db.query_one("select status from payment_records where payment_id = %s limit 1",
                                (resp_payment["data"]["payment_id"],))  # pymysql 只有%s这一个占位符
    # print("query_record 数据类型 ： " + type(query_record))
    assert_db_equal(query_record["status"], "SUCCESS", "status")
    assert_code(resp_callback, expected=0)
    assert resp_callback["msg"] == "回调处理成功"


@pytest.mark.smoke
def test_payment_callback_fail(order_service, payment_service, token, db):
    """
       1、创建订单
       2、发起支付
       3、支付回调失败
   :return:
    """
    # 创建订单
    resp_order = order_service.create_order(token=token["token"], user_id=token["user_id"], product_id=101, quantity=1,
                                            mock_mode="success")
    # 发起支付
    resp_payment = payment_service.create_payment(token=token["token"], order_id=resp_order["data"]["order_id"],
                                                  amount=99,
                                                  mock_mode="success")
    assert_code(resp_payment, expected=0)
    assert resp_payment["data"]["payment_id"] is not None
    assert resp_payment["msg"] == "支付创建成功"
    # 支付回调
    resp_callback = payment_service.payment_callback(token=token["token"],
                                                     payment_id=resp_payment["data"]["payment_id"],
                                                     status="FAILED")
    # 查库比较数据
    query_record = db.query_one("select status from payment_records where payment_id = %s limit 1",
                                (resp_payment["data"]["payment_id"],))  # pymysql 只有%s这一个占位符
    # print("query_record 数据类型 ： " + type(query_record))
    assert_db_equal(query_record["status"], "FAILED", "status")
    assert_code(resp_callback, expected=0)
    assert resp_callback["msg"] == "回调处理成功"
