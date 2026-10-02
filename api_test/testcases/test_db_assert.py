"""
数据库断言用例。

⚠️ 这是一个模板示例（仅保留 1 个示范用例骨架）。
   自己加新用例时，按下面的注释块复制即可。

依赖：
  - api_test.testcases.conftest.db          ←  db fixture 共享定义位置
  - api_test.db.mysql_client.MySQLClient    ←  提供 query_one
  - api_test.utils.assert_util.assert_db_equal

注意：本框架已改为「请求头 X-Mock-Mode 控制」模式。
      如需测试不同响应场景，请在调用 service 时传入 mock_mode 参数。
"""
from __future__ import annotations

import pytest