"""URL origin 规范化与比较。

只做一件事，但要做对：把两个 URL 归一成可比较的 ``(scheme, host, effective port)``，
供 WebView2 的 web message 来源校验使用。

为什么需要单独一个模块：

* ``urlsplit().hostname`` 会做小写与 IPv6 去括号，但**不会补齐默认端口**，
  于是 ``https://a.com`` 与 ``https://a.com:443`` 会被朴素字符串比较判成不同源；
* 反过来，如果把 port 直接丢掉再比，``http://a.com:8080`` 与 ``http://a.com:80``
  又会被判成同源——这会让同一台主机上的另一个服务冒充当前页面；
* 浏览器语义里还有一批 scheme 是 **opaque origin**（``about:`` / ``data:`` /
  ``blob:`` / ``javascript:``），它们彼此从不同源，也绝不等于任何网络 origin。

本模块零依赖（只用标准库），因此既能在引擎里用，也能被单元测试直接覆盖。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlsplit

#: 有明确默认端口的 scheme（RFC 3986 / 浏览器实现）
_DEFAULT_PORTS = {
    "http": 80,
    "https": 443,
    "ws": 80,
    "wss": 443,
    "ftp": 21,
}

#: 允许出现在 origin 比较里的 scheme
_TRUSTED_SCHEMES = frozenset({"http", "https", "file"})

#: 明确视作 opaque origin 的 scheme（一律拒绝）
_OPAQUE_SCHEMES = frozenset(
    {
        "about",
        "data",
        "blob",
        "javascript",
        "vbscript",
        "filesystem",
        "view-source",
        "chrome",
        "edge",
        "wyciwyg",
        "mailto",
        "tel",
    }
)


@dataclass(frozen=True)
class Origin:
    """一个已规范化的 origin。"""

    scheme: str
    host: str
    port: Optional[int]

    def __str__(self) -> str:  # pragma: no cover - 仅调试用
        if self.port is None:
            return f"{self.scheme}://{self.host}"
        return f"{self.scheme}://{self.host}:{self.port}"

    @property
    def is_web(self) -> bool:
        """是否为可发起网络请求的 origin（http / https）。"""
        return self.scheme in ("http", "https")

    @property
    def is_secure(self) -> bool:
        """是否为安全上下文（https）。"""
        return self.scheme == "https"


def effective_port(scheme: str, port: Optional[int]) -> Optional[int]:
    """返回生效端口：显式端口优先，否则用 scheme 的默认端口。"""
    if port is not None:
        return port
    return _DEFAULT_PORTS.get((scheme or "").lower())


def parse_origin(url: str) -> Optional[Origin]:
    """把 URL 归一成 :class:`Origin`；无法安全判定时返回 ``None``。

    返回 ``None`` 的情形都应当被调用方当作"拒绝"：

    * 空串、相对路径、只有 scheme 没有 host 的 http(s) URL；
    * 端口非法（``https://a.com:abc/``）或越界；
    * ``about:`` / ``data:`` / ``blob:`` / ``javascript:`` 等 opaque origin；
    * 不认识的 scheme。
    """
    text = (url or "").strip()
    if not text:
        return None
    try:
        parts = urlsplit(text)
    except ValueError:
        return None

    scheme = (parts.scheme or "").lower()
    if not scheme:
        return None
    if scheme in _OPAQUE_SCHEMES:
        return None
    if scheme not in _TRUSTED_SCHEMES:
        return None

    if scheme == "file":
        # v1.7.9：file: 一律视为 opaque origin（返回 None）。旧版把所有
        # file:// 归成同一个 Origin("file","",None)，任何本地 HTML 都能与
        # 内置错误页/警告页"同源"并通过来源校验；浏览器语义里 file 也不是
        # 一个可比较的普通 origin。
        return None

    try:
        host = (parts.hostname or "").lower()
    except ValueError:  # 非法 IPv6 字面量
        return None
    if not host:
        return None

    try:
        port = parts.port
    except ValueError:  # 端口不是数字或越界
        return None
    if port is not None and not (0 < port < 65536):
        return None

    return Origin(scheme, host, effective_port(scheme, port))


def same_origin(url_a: str, url_b: str) -> bool:
    """两个 URL 是否同源（scheme + host + 生效端口全部相等）。"""
    a = parse_origin(url_a)
    b = parse_origin(url_b)
    if a is None or b is None:
        return False
    return a == b


def is_web_origin(origin: Optional[Origin]) -> bool:
    """是否为 http/https origin（允许调用特权 GM API 的前提）。"""
    return origin is not None and origin.is_web


__all__ = [
    "Origin",
    "effective_port",
    "parse_origin",
    "same_origin",
    "is_web_origin",
]
