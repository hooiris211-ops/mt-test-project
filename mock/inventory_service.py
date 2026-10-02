# 这是模板文件，示例接口为 POST /inventory/lock，其余由你填充
"""
库存桩服务（Mock），端口 8001。
启动: uvicorn inventory_service:app --reload --port 8001
"""

from fastapi import FastAPI, Header, HTTPException
import time
import uvicorn

app = FastAPI(title="库存桩服务")


# ─── 示例接口（唯一完整实现）───────────────────────────────────────────────────
@app.post("/inventory/lock")
def lock_inventory(body: dict, x_mock_mode: str = Header("success", alias="X-Mock-Mode")):
    """
    锁定库存，通过 X-Mock-Mode 请求头控制响应模式。
    """
    product_id = int(body.get("product_id"))
    quantity = int(body.get("quantity"))

    if x_mock_mode == "success":
        return {
            "code": 0,
            "msg": "库存锁定成功",
            "data": {"locked": True, "product_id": product_id, "quantity": quantity}
        }
    elif x_mock_mode == "insufficient":
        return {
            "code": 1001,
            "msg": "库存不足",
            "data": {"locked": False}
        }
    elif x_mock_mode == "timeout":
        time.sleep(5)
        return {
            "code": 4001,
            "msg": "返回超时！",
            "data": {"locked": False}
        }
    elif x_mock_mode == "error":
        return {
            "code": 4002,
            "msg": "error!",
            "data": {"locked": False}
        }
    else:
        return {
            "code": 4000,
            "msg": "未知mode值！",
            "data": {"locked": False}
        }
    # TODO: 补全 insufficient 分支，返回库存不足的响应结构
    # TODO: 补全 timeout 分支，模拟超时（sleep 5s）
    # TODO: 补全 error 分支，返回 500 错误
    # TODO: 补全 else 分支，处理未知 mode
    # 提示：insufficient 建议返回 {"code": 1001, "msg": "库存不足", "data": {"locked": False}}
    # 提示：error 建议用 HTTPException(500) 抛出