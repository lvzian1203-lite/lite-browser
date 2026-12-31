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
class _FakeScript:
    """带 @grant 的最小脚本替身。"""

    def __init__(self, grants=(), connects=()):
        self.id = "known-script"
        self.grants = list(grants)
        self.connects = list(connects)

    @property
    def grants_effective(self):
        return us.normalize_grants(self.grants)

    def has_grant(self, *apis):
        granted = self.grants_effective
        return any(api in granted for api in apis)

    def has_capability(self, capability):
        return self.has_grant(*us._CAP_REQUIRES.get(capability, ()))


class _FakeStore:
    """只实现 handle_gm_message 用到的几个接口。"""

    def __init__(self, scripts=None, ids=()):
        self.scripts = dict(scripts or {})
        for sid in ids:
            self.scripts.setdefault(sid, _FakeScript(grants=("GM_setValue", "GM_openInTab",
                                                             "GM_registerMenuCommand",
                                                             "GM_xmlhttpRequest")))
        self.values: dict[tuple[str, str], object] = {}
        self.menu_commands: dict[str, list] = {}

    def at(self, script_id):
        return self.scripts.get(script_id)

    def set_value(self, script_id, key, value):
        self.values[(script_id, key)] = value

    def delete_value(self, script_id, key):
        self.values.pop((script_id, key), None)


_UNSET = object()


class _FakeEngine:
    def __init__(self, url="https://example.com/page", blocked="", document_origin=_UNSET):
        self._url = url
        self._blocked_url = blocked
        self._error_url = ""
        self._allow_once: set[str] = set()
        self.loaded: list[str] = []
        if document_origin is _UNSET:
            from litebrowser.origin import parse_origin

            document_origin = parse_origin(url)
        self._document_origin = document_origin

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
            {"__lite_gm": "open", "id": "known-script", "url": "file:///C:/Windows/System32/calc.exe"},
            self._store(),
            post_to_page=lambda js: None,
            open_tab=opened.append,
        )
        self.assertTrue(ok)          # 已"处理"（丢弃）
        self.assertEqual(opened, [])  # 但绝不开标签

    def test_open_rejects_lite_scheme(self):
        opened: list[str] = []
        us.handle_gm_message(
            {"__lite_gm": "open", "id": "known-script",
             "url": "lite:allow?url=https%3A%2F%2Fevil.example%2F"},
            self._store(),
            post_to_page=lambda js: None,
            open_tab=opened.append,
        )
        self.assertEqual(opened, [])

    def test_open_accepts_https(self):
        opened: list[str] = []
        us.handle_gm_message(
            {"__lite_gm": "open", "id": "known-script", "url": "https://example.com/x"},
            self._store(),
            post_to_page=lambda js: None,
            open_tab=opened.append,
        )
        self.assertEqual(opened, ["https://example.com/x"])

    def test_open_without_script_id_is_rejected(self):
        """v1.7.7：没有 id 就无法确定是哪个脚本，也就无法确认它有 GM_openInTab。"""
        opened: list[str] = []
        us.handle_gm_message(
            {"__lite_gm": "open", "url": "https://example.com/x"},
            self._store(),
            post_to_page=lambda js: None,
            open_tab=opened.append,
        )
        self.assertEqual(opened, [])

    def test_open_rejected_when_script_lacks_grant(self):
        opened: list[str] = []
        store = _FakeStore(scripts={"locked": _FakeScript(grants=("GM_setValue",))})
        us.handle_gm_message(
            {"__lite_gm": "open", "id": "locked", "url": "https://example.com/x"},
            store,
            post_to_page=lambda js: None,
            open_tab=opened.append,
        )
        self.assertEqual(opened, [])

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
    """v1.7.7：规范化 origin 比较（scheme + host + 生效端口）+ 导航竞态。"""

    def _ok(self, current, source, origin=_UNSET):
        from litebrowser.wv2engine import WebView2Engine

        engine = _FakeEngine(url=current, document_origin=origin)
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
        # 文档 origin 未知（导航中 / 未初始化）→ fail-closed
        self.assertFalse(self._ok("", "https://example.com/"))

    def test_local_page_blocked(self):
        # v1.7.9：file: 是 opaque origin，不再参与同源比较
        self.assertFalse(self._ok("file:///C:/tmp/page.html", "file:///C:/tmp/page.html"))

    # -- v1.7.7 新增：端口与协议维度 ------------------------------------- #
    def test_default_port_equivalents_allowed(self):
        self.assertTrue(self._ok("https://example.com/", "https://example.com:443/x"))
        self.assertTrue(self._ok("http://example.com/", "http://example.com:80/x"))

    def test_cross_port_blocked(self):
        self.assertFalse(self._ok("http://example.com/", "http://example.com:8080/x"))
        self.assertFalse(self._ok("http://example.com:8080/", "http://example.com:9090/x"))

    def test_same_port_number_different_scheme_blocked(self):
        self.assertFalse(self._ok("https://example.com/", "http://example.com:443/"))

    def test_ipv6_same_origin_allowed(self):
        self.assertTrue(self._ok("http://[::1]:8080/a", "http://[::1]:8080/b"))

    def test_ipv6_cross_port_blocked(self):
        self.assertFalse(self._ok("http://[::1]:8080/", "http://[::1]:9090/"))

    def test_opaque_source_blocked(self):
        for bad in ("about:blank", "data:text/html,x", "blob:https://example.com/1", "javascript:al()"):
            with self.subTest(source=bad):
                self.assertFalse(self._ok("https://example.com/", bad))

    def test_malformed_source_blocked(self):
        self.assertFalse(self._ok("https://example.com/", "http://a.com:notaport/"))

    def test_navigation_in_progress_blocks_everything(self):
        # 模拟 _on_nav_starting 把基准清空后，旧页面的残留消息不能通过
        from litebrowser.wv2engine import WebView2Engine

        engine = _FakeEngine(url="https://example.com/", document_origin=None)
        self.assertFalse(
            WebView2Engine._message_source_ok(engine, _Args("https://example.com/"))
        )

    def test_document_origin_used_not_live_url(self):
        """基准是锁定的文档 origin，而不是实时 current_url。"""
        from litebrowser.origin import parse_origin
        from litebrowser.wv2engine import WebView2Engine

        # current_url 已被新页面改写，但文档 origin 仍是旧页面：必须拒绝
        engine = _FakeEngine(url="https://new.example/", document_origin=parse_origin("https://old.example/"))
        self.assertFalse(
            WebView2Engine._message_source_ok(engine, _Args("https://new.example/"))
        )
        self.assertTrue(
            WebView2Engine._message_source_ok(engine, _Args("https://old.example/"))
        )


if __name__ == "__main__":
    unittest.main()
