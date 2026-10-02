"""
支付相关 API 层（被测服务 -> 调用支付桩）。

⚠️ 这是一个模板示例（POST 保留 1 个示范）。
   自己加新方法时，按 create_payment 这个方法复制即可。

统一流程: get_api_data → replace_vars → send_request。
支持 X-Mock-Mode 请求头透传。
"""
from __future__ import annotations

from typing import Any

import requests

from api_test.utils.request_client import RequestClient
from api_test.utils.yaml_loader import get_api_data, replace_vars


class PaymentApi:
    """支付 API。"""

    YAML_FILE = "payment_api.yaml"

    def __init__(self, client: RequestClient):
        self.client: RequestClient = client

    def create_payment(self, token: str, order_id: str, amount: float, mock_mode: str = "success") -> dict:
        """
        创建支付。

        参数:
            token:    Bearer Token
            order_id: 订单业务 ID
            amount:   支付金额
            mock_mode: 桩服务响应模式（success/fail/timeout），默认 "success"
        """
        resp = self._send(
            "create_payment",
            token=token,
            order_id=order_id,
            amount=amount,
            mock_mode=mock_mode,
        )
        return resp.json()

    def callback_payment(self, token: str, payment_id: str, status: str) -> dict:
        """
        支付回调（模拟第三方回调）。
        ⚠️ 回调链路没有下游桩服务，主服务直接处理回调逻辑
        （查 PaymentRecord → 改 status → 提交事务）。
        因此本方法不需要也不支持 mock_mode 参数。

        参数:
            token:      Bearer Token
            payment_id: 支付业务ID
            status:     支付状态，枚举：SUCCESS / FAIL
        """
        resp = self._send(
            "mock_payment_callback",
            token=token,
            payment_id=payment_id,
            status=status,
        )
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