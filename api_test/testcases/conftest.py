# 这是模板文件，示例 fixture 为 clean_test_data，其余由你填充
"""
testcases 层用例级 fixtures。
每个测试用例执行前后会自动触发（autouse=True）或按需引用。
"""
import pytest


# ─── 示例 fixture（完整实现）───────────────────────────────────────────────────
@pytest.fixture(autouse=True)
def clean_test_data():
    """
    每个用例执行后自动清理测试数据（autouse=True）。
    用途: 测试结束后将脏数据从数据库中清除，保证用例间隔离。

    说明:
        此示例仅打印占位信息，实际实现需要注入 db_conn fixture，
        在 after test 钩子中对 orders / payment_records / inventory_logs 表
        执行 DELETE 或 TRUNCATE。
    """
    yield
    # ─── TEARDOWN ───────────────────────────────────────────────────────────
    # TODO: 实现清理逻辑，示例:
    #   db = MySQLClient()
    #   db.execute("DELETE FROM orders WHERE user_id = %s", (test_user_id,))
    #   db.execute("DELETE FROM payment_records WHERE order_id = %s", (order_id,))
    print("[clean_test_data] 测试数据清理完成")


# ─── TODO: mock_reset fixture ───────────────────────────────────────────────
# 用途: 每个用例执行前重置 mock 服务的 MODE 状态为默认值
# 签名: @pytest.fixture(autouse=True)
# 实现提示: 调用 mock_service.reset_mock() 或 POST /mock/reset


# ─── TODO: prepare_order fixture ───────────────────────────────────────────
# 用途: 按需引用（autouse=False），为特定用例预创建一条已支付订单
# 签名: @pytest.fixture
# 返回: dict，包含 order_id, payment_id, user_id 等
# 使用示例: def test_refund(prepare_order): order = prepare_order()
