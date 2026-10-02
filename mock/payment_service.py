# 这是模板文件，示例接口为 POST /payment/create，其余由你填充
"""
支付桩服务（Mock），端口 8002。
启动: uvicorn payment_service:app --reload --port 8002
"""

from fastapi import FastAPI, Header
import time
import uuid
import uvicorn

app = FastAPI(title="支付桩服务")


# ─── 示例接口（唯一完整实现）───────────────────────────────────────────────────
@app.post("/payment/create")
def create_payment(body: dict, x_mock_mode: str = Header("success", alias="X-Mock-Mode")):
    """
    创建支付订单，通过 X-Mock-Mode 请求头控制响应模式。
    """
    order_id = body.get("order_id")
    amount = body.get("amount")

    if x_mock_mode == "success":
        payment_id = f"pay_{uuid.uuid4().hex[:16]}"
        return {
            "code": 0,
            "msg": "支付创建成功",
            "data": {"payment_id": payment_id, "order_id": order_id, "amount": amount}
        }
    elif x_mock_mode == "fail":
        return {
            "code": 4001,
            "msg": "支付创建失败",
            "data": {"payment_id": None}
        }
    elif x_mock_mode == "timeout":
        time.sleep(5)
        return {
            "code": 4002,
            "msg": "支付创建超时",
            "data": {"payment_id": None}
        }
    else:
        return {
            "code": 4000,
            "msg": "未知mode",
            "data": {"payment_id": None}
        }

    # TODO: 补全 fail 分支，返回支付失败的响应结构
    # TODO: 补全 timeout 分支，模拟超时（sleep 5s）
    # TODO: 补全 else 分支，处理未知 mode
    # 提示：fail 建议返回 {"code": 2001, "msg": "支付创建失败", "data": {"payment_id": None}}


# TODO: 实现 POST /payment/callback，模拟第三方支付回调
#
# ⚠️ 当前架构下，主服务的 payment_callback 接口不调任何下游桩服务，
#   而是直接查 PaymentRecord / Order 改数据库。
#   因此本桩接口实际不会被触发——这段代码保留仅为"桩完整性示例"，
#   如果未来主服务回调链路需要调下游，请同步更新：
#   1) api_test/api/payment_api.py 的 callback_payment（去掉 mock_mode 参数）
#   2) api_test/data/api/payment_api.yaml 的 mock_payment_callback
#   3) api_test/service/payment_service.py 的 payment_callback
@app.post("/payment/callback")
def callback_payment(body: dict, x_mock_mode: str = Header("success", alias="X-Mock-Mode")):
    payment_id = body.get("payment_id")
    """status = body.get("status")"""

    if x_mock_mode == "success":
        return {
            "code": 0,
            "msg": "三方回调成功",
            "data": {"payment_id": payment_id}
        }
    elif x_mock_mode == "fail":
        return {
            "code": 4001,
            "msg": "三方回调失败"
        }
    elif x_mock_mode == "timeout":
        time.sleep(5)
        return {
            "code": 4002,
            "msg": "三方回调超时"
        }
    else:
        return {
            "code": 4000,
            "msg": "未知mode值！"
        }
# 契约: POST /payment/callback
# 请求头: X-Mock-Mode: success | fail | timeout
# 入参: { payment_id: str, status: str }
# 返回: {"code": 0, "msg": "callback received"}
# 说明: 三种模式的返回结构由我自己设计
