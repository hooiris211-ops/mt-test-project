# 这是模板文件，示例方法为 login，其余由你填充
"""
登录业务层封装。
Service 层职责：调用 API 层，组合业务逻辑，提供给 testcases 层使用。
"""
from api_test.api.auth_api import AuthApi


class AuthService:
    """登录服务"""

    def __init__(self, auth_api: AuthApi):
        self._api = auth_api

    def login(self, username: str, password: str):
        """
        登录业务方法。

        参数:
            username: 用户名
            password: 密码

        返回:
            响应 dict（透传 API 层返回值）
        """
        return self._api.login(username=username, password=password)
