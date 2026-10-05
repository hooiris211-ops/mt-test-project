"""
测试装饰器工具集。

包含：
- retry:    失败重试装饰器（带参数，三层结构）
- log_time: 打印函数耗时（不带参数，两层结构）
"""
import time
import functools
from typing import Callable, Type, Tuple
from functools import wraps
import random


# ─── retry 装饰器（带参数，三层结构）─────────────────────────────────────
def retry(times: int = 3, delay: float = 1.0, exceptions: Tuple[Type[Exception], ...] = (Exception,)):
    """
    重试装饰器。

    参数:
        times:      最大重试次数（不含首次调用）
        delay:      每次重试间隔秒数
        exceptions: 需要捕获的异常类型元组

    用法:
        @retry(times=3, delay=1.0)
        def call_api():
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
                        print(f"第 {attempt + 1} 次失败，{delay}s 后重试")
                        time.sleep(delay)
                    else:
                        raise last_exception

        return wrapper

    return decorator


# ─── log_time 装饰器（不带参数，两层结构）────────────────────────────────
def log_time(func):
    """打印函数耗时。"""

    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        print(f"【耗时】{func.__name__} {time.time() - start_time:.2f}s")
        return result

    return wrapper


# ─── 测试函数：验证 log_time ─────────────────────────────────────────────
@log_time
def demo():
    time.sleep(0.5)
    return 22


@log_time
def add(a, b):
    time.sleep(0.5)
    return a + b


@log_time
def greet(name, greeting="hello"):
    time.sleep(0.2)
    return f"{greeting}, {name}"


# ─── 测试函数：验证 retry ────────────────────────────────────────────────
# 笨办法版：重试逻辑写在函数体里
# def retry_call(times=3, delay=0.5):
#     for i in range(times):
#         try:
#             result = random_func()
#             return result
#         except Exception as e:
#             retries_left = times - i - 1
#             if retries_left == 0:
#                 raise
#             print(f"第 {i + 1} 次失败，还可重试 {retries_left} 次")
#             time.sleep(delay)

@retry(times=3, delay=0.5)
def random_func():
    """60% 概率成功，40% 概率失败"""
    random_num = random.randint(1, 10)
    if random_num < 4:
        raise Exception("随机失败")
    return "成功返回"


@retry(times=3, delay=0.5)
def divide(a, b):
    """除法运算，会随机失败"""
    print(f"  尝试计算 {a} / {b}")
    if random.random() < 0.5:
        raise Exception("随机失败")
    return a / b


def retry(times=3, delay=0.5):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for i in range(times):
                try:
                    result = func(*args, **kwargs)
                    return result
                except Exception as e:
                    retries_left = times - i - 1
                    if retries_left == 0:
                        raise
                    print(f"第 {i + 1} 次失败，还可重试 {retries_left} 次")
                    time.sleep(delay)

        return wrapper

    return decorator


# 装饰器版：加一行装饰器就自动拥有重试能力
@retry(times=3, delay=0.5)
def random_func_decorated():
    return random_func()


if __name__ == '__main__':
    try:
        print(divide(1, 3))
    except Exception as e:
        print(f"最终失败：{e}")

    # print("\n===== 装饰器版 random_func_decorated =====")
    # try:
    #     print(random_func_decorated())
    # except Exception as e:
    #     print(f"最终失败：{e}")
