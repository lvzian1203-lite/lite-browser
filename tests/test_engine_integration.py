"""双引擎集成测试（v1.7.7 / P1-8、P1-9）。

目标不是"启动一次窗口"，而是**在没有真实渲染进程的情况下**验证引擎事件序列与
安全边界。这里全部用事件回调 + 替身对象驱动，因此不依赖 WebView2 运行时是否
安装——安装与否只影响"真实渲染"本身，不影响这些断言。

覆盖：

* WebView2 的文档 origin 生命周期（导航开始清空 → ContentLoading 锁定）；
* ``_on_web_message`` 的完整链路（同源 GM 放行 / 跨源拒绝 / file: 拒绝 /
  hover 与 adpick 两条非特权通道）；
* QtWebEngine 的导航拦截语义，以及与 WebView2 的能力差异（GM 桥只在 WebView2）；
* 两个引擎对 ``lite:`` 内部命令的一致处理。

运行：
    python -m pytest tests/test_engine_integration.py -v
"""

from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from litebrowser.origin import parse_origin  # noqa: E402
from litebrowser.wv2engine import WebView2Engine  # noqa: E402

_app = QApplication.instance() or QApplication([])


# --------------------------------------------------------------------------- #
# 替身对象
# --------------------------------------------------------------------------- #
class _NavArgs:
    """模拟 CoreWebView2NavigationStartingEventArgs。"""

    def __init__(self, uri: str):
        self.Uri = uri
        self.Cancel = False


class _MsgArgs:
    """模拟 CoreWebView2WebMessageReceivedEventArgs。"""

    def __init__(self, source: str, payload: dict | str):
        self.Source = source
        self._raw = payload if isinstance(payload, str) else json.dumps(payload)

    def TryGetWebMessageAsString(self):
        return self._raw


def _make_engine(url: str = "https://a.example/page") -> WebView2Engine:
    engine = WebView2Engine()
    # 不启动真实的 WebView2：把会触达 _core 的副作用替换成空实现
    engine.rotate_ruffle_token = lambda: None  # type: ignore[method-assign]
    engine.security_manager = None
    engine._url = url
    return engine


# --------------------------------------------------------------------------- #
# WebView2：origin 生命周期
# --------------------------------------------------------------------------- #
class OriginLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.engine = _make_engine("https://a.example/page")

    def tearDown(self):
        self.engine.deleteLater()

    def test_initial_origin_is_none(self):
        self.assertIsNone(self.engine._document_origin)

    def test_content_loading_locks_origin(self):
        self.engine._on_content_loading(None, None)
        self.assertEqual(self.engine._document_origin, parse_origin("https://a.example/page"))

    def test_nav_starting_clears_origin(self):
        self.engine._on_content_loading(None, None)
        self.assertIsNotNone(self.engine._document_origin)
        args = _NavArgs("https://b.example/next")
        self.engine._on_nav_starting(None, args)
        self.assertIsNone(self.engine._document_origin, "导航开始的瞬间旧基准必须作废")

    def test_source_changed_updates_origin(self):
        self.engine._url = "https://c.example/after-redirect"
        self.engine._on_source_changed(None, None)
        self.assertEqual(self.engine._document_origin, parse_origin("https://c.example/after-redirect"))

    def test_full_navigation_sequence(self):
        """模拟真实顺序：nav_starting → source_changed → content_loading。"""
        seen = []
        self.engine._on_content_loading(None, None)
        seen.append(("start", self.engine._document_origin))
        self.engine._on_nav_starting(None, _NavArgs("https://b.example/"))
        seen.append(("navigating", self.engine._document_origin))
        self.engine._url = "https://b.example/"
        self.engine._on_source_changed(None, None)
        seen.append(("source", self.engine._document_origin))
        self.engine._on_content_loading(None, None)
        seen.append(("loaded", self.engine._document_origin))

        self.assertEqual(seen[0][1], parse_origin("https://a.example/page"))
        self.assertIsNone(seen[1][1])
        self.assertEqual(seen[2][1], parse_origin("https://b.example/"))
        self.assertEqual(seen[3][1], parse_origin("https://b.example/"))


# --------------------------------------------------------------------------- #
# WebView2：_on_web_message 完整链路
# --------------------------------------------------------------------------- #
class WebMessagePipelineTests(unittest.TestCase):
    def setUp(self):
        self.engine = _make_engine("https://a.example/page")
        self.engine.userscript_token = "test-token"
        self.calls: list[dict] = []
        self.engine.userscript_message_handler = lambda payload: self.calls.append(payload)
        self.status: list[str] = []
        self.commands: list[str] = []
        self.engine.status_message.connect(self.status.append)
        self.engine.command_requested.connect(self.commands.append)
        self.engine._on_content_loading(None, None)

    def tearDown(self):
        self.engine.deleteLater()

    def _send(self, source: str, payload) -> None:
        # 模拟合法引导脚本：GM 消息默认带上引擎令牌
        if isinstance(payload, dict) and "__lite_gm" in payload and "__lb_token" not in payload:
            payload = dict(payload, __lb_token="test-token")
        self.engine._on_web_message(None, _MsgArgs(source, payload))

    def _send_raw(self, source: str, payload) -> None:
        self.engine._on_web_message(None, _MsgArgs(source, payload))

    def test_same_origin_gm_reaches_handler(self):
        self._send("https://a.example/page", {"__lite_gm": "xhr", "id": "s1", "details": {}})
        self.assertEqual(len(self.calls), 1)

    def test_cross_origin_gm_blocked(self):
        self._send("https://evil.example/x", {"__lite_gm": "xhr", "id": "s1", "details": {}})
        self.assertEqual(self.calls, [])

    def test_cross_port_gm_blocked(self):
        self._send("https://a.example:8443/page", {"__lite_gm": "xhr", "id": "s1", "details": {}})
        self.assertEqual(self.calls, [])

    def test_default_port_gm_allowed(self):
        self._send("https://a.example:443/page", {"__lite_gm": "xhr", "id": "s1", "details": {}})
        self.assertEqual(len(self.calls), 1)

    def test_file_page_cannot_call_gm(self):
        file_engine = _make_engine("file:///C:/tmp/page.html")
        try:
            calls: list[dict] = []
            file_engine.userscript_message_handler = lambda payload: calls.append(payload)
            file_engine._on_content_loading(None, None)
            file_engine._on_web_message(
                None, _MsgArgs("file:///C:/tmp/page.html", {"__lite_gm": "xhr", "id": "s1"})
            )
            self.assertEqual(calls, [], "本地页面不应能调用特权 GM API")
        finally:
            file_engine.deleteLater()

    def test_file_page_messages_blocked(self):
        # v1.7.9：file: 变成 opaque origin，本地页面发来的消息一律拒绝
        file_engine = _make_engine("file:///C:/tmp/page.html")
        try:
            status: list[str] = []
            file_engine.status_message.connect(status.append)
            file_engine._on_content_loading(None, None)
            file_engine._on_web_message(
                None, _MsgArgs("file:///C:/tmp/page.html", {"__lite": "hover", "url": "https://x/"})
            )
            self.assertEqual(status, [])
        finally:
            file_engine.deleteLater()

    def test_gm_without_token_blocked(self):
        self._send_raw("https://a.example/page",
                       {"__lite_gm": "xhr", "id": "s1", "details": {}})
        self.assertEqual(self.calls, [])

    def test_gm_with_wrong_token_blocked(self):
        self._send_raw("https://a.example/page",
                       {"__lite_gm": "xhr", "id": "s1", "__lb_token": "wrong", "details": {}})
        self.assertEqual(self.calls, [])

    def test_gm_with_correct_token_allowed(self):
        self._send_raw("https://a.example/page",
                       {"__lite_gm": "xhr", "id": "s1", "__lb_token": "test-token", "details": {}})
        self.assertEqual(len(self.calls), 1)

    def test_hover_updates_status(self):
        self._send("https://a.example/page", {"__lite": "hover", "url": "https://target/"})
        self.assertEqual(self.status, ["https://target/"])

    def test_adpick_emits_command(self):
        self._send(
            "https://a.example/page",
            {"__lite": "adpick", "selector": "#ad-banner", "host": "a.example"},
        )
        self.assertEqual(len(self.commands), 1)
        self.assertTrue(self.commands[0].startswith("lite:adpick?selector="))
        self.assertIn("host=a.example", self.commands[0])

    def test_invalid_json_ignored(self):
        self.engine._on_web_message(None, _MsgArgs("https://a.example/page", "not json"))
        self.assertEqual(self.calls, [])

    def test_non_dict_payload_ignored(self):
        self._send("https://a.example/page", [1, 2, 3])
        self.assertEqual(self.calls, [])

    def test_navigation_in_progress_blocks_all(self):
        self.engine._on_nav_starting(None, _NavArgs("https://b.example/"))
        # 导航开始本身会发一条"正在打开网页…"的状态提示，清掉它再观察
        self.status.clear()
        self._send("https://a.example/page", {"__lite_gm": "xhr", "id": "s1"})
        self._send("https://a.example/page", {"__lite": "hover", "url": "https://x/"})
        self.assertEqual(self.calls, [])
        self.assertEqual(self.status, [], "导航期间连 hover 也不应被处理")


# --------------------------------------------------------------------------- #
# QtWebEngine：导航拦截语义（不构造真实 QWebEngineView）
# --------------------------------------------------------------------------- #
class _FakeQtEngine:
    """只提供 intercept_navigation 用到的属性。"""

    def __init__(self):
        self._internal_page = False
        self._allow_once: set[str] = set()
        self._blocked_url = ""
        self.security_manager = None
        self.emitted: list[str] = []
        self.warnings: list[str] = []

    def handle_internal_url(self, url: str) -> bool:
        if url.lower().startswith("lite:"):
            self.emitted.append(url)
            return True
        return False

    # 供基类方法回调
    def set_warning_page(self, url, verdict):  # pragma: no cover - 本组测试不触发
        self._blocked_url = url

    def status_message_emit(self, text):  # pragma: no cover
        self.warnings.append(text)


def _qt_intercept(fake, url, main_frame=True):
    from litebrowser.qtengine import QtWebEngine

    return QtWebEngine.intercept_navigation(fake, url, main_frame)


class QtEngineNavigationTests(unittest.TestCase):
    def setUp(self):
        self.fake = _FakeQtEngine()

    def test_internal_command_intercepted(self):
        self.assertTrue(_qt_intercept(self.fake, "lite:home"))
        self.assertEqual(self.fake.emitted, ["lite:home"])

    def test_about_blank_not_intercepted(self):
        self.assertFalse(_qt_intercept(self.fake, "about:blank"))

    def test_data_url_not_intercepted(self):
        self.assertFalse(_qt_intercept(self.fake, "data:text/html,x"))

    def test_window_open_commands_ignored(self):
        self.assertFalse(_qt_intercept(self.fake, "window.open('x')", main_frame=False))

    def test_https_without_security_manager_allowed(self):
        self.assertFalse(_qt_intercept(self.fake, "https://example.com/"))

    def test_empty_url_allowed(self):
        self.assertFalse(_qt_intercept(self.fake, ""))

    def test_internal_page_flag_reset(self):
        self.fake._internal_page = True
        self.assertFalse(_qt_intercept(self.fake, "file:///C:/tmp/err.html"))
        self.assertFalse(self.fake._internal_page, "加载过内部页后标志必须复位")


# --------------------------------------------------------------------------- #
# 双引擎能力差异（显式记录，避免"以为两个引擎都有 GM"）
# --------------------------------------------------------------------------- #
class EngineCapabilityTests(unittest.TestCase):
    def test_webview2_has_message_bridge(self):
        self.assertTrue(hasattr(WebView2Engine, "_on_web_message"))
        self.assertTrue(hasattr(WebView2Engine, "_message_source_ok"))

    def test_qt_engine_has_no_gm_bridge(self):
        from litebrowser.qtengine import QtWebEngine

        # 已知差异：Qt 引擎不实现 GM 消息桥，因此 GM API 只在 WebView2 下可用。
        # 这条断言的作用是：如果将来补上实现，这里会失败并提醒同步更新文档。
        self.assertFalse(hasattr(QtWebEngine, "_on_web_message"))
        self.assertFalse(hasattr(QtWebEngine, "_message_source_ok"))

    def test_both_engines_share_internal_command(self):
        from litebrowser.engine import BrowserEngine
        from litebrowser.qtengine import QtWebEngine

        self.assertTrue(hasattr(BrowserEngine, "handle_internal_url"))
        self.assertTrue(hasattr(QtWebEngine, "intercept_navigation"))
        self.assertTrue(hasattr(WebView2Engine, "_on_nav_starting"))


if __name__ == "__main__":
    unittest.main()
