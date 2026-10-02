# 这是模板文件，完整实现，无 TODO
"""
日志工具，基于 loguru 封装。

约定：
- 控制台：默认 WARNING 及以上；INFO 仅放行"请求 → / 响应 ←"
- 文件  ：DEBUG 全量留存（logs/test_YYYY-MM-DD.log），便于事后排查
"""
import sys
from pathlib import Path
from loguru import logger

# 日志输出目录（项目根目录下的 logs/）
LOG_DIR = Path(__file__).parent.parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

# 移除 loguru 默认的 stderr handler，重新配置
logger.remove()


def _console_filter(record) -> bool:
    """
    控制台 filter：
    - WARNING / ERROR / CRITICAL 一律放行
    - INFO  仅放行 message 以 → 或 ← 开头的（请求/响应行）
    - 其余全部隐藏
    """
    lvl = record["level"].name
    if lvl in ("WARNING", "ERROR", "CRITICAL"):
        return True
    if lvl == "INFO":
        msg = record["message"]
        return msg.startswith("→") or msg.startswith("←")
    return False


# ─── 控制台（精简） ─────────────────────────────────────────────────────────
logger.add(
    sys.stdout,
    format="<green>{time:HH:mm:ss.SSS}</green> | <level>{level: <7}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO",
    filter=_console_filter,
    colorize=True,
)

# ─── 文件：DEBUG 全量留存 ────────────────────────────────────────────────────
logger.add(
    LOG_DIR / "test_{time:YYYY-MM-DD}.log",
    rotation="00:00",          # 每天 0 点新建文件
    retention="30 days",       # 保留 30 天
    compression="zip",         # 压缩旧日志
    format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}",
    level="DEBUG",
    colorize=False,
)

# 对外暴露 logger 实例
get_logger = logger  # 外部使用时: from api_test.utils.logger import get_logger as log