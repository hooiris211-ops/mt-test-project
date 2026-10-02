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
@pytest.fixture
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


# ─── 按需 fixture：创建一个已支付的订单（用于 refund / cancel-paid 等场景） ──
@pytest.fixture
def prepare_order(
    order_service,
    payment_service,
    token,
) -> Callable[[int, int, int, str, str], Dict[str, Any]]:
    """
    返回一个工厂函数：prepare_order(product_id, quantity, amount, mock_mode, payment_mock_mode)
    -> {"order_id": ..., "payment_id": ...}

    参数:
        product_id:        商品 ID，默认 101
        quantity:          购买数量，默认 1
        amount:            支付金额，默认 99
        mock_mode:         库存桩模式，默认 "normal"
        payment_mock_mode: 支付桩模式，默认 "success"

    使用示例:
        def test_refund(prepare_order, token):
            data = prepare_order(product_id=101, quantity=1, amount=99, mock_mode="normal", payment_mock_mode="success")
            assert data["order_id"] is not None
    """
    created: Dict[str, Any] = {}

    def _factory(
        product_id: int = 101,
        quantity: int = 1,
        amount: int = 99,
        mock_mode: str = "normal",
        payment_mock_mode: str = "success",
    ) -> Dict[str, Any]:
        order_resp = order_service.create_order(
            token=token["token"],
            user_id=token["user_id"],
            product_id=product_id,
            quantity=quantity,
            mock_mode=mock_mode,
        )
        order_id = order_resp["data"]["order_id"]
        pay_resp = payment_service.create_payment(
            token=token["token"],
            order_id=order_id,
            amount=amount,
            mock_mode=payment_mock_mode,
        )
        payment_id = pay_resp["data"]["payment_id"]
        cb = payment_service.payment_callback(
            payment_id=payment_id,
            status="SUCCESS",
            mock_mode=payment_mock_mode,
        )
        assert cb.get("code") == 0, f"prepare_order 回调失败: {cb}"
        created.update({"order_id": order_id, "payment_id": payment_id})
        return created

    return _factory
