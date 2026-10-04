"""
api_test 层全局 pytest fixtures。

约定：
- env / token / service / api 实例：session 级，整个测试会话只初始化一次
- request_client：session 级 + yield 模式，会话结束统一 close()
- Service 内部不缓存任何数据，所有数据流转由 testcase 层显式组装

注意：本 conftest 中所有 fixture 均只做"依赖注入"，不产生副作用。
    用例级副作用（如 mock 重置、测试数据清理）放到 testcases/conftest.py。
"""
from __future__ import annotations

from typing import Any, Dict

import pytest

from api_test.api.auth_api import AuthApi
from api_test.api.inventory_api import InventoryApi
from api_test.api.order_api import OrderApi
from api_test.api.payment_api import PaymentApi
from api_test.config.env import load_env
from api_test.service.auth_service import AuthService
from api_test.service.order_service import OrderService
from api_test.service.payment_service import PaymentService
from api_test.service.inventory_service import InventoryService
from api_test.utils.logger import get_logger as log
from api_test.utils.request_client import RequestClient

log = log.bind(layer="conftest") if hasattr(log, "bind") else log


# ─── 环境配置（session 级，env 配置只在测试启动时加载一次） ──────────────────────
@pytest.fixture(scope="session")
def env() -> Dict[str, Any]:
    """
    Session 级 fixture：加载环境配置（dev / test）。
    提供 base_url / inventory_url / payment_url / db 等。
    """
    return load_env("dev")


# ─── 基础账号（session 级，便于会话内复用） ────────────────────────────────────
@pytest.fixture(scope="session")
def default_user() -> Dict[str, str]:
    """默认登录账号（基于 init.sql 中的 user01）。"""
    return {"username": "user01", "password": "123456"}


# ─── request_client（session 级，会话结束统一关闭） ───────────────────────────
@pytest.fixture(scope="session")
def request_client(env) -> RequestClient:
    """
    Session 级 fixture：返回绑定主服务 base_url 的 RequestClient。
    会话结束自动调用 close() 释放底层连接。
    """
    client = RequestClient(base_url=env["base_url"])
    log.debug("RequestClient 已创建，base_url={}", env["base_url"])
    yield client
    client.close()
    log.debug("RequestClient 已关闭")

@pytest.fixture(scope="session")
def inventory_client(env) -> RequestClient:
    """
    Session 级 fixture：返回绑定库存桩服务 inventory_url 的 RequestClient。
    库存桩服务在独立端口，需要单独的 client。
    """
    client = RequestClient(base_url=env["inventory_url"])
    log.debug("InventoryClient 已创建，base_url={}", env["inventory_url"])
    yield client
    client.close()
    log.debug("InventoryClient 已关闭")

# ─── token fixture：登录后自动获取 token / user_id，返回 dict 供用例显式传入 ──
@pytest.fixture(scope="session")
def token(request_client, auth_service, default_user) -> Dict[str, Any]:
    """
    Session 级 fixture：登录后返回 {"token": ..., "user_id": ...}。
    用例中应显式使用：
        def test_x(auth_service, token):
            resp = auth_service.xxx(token=token["token"], user_id=token["user_id"], ...)
    """
    resp = auth_service.login(
        username=default_user["username"],
        password=default_user["password"],
    )
    if resp.get("code") != 0:
        raise RuntimeError(f"登录失败，无法获取 token: {resp}")
    data = resp.get("data") or {}
    return {
        "token": data.get("token"),
        "user_id": data.get("user_id"),
    }


# ─── API 实例（注入到 service 之前先注入 api） ──────────────────────────────────
@pytest.fixture(scope="session")
def auth_api(request_client) -> AuthApi:
    return AuthApi(request_client)


@pytest.fixture(scope="session")
def order_api(request_client) -> OrderApi:
    return OrderApi(request_client)


@pytest.fixture(scope="session")
def payment_api(request_client) -> PaymentApi:
    return PaymentApi(request_client)


# ─── Service 实例（注入到 testcases） ──────────────────────────────────────────
@pytest.fixture(scope="session")
def auth_service(auth_api) -> AuthService:
    return AuthService(auth_api)


@pytest.fixture(scope="session")
def order_service(order_api) -> OrderService:
    return OrderService(order_api)


@pytest.fixture(scope="session")
def payment_service(payment_api) -> PaymentService:
    return PaymentService(payment_api)


@pytest.fixture(scope="session")
def inventory_service(inventory_client) -> InventoryService:
    return InventoryService(InventoryApi(inventory_client))


