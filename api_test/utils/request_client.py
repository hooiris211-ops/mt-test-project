# 这是模板文件，完整实现了 get/post，其余由你填充
"""
HTTP 请求客户端，基于 requests.Session 封装。
全局复用 Session，复用 TCP 连接，提升性能。
"""
import requests
from typing import Optional


class RequestClient:
    """统一 HTTP 客户端"""

    def __init__(self, base_url: str = ""):
        self.session = requests.Session()
        self.base_url = base_url
        self.default_headers = {"Content-Type": "application/json"}

    def get(self, url: str, params: Optional[dict] = None, headers: Optional[dict] = None, **kwargs):
        """
        GET 请求。
        url 支持绝对路径或相对路径（相对 base_url）。
        """
        target = url if url.startswith("http") else f"{self.base_url}{url}"
        return self.session.get(target, params=params, headers=headers, **kwargs)

    def post(self, url: str, json: Optional[dict] = None, data: Optional[dict] = None,
             headers: Optional[dict] = None, **kwargs):
        """
        POST 请求。
        json 和 data 二选一，优先使用 json。
        """
        target = url if url.startswith("http") else f"{self.base_url}{url}"
        merged_headers = {**self.default_headers, **(headers or {})}
        return self.session.post(target, json=json, data=data, headers=merged_headers, **kwargs)

    # TODO: 实现 PUT 方法
    # 契约: PUT /xxx，入参 { ... }，返回 Response

    # TODO: 实现 DELETE 方法
    # 契约: DELETE /xxx/{id}，返回 Response

    def close(self):
        self.session.close()
