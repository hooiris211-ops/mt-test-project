"""
订单相关 API 层。

⚠️ 这是一个模板示例（POST + GET 各保留 1 个示范）。
   自己加新方法时，按下面两块复制即可。
   - POST：参考 create_order（json 字段）
   - GET ：参考 query_order（参数塞 params，content_type 留空）

统一流程: get_api_data → replace_vars → send_request。
方法签名支持 X-Mock-Mode 透传。
"""
from __future__ import annotations

from typing import Any

import requests

from api_test.utils.request_client import RequestClient
from api_test.utils.yaml_loader import get_api_data, replace_vars


class OrderApi:
    """订单 API（被测服务）。"""

    YAML_FILE = "order_api.yaml"

    def __init__(self, client: RequestClient):
        self.client: RequestClient = client

    # ─── POST 示例 ─────────────────────────────────────────────────────────────
    def create_order(
            self,
            token: str,
            user_id: int,
            product_id: int,
            quantity: int,
            mock_mode: str = "success",
    ) -> dict:
        """
        创建订单。

        参数:
            token:      Bearer Token
            user_id:    用户 ID
            product_id: 商品 ID
            quantity:   购买数量
            mock_mode:  下游桩服务响应模式（normal/insufficient/timeout/error），默认 "success"
        """
        resp = self._send(
            "create_order",
            token=token,
            user_id=user_id,
            product_id=product_id,
            quantity=quantity,
            mock_mode=mock_mode,
        )
        if resp is None:
            raise ConnectionError("创建订单失败：无法连接到订单服务，返回结果为 None")
        return resp.json()

    # ─── GET 示例 ──────────────────────────────────────────────────────────────
    def query_order(self, token: str, order_id: str) -> dict:
        """
        查询订单详情（GET 请求示例）。

        参数:
            token:    Bearer Token
            order_id: 订单业务 ID
        """
        resp = self._send("query_order", token=token, order_id=order_id)
        return resp.json()

    # ─── 内部工具 ──────────────────────────────────────────────────────────────
    def _send(self, api_name: str, **variables: Any) -> requests.Response:
        """读取 YAML -> 替换变量 -> 发送请求。

        YAML 必填约定：
        - content_type：POST 必须明确声明三种 MIME 之一；GET 留空即可
        - params：query string，GET 的参数必须放在这里（不放进 URL）
        - json / form / file：按 content_type 三选一，与 client 的 body 分发逻辑对应
        """
        spec = get_api_data(self.YAML_FILE, api_name)
        method = spec["method"]
        url = replace_vars(spec["url"], **variables)        # ✅ 加这一行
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
