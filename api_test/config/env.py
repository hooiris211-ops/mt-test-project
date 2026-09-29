# 这是模板文件，完整实现，无 TODO
"""
环境配置加载器，读取 api_test/data/env/{env_name}.yaml。
"""
import yaml
from pathlib import Path

ENV_DIR = Path(__file__).parent.parent / "data" / "env"


def load_env(env_name: str) -> dict:
    """
    读取指定环境名称的 YAML 配置文件。

    参数:
        env_name: 环境名，如 'dev'、'test'

    返回:
        配置字典，示例结构:
            {
                "base_url": "http://127.0.0.1:8000",
                "db": {"host": "...", "port": 3306, ...}
            }
    """
    env_file = ENV_DIR / f"{env_name}.yaml"
    if not env_file.exists():
        raise FileNotFoundError(f"环境配置文件不存在: {env_file}")
    with open(env_file, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
