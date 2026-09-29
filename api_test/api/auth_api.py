# 这是模板文件，示例方法为 login，其余由你填充
"""
登录相关 API 封装。
API 层职责：解析 YAML 契约，调用 request_client，返回原始 response.json()。
"""
from pathlib import Path
from api_test.utils.yaml_loader import load_yaml, replace_vars
from api_test.utils.request_client import RequestClient
from api_test.config.settings import BASE_URL

DATA_DIR = Path(__file__).parent.parent / "data" / "api"


class AuthApi:
    """登录 API"""

    def __init__(self, client: RequestClient):
        self.client = client
        self.base_url = BASE_URL
        self._spec = load_yaml(str(DATA_DIR / "auth_api.yaml"))

    def login(self, **overrides):
        """
        登录。

        参数:
            **overrides: 覆盖 YAML 中默认字段（如 username、password）

        返回:
            接口响应的 JSON dict
        """
        spec = self._spec["login"]
        payload = {**spec.get("json", {}), **overrides}
        resp = self.client.post(spec["url"], json=payload)
        return resp.json()
