# 这是模板文件，示例接口为 POST /payment/create，其余由你填充
"""
支付桩服务（Mock），端口 8002。
启动: uvicorn payment_service:app --reload --port 8002
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uuid
import uvicorn

app = FastAPI(title="支付桩服务")

# ─── 全局变量 ──────────────────────────────────────────────────────────────────
MODE = "success"  # success | pending | failed | timeout


# ─── Pydantic 模型 ────────────────────────────────────────────────────────────
class CreatePaymentRequest(BaseModel):
    order_id: str
    amount: float


class CallbackRequest(BaseModel):
    payment_id: str
    status: str  # success | failed | pending


class ModeRequest(BaseModel):
    mode: str  # success | pending | failed | timeout


# ─── 示例接口（唯一完整实现）───────────────────────────────────────────────────
@app.post("/payment/create")
def create_payment(req: CreatePaymentRequest):
    """
    创建支付订单。
    示例实现：固定生成一个 payment_id 并返回成功。
    """
    payment_id = f"pay_{uuid.uuid4().hex[:16]}"
    return {
        "code": 0,
        "msg": "支付创建成功",
        "data": {"payment_id": payment_id, "order_id": req.order_id, "amount": req.amount}
    }


# ─── TODO: 其余桩接口 ─────────────────────────────────────────────────────────
# TODO: 实现 POST /payment/callback，模拟第三方回调
# 契约: POST /payment/callback，入参 { payment_id, status }，返回 { code, msg }
# 说明: status 可选 success / failed / pending

# TODO: 实现 GET /payment/query/{payment_id}，查询支付状态
# 契约: GET /payment/query/{payment_id}，返回 { code, msg, data: { payment_id, status, amount } }

# TODO: 实现 POST /mock/mode，切换全局 MODE（用于测试不同响应场景）
# 契约: POST /mock/mode，入参 { mode: str }，返回 { code, msg, data: { mode } }

# TODO: 实现 POST /mock/reset，重置全局状态
# 契约: POST /mock/reset，返回 { code, msg }
