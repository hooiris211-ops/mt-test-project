# 被测服务
# 端口: 8000，启动: uvicorn app.main:app --reload --port 8000
import os
import uuid
import requests

from dotenv import load_dotenv
from fastapi import FastAPI, Depends, Header
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import sessionmaker, declarative_base
import uvicorn

# 加载 .env 配置
load_dotenv()

# ─── 数据库配置（从 .env 读取，无硬编码） ──────────────────────────────────────
DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

if not all([DB_HOST, DB_USER, DB_PASSWORD, DB_NAME]):
    raise ValueError("缺少必填数据库配置，请检查 .env 文件")

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_recycle=3600,pool_size=20,max_overflow=30)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ─── 桩服务地址（从 .env 读取） ────────────────────────────────────────────────
INVENTORY_URL = os.getenv("INVENTORY_URL", "http://localhost:8001")
PAYMENT_URL = os.getenv("PAYMENT_URL", "http://localhost:8002")


# ─── 数据库模型 ────────────────────────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    password = Column(String(128), nullable=False)


class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(128), nullable=False)
    price = Column(Float, nullable=False, default=0)
    stock = Column(Integer, nullable=False, default=0)


class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_id = Column(String(64), unique=True, nullable=False, index=True)
    user_id = Column(Integer, nullable=False)
    product_id = Column(Integer, nullable=False)
    quantity = Column(Integer, nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String(32), nullable=False, default="PENDING_PAYMENT")


class PaymentRecord(Base):
    __tablename__ = "payment_records"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    payment_id = Column(String(64), unique=True, nullable=False, index=True)
    order_id = Column(String(64), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    status = Column(String(32), nullable=False, default="PENDING")


# ─── FastAPI 应用 ──────────────────────────────────────────────────────────────
app = FastAPI(title="mini_order_test 被测服务")


# ─── Pydantic 模型 ────────────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    username: str
    password: str


class CreateOrderRequest(BaseModel):
    user_id: int
    product_id: int
    quantity: int


class CreatePaymentRequest(BaseModel):
    order_id: str
    amount: float


class PaymentCallbackRequest(BaseModel):
    payment_id: str
    status: str


# ─── 依赖 ──────────────────────────────────────────────────────────────────────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ─── 接口实现 ──────────────────────────────────────────────────────────────────
@app.post("/api/auth/login")
def login(req: LoginRequest, db=Depends(get_db)):
    """登录接口"""
    user = db.query(User).filter(User.username == req.username).first()
    if not user or user.password != req.password:
        return {"code": 401, "msg": "用户名或密码错误", "data": None}
    token = f"token_{user.id}_{user.username}"
    return {"code": 0, "msg": "登录成功", "data": {"token": token, "user_id": user.id}}


@app.post("/api/order/create")
def create_order(req: CreateOrderRequest, x_mock_mode: str = Header(None, alias="X-Mock-Mode"), db=Depends(get_db)):
    """
    创建订单（只负责下单，不创建支付）。
    """
    headers = {"X-Mock-Mode": x_mock_mode} if x_mock_mode else {}

    # 1. 调用库存桩锁库存
    inv_resp = requests.post(
        f"{INVENTORY_URL}/inventory/lock",
        json={"product_id": req.product_id, "quantity": req.quantity},
        headers=headers,
        timeout=10,
    )
    inv_data = inv_resp.json()
    if inv_data.get("code") != 0:
        return {"code": inv_data.get("code", -1), "msg": inv_data.get("msg", "库存锁定失败"), "data": None}

    # 2. 生成订单并写入数据库
    order_id = f"ord_{uuid.uuid4().hex[:16]}"
    amount = req.quantity * 100.0
    order = Order(
        order_id=order_id,
        user_id=req.user_id,
        product_id=req.product_id,
        quantity=req.quantity,
        amount=amount,
        status="PENDING_PAYMENT",
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    return {"code": 0, "msg": "订单创建成功", "data": {"order_id": order_id}}


@app.post("/api/payment/create")
def create_payment(req: CreatePaymentRequest, x_mock_mode: str = Header(None, alias="X-Mock-Mode"), db=Depends(get_db)):
    """
    创建支付。
    """
    headers = {"X-Mock-Mode": x_mock_mode} if x_mock_mode else {}
    # 1. 用行锁查询订单（关键：with_for_update）
    # .execute("SET SESSION innodb_lock_wait_timeout = 30") # 效果：任何请求等锁最多 3 秒——超时立刻抛异常，释放连接。
    order = db.query(Order).filter(
        Order.order_id == req.order_id
    ).with_for_update().first()

    # 1. 校验订单存在
    # order = db.query(Order).filter(Order.order_id == req.order_id).first()
    if not order:
        return {"code": 3001, "msg": "订单不存在", "data": None}

    # 2. 校验订单状态允许支付
    if order.status != "PENDING_PAYMENT":
        return {"code": 3002, "msg": "订单状态不允许支付", "data": None}

    # 3. 【新增】检查该订单是否已有支付记录
    existing_payment = db.query(PaymentRecord).filter(
        PaymentRecord.order_id == req.order_id
    ).first()
    if existing_payment:
        return {"code": 3002, "msg": "订单已发起过支付", "data": None}

    # 4. 调用支付桩创建支付
    pay_resp = requests.post(
        f"{PAYMENT_URL}/payment/create",
        json={"order_id": req.order_id, "amount": req.amount},
        headers=headers,
        timeout=10,
    )
    pay_data = pay_resp.json()
    if pay_data.get("code") != 0:
        return {"code": pay_data.get("code", -1), "msg": pay_data.get("msg", "支付创建失败"), "data": None}

    # 5. 写入支付记录
    payment_id = pay_data["data"]["payment_id"]
    payment = PaymentRecord(
        payment_id=payment_id,
        order_id=req.order_id,
        amount=req.amount,
        status="PENDING",
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)

    return {"code": 0, "msg": "支付创建成功", "data": {"payment_id": payment_id}}


@app.post("/api/payment/callback")
def payment_callback(req: PaymentCallbackRequest, db=Depends(get_db)):
    """
    支付回调（模拟第三方回调）。
    """
    # 1. 校验支付记录存在
    payment = db.query(PaymentRecord).filter(PaymentRecord.payment_id == req.payment_id).first()
    if not payment:
        return {"code": 3003, "msg": "支付记录不存在", "data": None}

    # 2. 根据回调状态更新记录
    if req.status == "SUCCESS":
        payment.status = "SUCCESS"
        order = db.query(Order).filter(Order.order_id == payment.order_id).first()
        if order:
            order.status = "PAID"
    elif req.status == "FAILED":
        payment.status = "FAILED"

    db.commit()
    return {"code": 0, "msg": "回调处理成功"}


@app.get("/api/order/{order_id}")
def get_order(order_id: str, db=Depends(get_db)):
    """
    查询订单详情。
    """
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        return {"code": 3001, "msg": "订单不存在", "data": None}

    return {
        "code": 0,
        "msg": "查询成功",
        "data": {
            "order_id": order.order_id,
            "user_id": order.user_id,
            "product_id": order.product_id,
            "quantity": order.quantity,
            "amount": order.amount,
            "status": order.status,
        }
    }


# ─── TODO: 其余接口 ───────────────────────────────────────────────────────────
# TODO: 实现 POST /api/order/cancel，取消订单
# TODO: 实现 GET /api/products/query/{product_id}，查询商品


if __name__ == '__main__':
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
