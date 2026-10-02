# 这是完整实现，无 TODO
"""
全局配置，读取 .env 环境变量 + yaml 环境配置。
敏感信息（账号密码）从 .env 读取，环境差异从 yaml 读取。
必须在项目根目录放置 .env 文件，参考 .env.example 格式。
"""
import os
from pathlib import Path

# ─── 手动读取 .env 到 os.environ ──────────────────────────────────────────────
# 不用 load_dotenv，避免 python-dotenv 版本兼容问题
# 路径反推：config → api_test → 项目根，不依赖当前工作目录
ROOT_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = ROOT_DIR / ".env"

if not ENV_FILE.exists():
    raise FileNotFoundError(f"未找到 .env 文件，请确认路径：{ENV_FILE}")

with open(ENV_FILE, "r", encoding="utf-8-sig") as f:
    for line in f:
        line = line.strip()
        # 跳过空行和注释
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ[key] = value


# ─── 从 .env 读取敏感信息 ──────────────────────────────────────────────────────
DB_HOST = os.getenv("DB_HOST")               # 必填
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER")               # 必填
DB_PASSWORD = os.getenv("DB_PASSWORD")       # 必填
DB_CHARSET = os.getenv("DB_CHARSET", "utf8mb4")  # 保留导出，兼容 mysql_client.py


# ─── 从 yaml 读取环境差异 ─────────────────────────────────────────────────────
ENV_NAME = os.getenv("ENV", "dev")
ENV_DIR = Path(__file__).parent.parent / "data" / "env"
_yaml_config = {}

if ENV_NAME:
    env_file = ENV_DIR / f"{ENV_NAME}.yaml"
    if env_file.exists():
        import yaml
        with open(env_file, "r", encoding="utf-8") as f:
            _yaml_config = yaml.safe_load(f) or {}

BASE_URL = _yaml_config.get("base_url", "")
INVENTORY_URL = _yaml_config.get("inventory_url", "")
PAYMENT_URL = _yaml_config.get("payment_url", "")
DB_NAME = _yaml_config.get("db", {}).get("name", "")


# ─── 验证必填配置 ──────────────────────────────────────────────────────────────
_required_from_env = {
    "DB_HOST": DB_HOST,
    "DB_USER": DB_USER,
    "DB_PASSWORD": DB_PASSWORD,
}
_missing = [k for k, v in _required_from_env.items() if not v]
if _missing:
    raise ValueError(f"缺少必填环境变量: {', '.join(_missing)}，请检查 .env 文件")