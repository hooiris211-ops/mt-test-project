# 这是模板文件，示例用例为 test_login_success，其余由你填充
"""
冒烟测试：项目搭建完成后第一时间验证核心链路是否通畅。
"""
import pytest
from api_test.utils.request_client import RequestClient
from api_test.api.auth_api import AuthApi
from api_test.service.auth_service import AuthService
from api_test.utils.assert_util import assert_code


@pytest.mark.smoke
def test_login_success_01(env):
    """
    冒烟用例：验证登录接口正常工作。
    断言: code == 0，响应中包含 token 和 user_id。
    """
    client = RequestClient(base_url=env["base_url"])
    auth_api = AuthApi(client)
    auth_service = AuthService(auth_api)

    resp = auth_service.login(username="test_user", password="123456")
    assert_code(resp, expected=0)
    assert "token" in resp["data"], f"响应缺少 token: {resp}"
    assert "user_id" in resp["data"], f"响应缺少 user_id: {resp}"
    client.close()

@pytest.mark.smoke
def test_ai():
    pass