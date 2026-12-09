"""v1.7.6 安全加固的回归测试。

覆盖这一版修掉的几条链路（任何一条回退都应该让测试变红）：

* ``safefetch.request`` 只放行 http/https、拒绝内网地址、过滤危险请求头；
* ``userscripts._perform_request`` 不再能读 ``file://`` 本地文件（旧版最严重的问题）；
* ``handle_gm_message`` 的 ``open`` / ``value`` / ``menu`` 分支自带权限校验；
* ``MainWindow._on_command`` 的 ``lite:allow`` 只能放行"当前被拦下的地址"；
* ``WebView2Engine._message_source_ok`` 拒绝跨源 web message。

运行：
    python -m pytest tests -v
或：
    python -m unittest tests.test_security_hardening -v
"""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))

from litebrowser import safefetch  # noqa: E402
from litebrowser import userscripts as us  # noqa: E402


# --------------------------------------------------------------------------- #
# 替身对象
# --------------------------------------------------------------------------- #
class _FakeStore:
    """只实现 handle_gm_message 用到的几个接口。"""

    def __init__(self, ids=()):
        self.ids = set(ids)
        self.values: dict[tuple[str, str], object] = {}
        self.menu_commands: dict[str, list] = {}

    def at(self, script_id):
        return object() if script_id in self.ids else None

    def set_value(self, script_id, key, value):
        self.values[(script_id, key)] = value

    def delete_value(self, script_id, key):
        self.values.pop((script_id, key), None)


class _FakeEngine:
    def __init__(self, url="https://example.com/page", blocked=""):
        self._url = url
        self._blocked_url = blocked
        self._error_url = ""
        self._allow_once: set[str] = set()
        self.loaded: list[str] = []

    def current_url(self):
        return self._url

    def load(self, url):
        self.loaded.append(url)


class _FakeWindow:
    def home_url(self):
        return "https://home.example/"

    def _accept_ad_pick(self, engine, command):
        self.picked = (engine, command)


class _Args:
    def __init__(self, source):
        self.Source = source


# --------------------------------------------------------------------------- #
# safefetch.request：scheme 与地址校验
# --------------------------------------------------------------------------- #
class SafeRequestSchemeTests(unittest.TestCase):
    def test_file_scheme_rejected(self):
        with self.assertRaises(safefetch.UnsupportedScheme):
            safefetch.request("file:///C:/Windows/win.ini")

    def test_javascript_scheme_rejected(self):
        with self.assertRaises(safefetch.UnsupportedScheme):
            safefetch.request("javascript:alert(1)")

    def test_data_scheme_rejected(self):
        with self.assertRaises(safefetch.UnsupportedScheme):
            safefetch.request("data:text/html,<h1>x</h1>")

    def test_loopback_rejected(self):
        with self.assertRaises(safefetch.BlockedAddress):
            safefetch.request("http://127.0.0.1:8080/admin")

    def test_private_range_rejected(self):
        with self.assertRaises(safefetch.BlockedAddress):
            safefetch.request("http://192.168.1.1/")

    def test_metadata_address_rejected(self):
        with self.assertRaises(safefetch.BlockedAddress):
            safefetch.request("http://169.254.169.254/latest/meta-data/")

    def test_bad_method_rejected(self):
        with self.assertRaises(safefetch.FetchError):
            safefetch.request("https://example.com/", method="TRACE")


class SafeRequestHeaderTests(unittest.TestCase):
    def test_forbidden_headers_dropped(self):
        clean = safefetch._sanitize_headers(
            {
                "Host": "evil.example",
                "Content-Length": "999",
                "Transfer-Encoding": "chunked",
                "Accept-Encoding": "gzip",
                "X-Trace": "ok",
            }
        )
        self.assertNotIn("Host", clean)
        self.assertNotIn("Content-Length", clean)
        self.assertNotIn("Transfer-Encoding", clean)
        self.assertNotIn("Accept-Encoding", clean)
        self.assertEqual(clean.get("X-Trace"), "ok")

    def test_crlf_header_injection_dropped(self):
        clean = safefetch._sanitize_headers(
            {"X-Bad": "value\r\nX-Injected: 1", "X-Good": "value"}
        )
        self.assertNotIn("X-Bad", clean)
        self.assertEqual(clean.get("X-Good"), "value")

    def test_method_whitelist(self):
        self.assertTrue(safefetch._REQUEST_METHODS)
        self.assertNotIn("CONNECT", safefetch._REQUEST_METHODS)


# --------------------------------------------------------------------------- #
# GM 跨域请求：不得触碰本地文件 / 内网
# --------------------------------------------------------------------------- #
class GmRequestTests(unittest.TestCase):
    def test_file_url_is_refused(self):
        result = us._perform_request({"url": "file:///C:/Windows/win.ini", "method": "GET"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], 0)
        self.assertEqual(result["body"], "")

    def test_localhost_is_refused(self):
        result = us._perform_request({"url": "http://127.0.0.1:8500/", "method": "GET"})
        self.assertFalse(result["ok"])

    def test_private_ip_is_refused(self):
        result = us._perform_request({"url": "http://10.0.0.1/", "method": "GET"})
        self.assertFalse(result["ok"])

    def test_file_url_with_mixed_case_is_refused(self):
        result = us._perform_request({"url": "FILE:///C:/Windows/win.ini"})
        self.assertFalse(result["ok"])


# --------------------------------------------------------------------------- #
# handle_gm_message：分支级权限校验
# --------------------------------------------------------------------------- #
class GmMessagePermissionTests(unittest.TestCase):
    def _store(self):
        return _FakeStore(ids={"known-script"})

    def test_open_rejects_local_scheme(self):
        opened: list[str] = []
        ok = us.handle_gm_message(
            {"__lite_gm": "open", "url": "file:///C:/Windows/System32/calc.exe"},
            self._store(),
            post_to_page=lambda js: None,
            open_tab=opened.append,
        )
        self.assertTrue(ok)          # 已"处理"（丢弃）
        self.assertEqual(opened, [])  # 但绝不开标签

    def test_open_rejects_lite_scheme(self):
        opened: list[str] = []
        us.handle_gm_message(
            {"__lite_gm": "open", "url": "lite:allow?url=https%3A%2F%2Fevil.example%2F"},
            self._store(),
            post_to_page=lambda js: None,
            open_tab=opened.append,
        )
        self.assertEqual(opened, [])

    def test_open_accepts_https(self):
        opened: list[str] = []
        us.handle_gm_message(
            {"__lite_gm": "open", "url": "https://example.com/x"},
            self._store(),
            post_to_page=lambda js: None,
            open_tab=opened.append,
        )
        self.assertEqual(opened, ["https://example.com/x"])

    def test_value_requires_known_script(self):
        store = self._store()
        us.handle_gm_message(
            {"__lite_gm": "value", "id": "unknown-script", "key": "k", "value": "v"},
            store,
            post_to_page=lambda js: None,
        )
        self.assertEqual(store.values, {})

    def test_value_allows_known_script(self):
        store = self._store()
        us.handle_gm_message(
            {"__lite_gm": "value", "id": "known-script", "key": "k", "value": "v"},
            store,
            post_to_page=lambda js: None,
        )
        self.assertEqual(store.values[("known-script", "k")], "v")

    def test_menu_requires_known_script(self):
        store = self._store()
        us.handle_gm_message(
            {"__lite_gm": "menu", "id": "unknown-script", "name": "x", "commandId": "1"},
            store,
            post_to_page=lambda js: None,
        )
        self.assertEqual(store.menu_commands, {})


# --------------------------------------------------------------------------- #
# lite:allow 只放行当前被拦地址
# --------------------------------------------------------------------------- #
class LiteAllowTests(unittest.TestCase):
    def test_allow_other_url_is_ignored(self):
        from litebrowser.browser import MainWindow

        engine = _FakeEngine(blocked="https://evil.example/login")
        window = _FakeWindow()
        command = "lite:allow?url=" + quote("https://attacker.example/x", safe="")
        MainWindow._on_command(window, engine, command)
        self.assertEqual(engine._allow_once, set())
        self.assertEqual(engine.loaded, [])

    def test_allow_same_url_passes(self):
        from litebrowser.browser import MainWindow

        target = "https://suspicious.example/a?b=1"
        engine = _FakeEngine(blocked=target)
        window = _FakeWindow()
        MainWindow._on_command(window, engine, "lite:allow?url=" + quote(target, safe=""))
        self.assertIn(target, engine._allow_once)
        self.assertEqual(engine.loaded, [target])

    def test_allow_without_blocked_url_is_ignored(self):
        from litebrowser.browser import MainWindow

        engine = _FakeEngine(blocked="")
        window = _FakeWindow()
        MainWindow._on_command(
            window, engine, "lite:allow?url=" + quote("https://x.example/", safe="")
        )
        self.assertEqual(engine._allow_once, set())


# --------------------------------------------------------------------------- #
# 来源校验
# --------------------------------------------------------------------------- #
class MessageSourceTests(unittest.TestCase):
    def _ok(self, current, source):
        from litebrowser.wv2engine import WebView2Engine

        engine = _FakeEngine(url=current)
        return WebView2Engine._message_source_ok(engine, _Args(source))

    def test_same_host_allowed(self):
        self.assertTrue(self._ok("https://example.com/page", "https://example.com/page"))

    def test_cross_host_blocked(self):
        self.assertFalse(self._ok("https://example.com/page", "https://attacker.example/x"))

    def test_cross_scheme_blocked(self):
        self.assertFalse(self._ok("https://example.com/", "http://example.com/"))

    def test_empty_source_blocked(self):
        self.assertFalse(self._ok("https://example.com/", ""))

    def test_unknown_current_document_blocked(self):
        self.assertFalse(self._ok("", "https://example.com/"))

    def test_local_page_allowed(self):
        self.assertTrue(self._ok("file:///C:/tmp/page.html", "file:///C:/tmp/page.html"))


if __name__ == "__main__":
    unittest.main()
