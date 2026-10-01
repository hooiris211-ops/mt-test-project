# 这是模板文件，示例方法为 connect/query_one，其余由你填充
"""
MySQL 数据库客户端，基于 pymysql 封装。
提供基础 CRUD 操作，减少重复连接代码。
"""
import pymysql
from typing import Optional, Dict, Any, List
from api_test.config.settings import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET


class MySQLClient:
    """轻量级 MySQL 客户端（连接式，用完即关）"""

    def __init__(self,
                 hosts: str = DB_HOST,
                 port: int = DB_PORT,
                 user: str = DB_USER,
                 password: str = DB_PASSWORD,
                 database: str = DB_NAME,
                 charset: str = DB_CHARSET):
        self.cfg = dict(host=hosts, port=port, user=user, password=password,
                        database=database, charset=charset)

    def connect(self):
        """
        建立数据库连接（示例实现）。
        """
        return pymysql.connect(**self.cfg)

    def query_one(self, sql: str, params: Optional[tuple] = None) -> Optional[Dict[str, Any]]:
        """
        查询单条记录（示例实现）。

        参数:
            sql:     SELECT 语句
            params:  占位符参数元组

        返回:
            字典形式的单行记录，或 None
        """
        conn = self.connect()
        try:
            with conn.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(sql, params or ())
                return cursor.fetchone()
        finally:
            conn.close()


# ─── TODO: 实现 query_all ────────────────────────────────────────────────────
# 用途: 查询多条记录
# 签名: def query_all(self, sql: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]


# ─── TODO: 实现 execute ──────────────────────────────────────────────────────
# 用途: 执行 INSERT / UPDATE / DELETE 语句
# 签名: def execute(self, sql: str, params: Optional[tuple] = None) -> int (affected_rows)


# ─── TODO: 实现 close ───────────────────────────────────────────────────────
# 用途: 关闭连接池（如果使用连接池模式）
# 注意: 连接式客户端（connect 用完即关）可省略此方法
