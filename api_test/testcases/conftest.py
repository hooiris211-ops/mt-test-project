"""
testcases 层用例级 fixtures。

提供两件事：
1. clean_test_data：占位 fixture，演示如何放 teardown 钩子；目前只打印一行，不做副作用
2. prepare_order：按需引用的 fixture，返回一个函数：调用后创建一个已支付的订单

本 conftest 不做任何"业务缓存"，所有数据流转由 testcase 层显式组装。

注意：本框架已改为「请求头 X-Mock-Mode 控制」模式，不再需要 mock_reset。
      如需测试不同响应场景，请在调用 service 时传入 mock_mode 参数。
"""
from __future__ import annotations

from typing import Any, Callable, Dict

import pytest

from api_test.utils.logger import get_logger as log
from api_test.db.mysql_client import MySQLClient

log = log.bind(layer="testcases-conftest") if hasattr(log, "bind") else log


# ─── DB 客户端 fixture：所有用例都可见 ────────────────────────────────────
@pytest.fixture(scope="session")
def db():
    """
    DB 客户端，function 级。

    说明:
        此处是 db fixture 的唯一定义位置，所有 testcases/*.py 中的测试函数
        都可以直接在参数列表里写 `db` 拿到 MySQLClient 实例，用完即关。

    示例:
        def test_xxx(db):
            row = db.query_one("SELECT * FROM payments WHERE id = %s", (123,))
    """
    client = MySQLClient()
    yield client


# ─── 用例后置清理（目前只打印占位，不做副作用；如需清理 DB，请自行扩展） ──────
@pytest.fixture(autouse=True)
def clean_test_data():
    """
    占位 fixture（autouse=True）。
    如需清理脏数据，请注入 db_conn fixture 后在 yield 后执行 DELETE。
    当前版本未启用任何副作用，仅作为示例钩子存在。
    """
    yield


# ─── 按需 fixture：创建一个待支付的订单 ───
@pytest.fixture
def prepared_order(
        order_service,
        token,
) -> Dict:
    resp = order_service.create_order(token=token["token"], user_id=token["user_id"], product_id=101, quantity=1,
                                      mock_mode="success")
    if resp.get("code") != 0:
        raise RuntimeError(f"创建订单失败: {resp}")
    return {"order_id": resp["data"]["order_id"]}


# ─── 按需 fixture：创建一个已发起支付的订单 ───
@pytest.fixture
def prepared_payment(
        order_service,
        payment_service,
        token,
) -> Dict:
    resp_order = order_service.create_order(token=token["token"], user_id=token["user_id"], product_id=101, quantity=1,
                                            mock_mode="success")
    if resp_order.get("code") != 0:
        raise RuntimeError(f"创建订单失败: {resp_order}")
    resp_payment = payment_service.create_payment(token=token["token"], order_id=resp_order["data"]["order_id"],
                                                  amount=100,
                                                  mock_mode="success")
    if resp_payment.get("code") != 0:
        raise RuntimeError(f"订单支付失败: {resp_payment}")
    return {"order_id": resp_order["data"]["order_id"], "payment_id": resp_payment["data"]["payment_id"]}


# ─── 按需 fixture：创建一个已支付完成(流水信息已回调)的订单 ───
@pytest.fixture
def paid_order(
        order_service,
        payment_service,
        token,
) -> Dict:
    resp_order = order_service.create_order(token=token["token"], user_id=token["user_id"], product_id=101, quantity=1,
                                            mock_mode="success")
    order_id = resp_order["data"]["order_id"]
    resp_payment = payment_service.create_payment(token=token["token"], order_id=order_id,
                                                  amount=100,
                                                  mock_mode="success")
    payment_id = resp_payment["data"]["payment_id"]
    resp_callback = payment_service.payment_callback(token=token["token"],
                                                     payment_id=payment_id,
                                                     status="SUCCESS")
    if resp_callback.get("code") != 0:
        raise RuntimeError(f"支付回调失败: {resp_callback}")
    return {"order_id": order_id, "payment_id": payment_id}


@pytest.fixture(autouse=True)
def clean_test_data(db):
    """
    每条用例前后清理测试数据，保证用例隔离。
    - 前置清理：防止上次失败留下脏数据
    - 后置清理：防止本次数据污染下次
    """
    # 前置清理
    db.execute("DELETE FROM orders WHERE user_id IN (1, 2, 3)")
    db.execute("DELETE FROM payment_records")
    db.execute("DELETE FROM inventory_logs")

    yield

    # 后置清理
    db.execute("DELETE FROM orders WHERE user_id IN (1, 2, 3)")
    db.execute("DELETE FROM payment_records")
    db.execute("DELETE FROM inventory_logs")