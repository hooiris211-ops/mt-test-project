# 这是模板文件，示例接口为 POST /inventory/lock，其余由你填充
"""
库存桩服务（Mock），端口 8001。
启动: uvicorn inventory_service:app --reload --port 8001
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="库存桩服务")

# ─── 全局变量 ──────────────────────────────────────────────────────────────────
MODE = "normal"  # normal | out_of_stock | error


# ─── Pydantic 模型 ────────────────────────────────────────────────────────────
class LockRequest(BaseModel):
    product_id: int
    quantity: int


class ModeRequest(BaseModel):
    mode: str  # normal | out_of_stock | error


# ─── 示例接口（唯一完整实现）───────────────────────────────────────────────────
@app.post("/inventory/lock")
def lock_inventory(req: LockRequest):
    """
    锁定库存。
    示例实现：固定返回成功，locked=true。
    """
    return {
        "code": 0,
        "msg": "库存锁定成功",
        "data": {"locked": True, "product_id": req.product_id, "quantity": req.quantity}
    }


# ─── TODO: 其余桩接口 ─────────────────────────────────────────────────────────
# TODO: 实现 POST /mock/mode，切换全局 MODE（用于测试不同响应场景）
# 契约: POST /mock/mode，入参 { mode: str }，返回 { code, msg, data: { mode } }
# 说明: mode 可选 normal / out_of_stock / error

# TODO: 实现 POST /mock/reset，重置全局状态
# 契约: POST /mock/reset，返回 { code, msg }
