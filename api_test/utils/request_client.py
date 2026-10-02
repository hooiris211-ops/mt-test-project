"""
HTTP 请求客户端（二次封装）。

基于 requests.Session() 封装：
- send_request(method, url, headers, *, params, json, form, file, **kwargs) 统一入口
- 自动补全 base_url，支持绝对 / 相对 URL
- 接入 api_test.utils.logger，打印【请求方式/URL/请求头/请求参数】与【响应状态码/响应内容】
- 统一 timeout = 10 秒
- 全局异常捕获：超时 / 连接错误 / HTTPError 等统一打日志后 raise
- 提供 close() 方法，用于 fixture teardown 释放连接
- 提供 _build_body(spec) 私有辅助：依据 spec['content_type'] 把 spec['json/form/file'] 自动
  分发到 requests 的 json=/data=/files= 参数。
- 提供 _check_consistency(spec) 私有辅助：发送前做静态校验，避免 GET 带 body、POST 缺
  content_type、content_type 与字段冲突等常见错误。

注意：URL 里不再做 ${var} 占位符替换。GET 的参数必须放在 params（query string）里。
"""
from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

import requests

from api_test.utils.logger import get_logger as log

log = log.bind(component="RequestClient") if hasattr(log, "bind") else log


class RequestClient:
    """统一 HTTP 客户端，支持 get / post / put / delete。"""

    DEFAULT_TIMEOUT: int = 10

    # 框架允许的 content_type 集合（用于 POST 校验）
    _ALLOWED_CONTENT_TYPES: Tuple[str, ...] = (
        "application/json",
        "application/x-www-form-urlencoded",
        "multipart/form-data",
    )

    def __init__(self, base_url: str = ""):
        """
        参数:
            base_url: 基础域名，url 字段若为相对路径则拼接此值
        """
        self.session: requests.Session = requests.Session()
        self.base_url: str = base_url or ""
        self.default_headers: dict = {"Content-Type": "application/json"}

    # ─── 统一入口 ──────────────────────────────────────────────────────────────
    def send_request(
        self,
        method: str,
        url: str,
        headers: Optional[dict] = None,
        *,
        params: Optional[dict] = None,
        json: Optional[dict] = None,
        form: Optional[dict] = None,
        file: Optional[dict] = None,
        **kwargs: Any,
    ) -> requests.Response:
        """
        统一请求入口。

        参数:
            method:  请求方式（不区分大小写），支持 get / post / put / delete
            url:     绝对 URL 或相对路径（自动拼接 base_url）
            headers: 额外请求头，会覆盖 default_headers 同名字段
            params:  query string 参数（GET 场景），由 spec['params'] 传入
            json:    JSON body，仅当 spec['content_type'] 声明为 application/json 时使用
            form:    表单 body，仅当 spec['content_type'] 声明为 application/x-www-form-urlencoded 时使用
            file:    文件上传 body，仅当 spec['content_type'] 声明为 multipart/form-data 时使用
                     形如 {"field_name": "file", "file_path": "/abs/path"}
            **kwargs: 透传给 requests.Session.request

        返回:
            requests.Response 对象

        抛出:
            ValueError:                参数不一致（GET 带 body / POST 缺 content_type 等）
            requests.exceptions.RequestException: 所有请求层异常（已记日志）
        """
        method_norm = (method or "").lower().strip()
        if method_norm not in {"get", "post", "put", "delete", "patch", "head", "options"}:
            raise ValueError(f"不支持的 HTTP 方法: {method!r}")

        # ─── 静态校验：method 与 body 是否一致 ──────────────────────────────────
        self._check_consistency(
            method=method_norm,
            content_type=(headers or {}).get("Content-Type", ""),
            json=json,
            form=form,
            file=file,
        )

        target_url = self._resolve_url(url)
        merged_headers = {**self.default_headers, **(headers or {})}

        # 透传超时：外部显式传 timeout 时优先使用
        if "timeout" not in kwargs:
            kwargs["timeout"] = self.DEFAULT_TIMEOUT

        # ─── 按 content_type 分发 body 到 requests 的对应参数 ────────────────────
        body_kwargs = self._dispatch_body(
            content_type=merged_headers.get("Content-Type", ""),
            json=json,
            form=form,
            file=file,
        )
        # multipart/form-data 时让 requests 自动生成 boundary，删掉 Content-Type
        if body_kwargs.get("files"):
            merged_headers.pop("Content-Type", None)

        # ─── 请求前日志 ────────────────────────────────────────────────────────
        log.info(
            "→ 请求  method={} url={} headers={} params={} body={}",
            method_norm.upper(),
            target_url,
            merged_headers,
            params,
            {k: v for k, v in body_kwargs.items() if k in ("json", "data", "files")} or None,
        )

        # ─── 实际请求 + 全局异常捕获 ──────────────────────────────────────────
        try:
            resp = self.session.request(
                method=method_norm,
                url=target_url,
                params=params,
                headers=merged_headers,
                **body_kwargs,
                **kwargs,
            )
        except requests.exceptions.Timeout as e:
            log.error("✗ 请求超时 method={} url={} err={}", method_norm.upper(), target_url, e)
            raise
        except requests.exceptions.ConnectionError as e:
            log.error("✗ 连接失败 method={} url={} err={}", method_norm.upper(), target_url, e)
            raise
        except requests.exceptions.RequestException as e:
            log.error("✗ 请求异常 method={} url={} err={}", method_norm.upper(), target_url, e)
            raise

        # ─── 响应后日志 ────────────────────────────────────────────────────────
        try:
            body_preview = resp.text[:2000]  # 防止超长响应刷屏
        except Exception:  # noqa: BLE001
            body_preview = "<unreadable body>"

        log.info(
            "← 响应  status_code={} body={}",
            resp.status_code,
            body_preview,
        )

        return resp

    # ─── 便捷方法（内部均走 send_request） ────────────────────────────────────
    def get(self, url: str, params: Optional[dict] = None,
            headers: Optional[dict] = None, **kwargs: Any) -> requests.Response:
        return self.send_request("get", url, headers=headers, params=params, **kwargs)

    def post(self, url: str, json: Optional[dict] = None,
             headers: Optional[dict] = None, **kwargs: Any) -> requests.Response:
        # 默认按 application/json 处理；form/file 请显式调用 send_request 或用 post_json/post_form/post_file
        return self.send_request("post", url, headers=headers, json=json, **kwargs)

    def put(self, url: str, json: Optional[dict] = None,
            headers: Optional[dict] = None, **kwargs: Any) -> requests.Response:
        return self.send_request("put", url, headers=headers, json=json, **kwargs)

    def delete(self, url: str, params: Optional[dict] = None,
               headers: Optional[dict] = None, **kwargs: Any) -> requests.Response:
        return self.send_request("delete", url, headers=headers, params=params, **kwargs)

    # ─── 生命周期 ──────────────────────────────────────────────────────────────
    def close(self) -> None:
        """关闭 Session，释放底层连接。fixture teardown 中调用。"""
        try:
            self.session.close()
        except Exception as e:  # noqa: BLE001
            log.warning("关闭 Session 失败: {}", e)

    # ─── 内部工具：URL 拼接 ─────────────────────────────────────────────────────
    def _resolve_url(self, url: str) -> str:
        """若 url 是相对路径，则与 base_url 拼接；绝对路径原样返回。"""
        if not url:
            raise ValueError("url 不能为空")
        if url.startswith("http://") or url.startswith("https://"):
            return url
        if not self.base_url:
            return url
        # 避免重复斜杠
        if self.base_url.endswith("/") and url.startswith("/"):
            return self.base_url + url[1:]
        if not self.base_url.endswith("/") and not url.startswith("/"):
            return self.base_url + "/" + url
        return self.base_url + url

    # ─── 内部工具：body 分发 ────────────────────────────────────────────────────
    @staticmethod
    def _dispatch_body(
        content_type: str,
        json: Optional[dict],
        form: Optional[dict],
        file: Optional[dict],
    ) -> Dict[str, Any]:
        """
        根据 Content-Type 把 json/form/file 分发到 requests 的对应 kwarg。

        返回:
            dict，例如 {"json": {...}} / {"data": {...}} / {"files": {...}}
        """
        ct = (content_type or "").lower()

        # application/json：放 json
        if "application/json" in ct:
            return {"json": json} if json is not None else {}

        # application/x-www-form-urlencoded：放 data
        if "application/x-www-form-urlencoded" in ct:
            return {"data": form} if form is not None else {}

        # multipart/form-data：放 files
        if "multipart/form-data" in ct:
            if not file:
                return {}
            field_name = file.get("field_name", "file")
            file_path = file.get("file_path")
            if not file_path:
                raise ValueError("multipart/form-data 必须指定 file.file_path")
            return {"files": {field_name: open(file_path, "rb")}}

        # GET/DELETE 等无 body
        return {}

    # ─── 内部工具：静态校验 ────────────────────────────────────────────────────
    @staticmethod
    def _check_consistency(
        method: str,
        content_type: str,
        json: Optional[dict],
        form: Optional[dict],
        file: Optional[dict],
    ) -> None:
        """
        发送前做静态校验，避免常见 YAML 字段错用。
        """
        ct = (content_type or "").lower()

        # GET 不允许带 body
        if method == "get":
            for name, val in (("json", json), ("form", form), ("file", file)):
                if val not in (None, {}, ""):
                    raise ValueError(
                        f"GET 请求不应带 {name} body，当前 {name}={val}"
                    )

        # POST 必须明确 content_type（且必须在白名单内）
        if method == "post":
            if not ct:
                raise ValueError(
                    "POST 请求必须声明 Content-Type（application/json / "
                    "application/x-www-form-urlencoded / multipart/form-data）"
                )
            if not any(allowed in ct for allowed in RequestClient._ALLOWED_CONTENT_TYPES):
                raise ValueError(
                    f"POST 请求的 Content-Type 必须是 {RequestClient._ALLOWED_CONTENT_TYPES} 之一，"
                    f"当前={content_type!r}"
                )

            # content_type 与字段必须严格一致
            if "application/json" in ct and (form not in (None, {}) or file not in (None, {})):
                raise ValueError("application/json 不应同时配 form / file 字段")
            if "application/x-www-form-urlencoded" in ct and (json not in (None, {}) or file not in (None, {})):
                raise ValueError("x-www-form-urlencoded 不应同时配 json / file 字段")
            if "multipart/form-data" in ct and (json not in (None, {}) or form not in (None, {})):
                raise ValueError("multipart/form-data 不应同时配 json / form 字段")