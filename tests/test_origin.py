"""origin 规范化模块的单元测试。

覆盖 v1.7.7 引入的 ``litebrowser.origin``：

* 默认端口补齐（``https://a.com`` == ``https://a.com:443``）；
* 跨端口、跨协议、跨主机的判定；
* IPv6 字面量、大小写、尾随点等归一化；
* 非法 URL、非法端口、opaque scheme 一律返回 ``None``（调用方按拒绝处理）；
* ``file:`` 的独立处理。

运行：
    python -m pytest tests/test_origin.py -v
"""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))

from litebrowser import origin as og  # noqa: E402


class EffectivePortTests(unittest.TestCase):
    def test_known_defaults(self):
        self.assertEqual(og.effective_port("http", None), 80)
        self.assertEqual(og.effective_port("https", None), 443)
        self.assertEqual(og.effective_port("ws", None), 80)
        self.assertEqual(og.effective_port("wss", None), 443)
        self.assertEqual(og.effective_port("ftp", None), 21)

    def test_explicit_port_wins(self):
        self.assertEqual(og.effective_port("https", 8443), 8443)

    def test_unknown_scheme_has_no_default(self):
        self.assertIsNone(og.effective_port("gopher", None))

    def test_case_insensitive(self):
        self.assertEqual(og.effective_port("HTTPS", None), 443)


class ParseOriginTests(unittest.TestCase):
    def test_http_default_port(self):
        self.assertEqual(og.parse_origin("http://example.com/a"), og.Origin("http", "example.com", 80))

    def test_https_default_port(self):
        self.assertEqual(
            og.parse_origin("https://example.com/a/b?c=1#d"),
            og.Origin("https", "example.com", 443),
        )

    def test_explicit_default_port_equals_implicit(self):
        self.assertEqual(
            og.parse_origin("https://example.com:443/"),
            og.parse_origin("https://example.com/"),
        )

    def test_host_is_lowercased(self):
        self.assertEqual(
            og.parse_origin("HTTPS://Example.COM/"),
            og.Origin("https", "example.com", 443),
        )

    def test_scheme_is_lowercased(self):
        self.assertEqual(og.parse_origin("HTTP://a.com").scheme, "http")

    def test_ipv4(self):
        self.assertEqual(og.parse_origin("http://127.0.0.1:8080/"), og.Origin("http", "127.0.0.1", 8080))

    def test_ipv6_brackets_are_stripped(self):
        self.assertEqual(og.parse_origin("http://[::1]:8080/"), og.Origin("http", "::1", 8080))

    def test_ipv6_default_port(self):
        self.assertEqual(og.parse_origin("https://[2001:db8::1]/"), og.Origin("https", "2001:db8::1", 443))

    def test_userinfo_does_not_affect_origin(self):
        self.assertEqual(
            og.parse_origin("https://user:pass@example.com/x"),
            og.Origin("https", "example.com", 443),
        )

    def test_trailing_dot_is_preserved_as_distinct_host(self):
        # 浏览器把 example.com. 视为不同 host 字符串（DNS 上等价，但 origin 不等）
        self.assertNotEqual(
            og.parse_origin("https://example.com./"),
            og.parse_origin("https://example.com/"),
        )

    def test_file_scheme_is_opaque(self):
        # v1.7.9：file: 不再是一个可比较的普通 origin（一律按 opaque 处理），
        # 否则任意本地 HTML 都会与内置错误页/警告页"同源"。
        self.assertIsNone(og.parse_origin("file:///C:/tmp/a.html"))
        self.assertFalse(
            og.same_origin("file:///C:/tmp/a.html", "file:///C:/other/b.html")
        )

    def test_empty_and_relative_urls_rejected(self):
        for bad in ("", "   ", "/relative/path", "a/b?c=1", "//example.com/x"):
            with self.subTest(url=bad):
                self.assertIsNone(og.parse_origin(bad))

    def test_missing_host_rejected(self):
        for bad in ("http:///path", "https://", "http://:8080/"):
            with self.subTest(url=bad):
                self.assertIsNone(og.parse_origin(bad))

    def test_invalid_port_rejected(self):
        for bad in ("http://a.com:abc/", "http://a.com:99999/", "http://a.com:-1/"):
            with self.subTest(url=bad):
                self.assertIsNone(og.parse_origin(bad))

    def test_opaque_schemes_rejected(self):
        for bad in (
            "about:blank",
            "about:srcdoc",
            "data:text/html,<h1>x</h1>",
            "blob:https://example.com/1234",
            "javascript:alert(1)",
            "view-source:https://example.com/",
        ):
            with self.subTest(url=bad):
                self.assertIsNone(og.parse_origin(bad))

    def test_unknown_scheme_rejected(self):
        for bad in ("gopher://example.com/", "ftp://example.com/x", "chrome://settings"):
            with self.subTest(url=bad):
                self.assertIsNone(og.parse_origin(bad))

    def test_ws_scheme_rejected_for_origin_trust(self):
        # ws/wss 不在可信 scheme 内（本程序不用它们承载 GM 消息）
        self.assertIsNone(og.parse_origin("ws://example.com/socket"))


class SameOriginTests(unittest.TestCase):
    def test_same(self):
        self.assertTrue(og.same_origin("https://a.com/x", "https://a.com/y?z=1"))

    def test_same_with_default_port(self):
        self.assertTrue(og.same_origin("https://a.com/", "https://a.com:443/"))
        self.assertTrue(og.same_origin("http://a.com/", "http://a.com:80/"))

    def test_different_port(self):
        self.assertFalse(og.same_origin("http://a.com:8080/", "http://a.com/"))
        self.assertFalse(og.same_origin("https://a.com:8443/", "https://a.com:443/"))

    def test_different_scheme_same_port_number(self):
        self.assertFalse(og.same_origin("http://a.com:443/", "https://a.com/"))

    def test_different_host(self):
        self.assertFalse(og.same_origin("https://a.com/", "https://b.com/"))

    def test_subdomain_is_different_origin(self):
        self.assertFalse(og.same_origin("https://a.com/", "https://sub.a.com/"))

    def test_ipv6_same(self):
        self.assertTrue(og.same_origin("http://[::1]:8080/x", "http://[::1]:8080/y"))

    def test_ipv6_different_port(self):
        self.assertFalse(og.same_origin("http://[::1]:8080/", "http://[::1]:9090/"))

    def test_invalid_sides_never_match(self):
        self.assertFalse(og.same_origin("about:blank", "about:blank"))
        self.assertFalse(og.same_origin("", ""))
        self.assertFalse(og.same_origin("https://a.com/", ""))


class WebOriginTests(unittest.TestCase):
    def test_http_and_https_are_web(self):
        self.assertTrue(og.is_web_origin(og.parse_origin("http://a.com/")))
        self.assertTrue(og.is_web_origin(og.parse_origin("https://a.com/")))

    def test_file_is_not_web(self):
        self.assertFalse(og.is_web_origin(og.parse_origin("file:///C:/x.html")))

    def test_none_is_not_web(self):
        self.assertFalse(og.is_web_origin(None))

    def test_secure_flag(self):
        self.assertTrue(og.parse_origin("https://a.com/").is_secure)
        self.assertFalse(og.parse_origin("http://a.com/").is_secure)


if __name__ == "__main__":
    unittest.main()
