# 这是模板文件，完整实现，无 TODO
"""
YAML 数据加载器，支持 ${var} 占位符替换。
"""
import yaml
import re
from pathlib import Path


def load_yaml(path: str) -> dict:
    """
    读取并解析 YAML 文件。

    参数:
        path: YAML 文件路径（支持相对路径或绝对路径）

    返回:
        解析后的字典
    """
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def replace_vars(data, **kwargs) -> dict:
    """
    递归遍历字典/列表/字符串，将 ${var_name} 替换为传入的 kwargs 值。

    参数:
        data: 任意结构（dict / list / str / 其他）
        **kwargs: 变量名=值

    示例:
        replace_vars({"url": "${BASE_URL}/api"}, BASE_URL="http://host")
        # => {"url": "http://host/api"}

    返回:
        替换后的同类型结构
    """
    if isinstance(data, dict):
        return {k: replace_vars(v, **kwargs) for k, v in data.items()}
    elif isinstance(data, list):
        return [replace_vars(item, **kwargs) for item in data]
    elif isinstance(data, str):
        def replacer(m):
            key = m.group(1)
            return str(kwargs.get(key, m.group(0)))  # 未找到时保留原样
        return re.sub(r'\$\{(\w+)\}', replacer, data)
    else:
        return data
