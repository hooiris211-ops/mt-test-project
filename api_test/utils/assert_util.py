# 这是模板文件，示例方法为 assert_code，其余由你填充
"""
测试断言工具集。
封装常用断言，减少重复代码，提升失败信息的可读性。
"""

from typing import Any, Dict, Optional

from api_test.utils.logger import get_logger as log

def assert_code(response: dict, expected: int = 0, msg: Optional[str] = None):
    """
    断言接口响应的 code 字段（示例实现，可直接使用）。

    参数:
        response:   接口返回的 dict（通常为 response.json()）
        expected:   期望的 code 值，默认为 0
        msg:        自定义错误信息

    示例:
        assert_code(resp, expected=0)
        assert_code(resp, expected=200, msg="登录接口返回非 0")
    """
    actual = response.get("code", response.get("status_code", None))
    err_msg = msg or f"期望 code={expected}，实际 code={actual}，响应: {response}"
    assert actual == expected, err_msg


# ─── 新增方法 ────────────────────────────────────────────────────────────────

def assert_field_exists(data: dict, field_path: str) -> None:
    """
    断言 data 中存在指定字段路径，支持嵌套与 list 索引。

    参数:
        data:       待校验的 dict
        field_path: 字段路径，使用 "." 分层，支持 list 索引，例如
                    "data.order_id"、"data.user.token"、"data.items.0.id"

    异常:
        AssertionError: 当字段路径不存在时抛出
    """
    keys = field_path.split(".")
    current: Any = data
    for key in keys:
        # 当前节点是 list：用 int(key) 当索引
        if isinstance(current, list):
            try:
                idx = int(key)
            except ValueError:
                raise AssertionError(
                    f"字段 {field_path} 不存在：当前位置是 list，"
                    f"key '{key}' 不是合法索引，实际 data: {_truncate(data)}"
                )
            if idx < 0 or idx >= len(current):
                raise AssertionError(
                    f"字段 {field_path} 不存在：list 索引 {idx} 越界 "
                    f"(len={len(current)})，实际 data: {_truncate(data)}"
                )
            current = current[idx]
            continue

        # 当前节点是 dict：判断 key 是否存在
        if not isinstance(current, dict) or key not in current:
            raise AssertionError(
                f"字段 {field_path} 不存在：缺少 '{key}'，实际 data: {_truncate(data)}"
            )
        current = current[key]

    log.info(f"断言字段存在通过：{field_path}")


def assert_json_contains(actual: dict, expected: dict, prefix: str = "") -> None:
    """
    断言 actual 中"包含" expected 里声明的所有字段和值（部分匹配）。

    - 递归遍历 expected；若 expected 的值是 dict，则递归校验 actual 对应子结构。
    - 若 expected 的值不是 dict，则直接比较 actual[key] 与 expected[key] 是否相等。
    - actual 中允许出现 expected 之外的额外字段。
    - 失败时抛 AssertionError，信息包含完整路径、期望值与实际值。

    参数:
        actual:   实际响应 dict
        expected: 期望包含的字段/值 dict
        prefix:   递归时使用的路径前缀，内部递归调用使用，对外调用可省略

    异常:
        AssertionError: 当 actual 缺少 expected 中的某个 key，或值不相等时抛出
    """
    for key, exp_val in expected.items():
        full_path = f"{prefix}.{key}" if prefix else key

        # actual 缺少该 key
        if key not in actual:
            raise AssertionError(
                f"JSON 部分匹配失败：路径 '{full_path}' 在 actual 中不存在，"
                f"期望值 {exp_val!r}"
            )

        act_val = actual[key]

        # 期望值是 dict：递归
        if isinstance(exp_val, dict):
            if not isinstance(act_val, dict):
                raise AssertionError(
                    f"JSON 部分匹配失败：路径 '{full_path}' 类型不匹配，"
                    f"期望 dict，实际 {type(act_val).__name__}={act_val!r}"
                )
            assert_json_contains(act_val, exp_val, prefix=full_path)
            continue

        # 期望值不是 dict：直接比较
        if act_val != exp_val:
            raise AssertionError(
                f"JSON 部分匹配失败：路径 '{full_path}'，期望 {exp_val!r}，实际 {act_val!r}"
            )

    log.info(f"JSON 部分匹配通过：prefix={prefix or '<root>'}")


def assert_db_equal(actual, expected, field_name: str) -> None:
    """
    断言数据库字段值与期望值相等。

    参数:
        actual:    实际值（从 DB 查得）
        expected:  期望值
        field_name: 字段名（用于失败时定位）

    异常:
        AssertionError: 当 actual != expected 时抛出
    """
    if actual != expected:
        raise AssertionError(
            f"字段 {field_name} 断言失败：期望 {expected}，实际 {actual}"
        )
    log.info(f"DB 断言通过：{field_name}={actual}")


def _truncate(obj: Any, limit: int = 500) -> str:
    """
    将对象序列化为字符串并截断，避免 AssertionError 信息过长。
    """
    try:
        s = str(obj)
    except Exception:
        s = repr(obj)
    if len(s) > limit:
        return s[:limit] + f"... (truncated, total {len(s)} chars)"
    return s


