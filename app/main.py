# 这是被测服务，仅作最小演示
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# ─── 数据库配置 ────────────────────────────────────────────────────────────────
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "root123")
DB_NAME = os.getenv("DB_NAME", "mini_order")

DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    "?charset=utf8mb4"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_recycle=3600)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ─── 数据库模型 ────────────────────────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    password = Column(String(128), nullable=False)   # 生产应使用 bcrypt 哈希
    email = Column(String(128), nullable=True)
    status = Column(Integer, default=1)              # 1=正常 0=禁用


# ─── FastAPI 应用 ──────────────────────────────────────────────────────────────
app = FastAPI(title="mini-order 被测服务")


# ─── Pydantic 模型 ───────────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    username: str
    password: str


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
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    if user.status == 0:
        raise HTTPException(status_code=403, detail="账号已禁用")
    token = f"token_{user.id}_{user.username}"
    return {
        "code": 0,
        "msg": "登录成功",
        "data": {"token": token, "user_id": user.id}
    }


# ─── TODO: 其余接口 ───────────────────────────────────────────────────────────
# TODO: 实现 POST /api/orders/create，下单接口
# 契约: POST /api/orders/create，入参 { user_id, product_id, quantity }，返回 { code, msg, data: { order_id } }

# TODO: 实现 POST /api/orders/cancel，取消订单
# 契约: POST /api/orders/cancel，入参 { order_id }，返回 { code, msg }

# TODO: 实现 GET /api/orders/query/{order_id}，查询订单
# 契约: GET /api/orders/query/{order_id}，返回 { code, msg, data: { order_id, status, items, total_amount } }

# TODO: 实现 POST /api/payment/pay，支付
# 契约: POST /api/payment/pay，入参 { order_id, payment_method }，返回 { code, msg, data: { payment_id } }

# TODO: 实现 POST /api/payment/callback，支付回调（模拟第三方回调）
# 契约: POST /api/payment/callback，入参 { payment_id, status }，返回 { code, msg }

# TODO: 实现 GET /api/products/query/{product_id}，查询商品
# 契约: GET /api/products/query/{product_id}，返回 { code, msg, data: { product_id, name, stock } }
