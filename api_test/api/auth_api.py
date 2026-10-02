"""
登录 / 鉴权相关 API 层。

⚠️ 这是一个模板示例（仅保留 login 方法）。
   自己加新方法时，按 login 这个方法复制一份即可：
   - 方法名换成 register / logout ...
   - 内部调用换成 self._send("register", ...)
   - YAML 里也要对应加同名接口

流程：
  get_api_data(file_name, api_name)  →  replace_vars(spec, **kwargs)  →  request_client.send_request
"""
from __future__ import annotations

from typing import Any

import requests

from api_test.utils.request_client import RequestClient
from api_test.utils.yaml_loader import get_api_data, replace_vars


class AuthApi:
    """登录 / 注册 / 登出 API。"""

    YAML_FILE = "auth_api.yaml"

    def __init__(self, client: RequestClient):
        self.client: RequestClient = client

    def login(self, username: str, password: str) -> dict:
        """
        用户登录。

        参数:
            username: 用户名
            password: 密码

        返回:
            接口响应的 JSON dict，例如 {"code": 0, "data": {"token": ..., "user_id": ...}}
        """
        resp = self._send("login", username=username, password=password)
        return resp.json()

    # ─── 内部工具 ──────────────────────────────────────────────────────────────
    def _send(self, api_name: str, **variables: Any) -> requests.Response:
        """读取 YAML -> 替换变量 -> 发送请求，统一在此处拼接。

        YAML 必填约定：
        - content_type：POST 必须明确声明三种 MIME 之一；GET 留空即可
        - params：query string，GET 的参数必须放在这里（不放进 URL）
        - json / form / file：按 content_type 三选一，与 client 的 body 分发逻辑对应
        """
        spec = get_api_data(self.YAML_FILE, api_name)
        method = spec["method"]
        url = replace_vars(spec["url"], **variables)
        headers = replace_vars(spec.get("headers") or {}, **variables) or None
        params = replace_vars(spec.get("params") or {}, **variables) or None
        json_body = replace_vars(spec.get("json") or {}, **variables) or None
        form_body = replace_vars(spec.get("form") or {}, **variables) or None
        file_body = replace_vars(spec.get("file") or {}, **variables) or None
        return self.client.send_request(
            method=method,
            url=url,
            headers=headers,
            params=params,
            json=json_body,
            form=form_body,
            file=file_body,
        )
