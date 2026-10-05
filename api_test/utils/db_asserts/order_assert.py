from api_test.db.mysql_client import MySQLClient


def assert_order_status(db: MySQLClient, order_id: str, expected: str):
    """断言订单状态"""
    row = db.query_one(
        "SELECT status FROM orders WHERE order_id = %s", (order_id,)
    )
    assert row is not None, f"订单 {order_id} 在数据库中不存在"
    assert row["status"] == expected, (
        f"订单 {order_id} 状态错误：期望 {expected}，实际 {row['status']}"
    )


def assert_order_exists(db: MySQLClient, order_id: str):
    """断言订单存在"""
    row = db.query_one(
        "SELECT status FROM orders WHERE order_id = %s", (order_id,)
    )
    assert row is not None, f"订单 {order_id} 不存在"


def assert_order_not_exists(db:MySQLClient, order_id:str):
    """断言订单不存在"""
    row = db.query_one(
        "SELECT 1 FROM orders WHERE order_id = %s", (order_id,)
    )
    assert row is None, f"订单 {order_id} 存在"
