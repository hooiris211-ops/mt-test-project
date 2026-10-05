# 这是模板文件，示例方法为 connect/query_one，其余由你填充
"""
MySQL 数据库客户端，基于 pymysql 封装。
提供基础 CRUD 操作，减少重复连接代码。
"""
import pymysql
from pymysql.cursors import DictCursor
from typing import Optional, Dict, Any, List
from api_test.config.settings import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET


class MySQLClient:
    def __init__(self, host=DB_HOST, port=DB_PORT, user=DB_USER,
                 password=DB_PASSWORD, database=DB_NAME, charset=DB_CHARSET):
        self.cfg = dict(host=host, port=port, user=user, password=password,
                        database=database, charset=charset)
        self._conn = None    # ← 缓存连接

    def connect(self):
        """获取连接：首次创建，之后复用。"""
        if self._conn is None or not self._conn.open:
            self._conn = pymysql.connect(**self.cfg, autocommit=True)  # ← 加 autocommit=True
        return self._conn

    def close(self):
        """关闭缓存的连接（由 session fixture 的 teardown 调用）。"""
        if self._conn:
            try:
                self._conn.close()
            finally:
                self._conn = None

    def query_one(self, sql, params=None):
        conn = self.connect()
        with conn.cursor(DictCursor) as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchone()
        # ← 不再 finally close，连接由 close() 统一管理

    def query_all(self, sql, params=None):
        conn = self.connect()
        with conn.cursor(DictCursor) as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchall()

    def execute(self, sql, params=None):
        conn = self.connect()
        try:
            with conn.cursor() as cursor:
                affected = cursor.execute(sql, params or ())
            conn.commit()
            return affected
        except Exception:
            conn.rollback()
            raise