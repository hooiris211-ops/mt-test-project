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
from api_test.utils.db_asserts.order_assert import *
from api_test.utils.db_asserts.payment_assert import *
from api_test.utils.db_asserts.inventory_assert import *


@pytest.mark.payment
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
#                                             mock_mode="NORMAL")
#     # 发起支付
#     resp_payment = payment_service.create_payment(token=token["token"], order_id=resp_order["data"]["order_id"],
#                                                   amount=99,
#                                                   mock_mode="success")
#     assert_code(resp_payment, expected=0)
#     assert resp_payment["data"]["payment_id"] is not None
#     assert resp_payment["data"]["msg"] == "支付创建成功"
#

# 支付回调成功
@pytest.mark.payment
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


@pytest.mark.payment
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


@pytest.mark.payment
def test_create_payment_fail(prepared_order, payment_service, token, db):
    """
    TC-DB-05 :  订单支付失败，不创建payment_records记录
    :param prepared_order:
    :param payment_service:
    :param token:
    :param db:
    :return:
    """
    # 1、查询payment_records表的记录
    count_row_before = db.query_one("select count(*) as cnt from payment_records", ())
    count_before = count_row_before['cnt']
    # 2、创建订单
    order_id = prepared_order["order_id"]
    resp_payment = payment_service.create_payment(token=token["token"], order_id=order_id,
                                                  amount=100, mock_mode="fail")
    assert_code(resp_payment, expected=4001)  # 支付失败
    # 3、查库比较数据
    assert_order_status(db, order_id, expected="PENDING_PAYMENT")
    # 4、没有新增的payment_records记录
    count_row_after = db.query_one("select count(*) as cnt from payment_records", ())
    count_after = count_row_after['cnt']
    # 5、比较
    assert count_before == count_after, (
        f"支付失败，但 payment_records 表记录数变了："
        f"之前 {count_before}，现在 {count_after}"
    )


@pytest.mark.payment
def test_payment_repeat_fail(paid_order, payment_service, token, db):
    order_id, payment_id = paid_order["order_id"], paid_order["payment_id"]
    assert_payment_status(db, payment_id, "SUCCESS")
    assert_order_status(db, order_id, "PAID")
    # 5、重复支付提示报错
    resp_repeat_payment = payment_service.create_payment(token=token["token"], order_id=order_id,
                                                         amount=100,
                                                         mock_mode="success")
    assert_code(resp_repeat_payment, expected=3002)
    assert "不允许" in resp_repeat_payment["msg"]


@pytest.mark.payment
def test_create_payment_order_not_exist(payment_service, token):
    # 用不存在的 order_id 发起支付，验证返回 3001。
    resp_payment = payment_service.create_payment(token=token["token"], order_id="ord_fake_not_exist_001",
                                                  amount=1,
                                                  mock_mode="success")
    assert_code(resp_payment, expected=3001)
    assert "不存在" in resp_payment["msg"]


@pytest.mark.payment
def test_payment_callback_record_not_exist(payment_service, token, db):
    """
    TC-DB-06 : 回调不存在的支付记录，不写任何表
    :param payment_service:
    :param token:
    :return:
    """
    # 1、先查order表、再查payment_records表
    user_id = token["user_id"]
    order_row_before = db.query_one("select count(*) as cnt from orders where user_id = %s", (user_id,))
    order_count_before = order_row_before['cnt']
    payment_row_before = db.query_one("select count(*) as cnt from payment_records", ())
    payment_count_before = payment_row_before['cnt']
    # 2、构建支付失败回调流水，payment_id不存在
    resp_callback = payment_service.payment_callback(token=token["token"],
                                                     payment_id="pay_fake_not_exist_001",
                                                     status="SUCCESS")
    assert_code(resp_callback, expected=3003)
    assert "不存在" in resp_callback["msg"]
    # 3、再查前面的表，不发生任何变化
    order_row_after = db.query_one("select count(*) as cnt from orders where user_id = %s", (user_id,))
    order_count_after = order_row_before['cnt']
    payment_row_after = db.query_one("select count(*) as cnt from payment_records", ())
    payment_count_after = payment_row_after['cnt']
    # 4、比较
    assert order_count_before == order_count_after, (
        f"支付回调失败，但 orders 表记录数变了："
        f"之前 {order_count_before}，现在 {order_count_after}"
    )
    assert payment_count_before == payment_count_after, (
        f"支付回调失败，但 payment_records 表记录数变了："
        f"之前 {payment_count_before}，现在 {payment_count_after}"
    )
