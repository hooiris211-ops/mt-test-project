from api_test.db.mysql_client import MySQLClient


def assert_payment_status(db: MySQLClient, payment_id: str, expected: str):
    """断言支付状态"""
    row = db.query_one(
        "select status from payment_records where payment_id = %s limit 1", (payment_id,)
    )
    assert row is not None, f"支付记录 {payment_id} 在数据库中不存在"
    assert row["status"] == expected, (
        f"支付 {payment_id} 状态错误：期望 {expected}，实际 {row['status']}"
    )


def assert_payment_exists(db: MySQLClient, payment_id: str):
    """断言支付记录存在"""
    row = db.query_one(
        "select 1 from payment_records where payment_id = %s", (payment_id,)
    )
    assert row is not None, f"支付记录 {payment_id} 不存在"


def assert_payment_not_exists(db: MySQLClient, payment_id: str):
    """断言支付记录不存在"""
    row = db.query_one(
        "select 1 from payment_records where payment_id = %s", (payment_id,)
    )
    assert row is None, f"支付记录 {payment_id} 存在"