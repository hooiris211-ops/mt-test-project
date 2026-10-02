"""
订单业务层。

⚠️ 这是一个模板示例（仅保留 create_order 1 个示范）。
   自己加新业务时，按 create_order 这个方法复制即可。

细粒度方法：不缓存任何字段，方法只负责单一业务调用。
支持 X-Mock-Mode 透传。
"""
from __future__ import annotations

from api_test.api.order_api import OrderApi


class OrderService:
    """订单业务服务。"""

    def __init__(self, order_api: OrderApi):
        self._api: OrderApi = order_api

    def create_order(
            self,
            token: str,
            user_id: int,
            product_id: int,
            quantity: int,
            mock_mode: str = "success",
    ) -> dict:
        """
        创建订单业务。

        参数:
            token:      Bearer Token
            user_id:    用户 ID
            product_id: 商品 ID
            quantity:   购买数量
            mock_mode:  下游桩服务响应模式（success/insufficient/timeout/error），默认 "success"

        返回:
            接口响应的 JSON dict（含 data.order_id）
        """
        return self._api.create_order(
            token=token,
            user_id=user_id,
            product_id=product_id,
            quantity=quantity,
            mock_mode=mock_mode,
        )

    def query_order(
            self,
            token: str,
            order_id: str,
            mock_mode: str = "success",
    ) -> dict:
        """
        查询订单业务。

        参数:
            token:      Bearer Token
            order_id:   订单业务 ID

        返回:
            接口响应的 JSON dict（含 data.order_id）
        """
        return self._api.query_order(
            token=token,
            order_id=order_id,
            mock_mode=mock_mode
        )
