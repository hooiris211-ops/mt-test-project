# 这是模板文件，示例方法为 assert_code，其余由你填充
"""
测试断言工具集。
封装常用断言，减少重复代码，提升失败信息的可读性。
"""
from typing import Any, Optional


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


# ─── TODO: 实现 assert_field_exists ─────────────────────────────────────────
# 用途: 断言响应 JSON 中指定字段存在且非 None
# 签名建议: def assert_field_exists(data: dict, field: str, parent_path: str = "")
# 失败示例: assert_field_exists(resp["data"], "token", parent_path="data")


# ─── TODO: 实现 assert_db_equal ─────────────────────────────────────────────
# 用途: 断言数据库查询结果与期望值一致（用于验证数据持久化正确性）
# 签名建议: def assert_db_equal(db_conn, table: str, conditions: dict, expected_field: str, expected_value: Any)
