"""
YAML 数据加载器（通用工具）。

提供三个方法：
- load_yaml(file_name)：读取 api_test/data/api/ 下的 YAML 文件，返回 dict
- get_api_data(file_name, api_name)：直接返回 YAML 中指定接口（接口名）对应的配置字典
- replace_vars(data, **kwargs)：递归遍历 dict / list / str，将 ${var} 占位符替换为传入的值

路径拼接一律基于项目根目录，避免相对路径问题。
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

# 项目根目录：api_test/utils/yaml_loader.py -> api_test/utils -> api_test -> 项目根
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent.parent
API_DATA_DIR: Path = PROJECT_ROOT / "api_test" / "data" / "api"


def load_yaml(file_name: str) -> dict:
    """
    读取 api_test/data/api/ 目录下指定 YAML 文件。

    参数:
        file_name: 文件名（不含路径），如 "auth_api.yaml"；也兼容传入带路径的文件名

    返回:
        解析后的字典

    抛出:
        FileNotFoundError: 文件不存在
        yaml.YAMLError:   YAML 格式错误
    """
    # 兼容传入 "auth_api.yaml" 或 "subdir/auth_api.yaml"
    candidate = Path(file_name)
    if candidate.is_absolute() or candidate.parent != Path("."):
        yaml_path = candidate
    else:
        yaml_path = API_DATA_DIR / file_name

    if not yaml_path.exists():
        raise FileNotFoundError(f"YAML 文件不存在: {yaml_path}")

    with open(yaml_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data or {}


def get_api_data(file_name: str, api_name: str) -> dict:
    """
    直接返回 YAML 中指定接口（接口名）的配置字典。

    参数:
        file_name: YAML 文件名（不含路径），如 "order_api.yaml"
        api_name:  接口名称（YAML 顶层 key），如 "create_order"

    返回:
        接口配置字典，结构示例:
            {
              "name": "...",
              "method": "post",
              "url": "/api/order/create",
              "headers": {...},
              "params": {...},
              "json":    {...},
              "expected": {...},
            }

    Raises:
        KeyError: 接口名在文件中找不到
    """
    data = load_yaml(file_name)
    if api_name not in data:
        raise KeyError(
            f"接口 '{api_name}' 在 '{file_name}' 中不存在，可用接口: {list(data.keys())}"
        )
    return data[api_name]


# ─── 占位符替换 ────────────────────────────────────────────────────────────────
_PLACEHOLDER_RE = re.compile(r"\$\{(\w+)\}")


def _replace_in_str(value: str, kwargs: dict) -> str:
    def _do_repl(m: re.Match) -> str:
        key = m.group(1)
        if key in kwargs:
            return str(kwargs[key])
        # 变量缺失时保留原样，方便定位问题
        return m.group(0)

    return _PLACEHOLDER_RE.sub(_do_repl, value)


def replace_vars(data: Any, **kwargs) -> Any:
    """
    递归遍历 dict / list / str，将字符串中的 ${var_name} 占位符替换为 kwargs 中的值。

    支持嵌套字典、嵌套列表、混合结构；其他类型原样返回。

    参数:
        data:  任意结构（dict / list / str / 其他）
        **kwargs: 变量名=值，例如 user_id=1, token="abc"

    示例:
        replace_vars({"url": "/order/${oid}", "ids": ["${a}", "${b}"]}, oid="x", a=1, b=2)
        # => {"url": "/order/x", "ids": ["1", "2"]}

    返回:
        替换后的同类型结构（dict 返回 dict，list 返回 list，str 返回 str，其他原样返回）
    """
    if isinstance(data, dict):
        return {k: replace_vars(v, **kwargs) for k, v in data.items()}
    if isinstance(data, list):
        return [replace_vars(item, **kwargs) for item in data]
    if isinstance(data, str):
        return _replace_in_str(data, kwargs)
    return data