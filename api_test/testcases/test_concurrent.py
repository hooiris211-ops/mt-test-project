"""
并发用例骨架（暂无示例用例，按 docs/testcases.md 自行补全）。

说明：依赖 pytest-xdist（运行加 -n auto）。
"""
from __future__ import annotations

# ─── 以下是需要你补全的用例骨架 ────────────────────────────────────────────────
# TODO: test_concurrent_order_creation     - 多线程并发下单（TC-CON-01）
# TODO: test_concurrent_payment_idempotent - 多线程并发支付，幂等性（TC-CON-02）
# TODO: test_inventory_error_degrade       - 库存桩 error，降级处理（TC-CON-03）
# TODO: test_payment_timeout_recoverable   - 支付桩 timeout，超时追溯（TC-CON-04）