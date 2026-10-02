"""
登录业务层。

⚠️ 这是一个模板示例（仅保留 login 方法）。
   自己加新业务时，按 login 这个方法复制即可：
   - 方法名换成 register / logout ...
   - 内部调用换成 self._api.register(...)

每个方法对应一个独立的业务动作（细粒度），不缓存任何数据（self.token / self.user_id 等）。
方法只声明需要的参数，透传 API 层返回值。
"""
from __future__ import annotations

from api_test.api.auth_api import AuthApi


class AuthService:
    """登录 / 注册 / 登出业务服务。"""

    def __init__(self, auth_api: AuthApi):
        self._api: AuthApi = auth_api

    def login(self, username: str, password: str) -> dict:
        """
        登录业务。

        返回:
            接口响应的 JSON dict
        """
        return self._api.login(username=username, password=password)