# 这是模板文件，示例 fixture 为 env，其余由你填充
"""
api_test 层全局 pytest fixtures。
Session 级别 fixtures 放在这里，TestCase 级别的放 testcases/conftest.py。
"""
import pytest
from api_test.config.env import load_env
from api_test.utils.request_client import RequestClient
from api_test.api.auth_api import AuthApi
from api_test.api.order_api import OrderApi
from api_test.api.inventory_api import InventoryApi
from api_test.api.payment_api import PaymentApi
from api_test.api.mock_api import MockApi
from api_test.service.auth_service import AuthService
from api_test.service.order_service import OrderService
from api_test.service.payment_service import PaymentService
from api_test.service.mock_service import MockService
from api_test.utils.logger import get_logger as log


# ─── 示例 fixture（完整实现）───────────────────────────────────────────────────
@pytest.fixture(scope="session")
def env():
    """
    Session 级 fixture：加载环境配置（dev / test）。
    所有测试共享同一份配置。
    """
    return load_env("dev")


# ─── TODO: token fixture ─────────────────────────────────────────────────────
# 用途: 登录后自动获取 token，注入到所有需要认证的请求
# 签名: @pytest.fixture(scope="session")
# 实现提示: 调用 auth_service.login，提取 response["data"]["token"]，写入 header
# 使用示例: def test_order(env, token): headers = {"Authorization": token}


# ─── TODO: db_conn fixture ──────────────────────────────────────────────────
# 用途: 提供数据库连接，测试结束后自动关闭
# 签名: @pytest.fixture(scope="session") 或 scope="function"
# 实现提示: from api_test.db.mysql_client import MySQLClient


# ─── TODO: request_client fixture ─────────────────────────────────────────
# 用途: 提供全局 HTTP 客户端，session 级复用
# 签名: @pytest.fixture(scope="session")


# ─── TODO: service 层 fixtures ─────────────────────────────────────────────
# 用途: 将 Service 实例注入到测试用例
# 实现提示:
#   @pytest.fixture(scope="session")
#   def auth_service(request_client):
#       return AuthService(AuthApi(request_client))
