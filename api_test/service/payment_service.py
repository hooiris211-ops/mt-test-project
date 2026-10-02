"""
支付业务层。

⚠️ 这是一个模板示例（仅保留 create_payment 1 个示范）。
   自己加新业务时，按 create_payment 这个方法复制即可。

细粒度方法：不缓存任何字段，方法只负责单一业务调用。
支持 X-Mock-Mode 透传。
"""
from __future__ import annotations

from api_test.api.payment_api import PaymentApi


class PaymentService:
    """支付业务服务。"""

    def __init__(self, payment_api: PaymentApi):
        self._api: PaymentApi = payment_api

    def create_payment(
            self,
            token: str,
            order_id: str,
            amount: float,
            mock_mode: str = "success",
    ) -> dict:
        """
        创建支付业务。

        参数:
            token:    Bearer Token
            order_id: 订单业务 ID
            amount:   支付金额
            mock_mode: 桩服务响应模式（success/fail/timeout），默认 "success"

        返回:
            接口响应的 JSON dict（含 data.payment_id）
        """
        return self._api.create_payment(
            token=token,
            order_id=order_id,
            amount=amount,
            mock_mode=mock_mode,
        )

    def payment_callback(
            self,
            token: str,
            payment_id: str,
            status: str,
    ) -> dict:
        """
        支付回调（模拟第三方回调）。
        ⚠️ 回调链路没有下游桩服务，主服务直接处理回调逻辑
        （查 PaymentRecord → 改 status → 提交事务）。
        因此本方法不需要也不支持 mock_mode 参数。

        参数:
            token:      Bearer Token
            payment_id: 支付业务ID
            status:     支付状态，枚举：SUCCESS / FAIL

        返回:
            接口响应的 JSON dict（含 code / msg）
        """
        return self._api.callback_payment(
            token=token,
            payment_id=payment_id,
            status=status,
        )
