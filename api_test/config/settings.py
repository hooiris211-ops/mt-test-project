# 这是模板文件，完整配置，无 TODO
"""
全局配置，读取 .env 环境变量。
必须在项目根目录放置 .env 文件，参考 .env.example 格式。
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ─── 服务地址 ──────────────────────────────────────────────────────────────────
BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")
INVENTORY_URL = os.getenv("INVENTORY_URL", "http://127.0.0.1:8001")
PAYMENT_URL = os.getenv("PAYMENT_URL", "http://127.0.0.1:8002")

# ─── 数据库配置 ────────────────────────────────────────────────────────────────
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "root123")
DB_NAME = os.getenv("DB_NAME", "mini_order")
DB_CHARSET = os.getenv("DB_CHARSET", "utf8mb4")
