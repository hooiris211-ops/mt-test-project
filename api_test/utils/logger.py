# 这是模板文件，完整实现，无 TODO
"""
日志工具，基于 loguru 封装。
统一管理全项目日志，支持控制台输出 + 文件留存。
"""
import sys
from pathlib import Path
from loguru import logger

# 日志输出目录（项目根目录下的 logs/）
LOG_DIR = Path(__file__).parent.parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

# 移除 loguru 默认的 stderr handler，重新配置
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO",
    colorize=True,
)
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
