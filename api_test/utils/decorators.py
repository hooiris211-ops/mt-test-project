# 这是模板文件，示例装饰器为 retry，其余由你填充
"""
测试装饰器工具集。
"""
import time
import functools
from typing import Callable, Type, Tuple


def retry(times: int = 3, delay: float = 1.0, exceptions: Tuple[Type[Exception], ...] = (Exception,)):
    """
    重试装饰器（示例实现，可直接使用）。

    参数:
        times:      最大重试次数（不含首次调用）
        delay:       每次重试间隔秒数
        exceptions:  需要捕获的异常类型元组

    示例:
        @retry(times=3, delay=1.0)
        def call_api():
            ...

        @retry(times=5, delay=0.5, exceptions=(AssertionError, TimeoutError))
        def fragile_test():
            ...
    """
    def decorator(func: Callable):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < times:
                        time.sleep(delay)
                    else:
                        raise last_exception
        return wrapper
    return decorator


# ─── TODO: 实现 log_time 装饰器 ─────────────────────────────────────────────
# 用途: 打印函数执行耗时（从函数进入前到函数返回），自动注入到日志
# 签名建议: def log_time(func) -> Callable
# 示例输出: [test_smoke.py::test_login_success] 执行耗时: 0.231s


# ─── TODO: 实现 db_clean 装饰器 ─────────────────────────────────────────────
# 用途: 在测试函数执行前后自动清理（TEARDOWN）或初始化（SETUP）测试数据库数据
# 签名建议: def db_clean(tables: List[str], mode: str = "truncate")
# mode 可选 truncate / delete / drop_create
# 注意: 需要配合 pytest fixture 获取 db connection
