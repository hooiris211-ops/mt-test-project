"""
库存业务层。

⚠️ 这是一个模板示例（仅保留 lock_inventory 1 个示范）。
   自己加新业务时，按 lock_inventory 这个方法复制即可。

细粒度方法：不缓存任何字段，方法只负责单一业务调用。
支持 X-Mock-Mode 透传。
"""
from __future__ import annotations

from api_test.api.inventory_api import InventoryApi


class InventoryService:
    """库存业务服务。"""

    def __init__(self, inventory_api: InventoryApi):
        self._api: InventoryApi = inventory_api

    def lock_inventory(self, product_id: int, quantity: int, mock_mode: str = "success") -> dict:
        """
        锁定库存业务。

        参数:
            product_id: 商品 ID
            quantity:   锁定数量
            mock_mode:  桩服务响应模式（success/insufficient/timeout/error），默认 "success"

        返回:
            接口响应的 JSON dict
        """
        return self._api.lock_inventory(
            product_id=product_id,
            quantity=quantity,
            mock_mode=mock_mode,
        )