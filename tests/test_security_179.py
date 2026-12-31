"""v1.7.9 安全加固测试。

覆盖本轮修复的每一项：

* 更新清单 Ed25519 签名（下载前校验，未签名/被篡改一律拒绝）；
* 油猴 GM 消息令牌（引导脚本携带、宿主校验、postMessage 早绑定、随机请求号）；
* ``@require`` 仅 HTTPS + 可选 sha256 校验；
* WebView2 引导安装器：私有临时目录、safefetch、执行前 Authenticode 签名校验；
* 证书错误一次性放行（``Allow`` 而不是 ``AlwaysAllow``）；
* ``_allow_once`` 命中即消费（WebView2 与 QtWebEngine 两个引擎）；
* shelllink 的 PowerShell 单引号转义；
* ``safefetch``：拒绝带 userinfo 的 URL、Host 头不再取 netloc；
* 内置页面把 URL 嵌进 ``<script>`` 时转义 ``</``；
* ``origin.parse_origin`` 把 ``file:`` 当作 opaque；
* 网页权限请求默认拒绝（WebView2 的 ``PermissionRequested`` / Qt 的
  ``featurePermissionRequested``）；
* 更新对话框只打开本仓库的 https 页面；
* 依赖版本与 CI 审计配置。

运行：
    python -m pytest tests/test_security_179.py -v
"""

from __future__ import annotations

import base64
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from litebrowser import errors, safefetch, shelllink, updater, userscripts as us  # noqa: E402

SCRIPT_WITH_GRANT = """// ==UserScript==
// @name         v179 演示
// @namespace    https://litebrowser.local/tests
// @version      1.0.0
// @match        https://example.com/*
// @grant        GM_xmlhttpRequest
// @grant        GM_setValue
// @require      %s
// ==/UserScript==
document.title = 'v179';
"""


class _Config:
    """最小配置替身：只实现 get / update。"""

    def __init__(self) -> None:
        self._data: dict[str, object] = {}

    def get(self, key: str, default=None):
        return self._data.get(key, default)

    def update(self, values: dict, *, save: bool = True) -> None:
        self._data.update(values)

    def set(self, key, value, save=True):  # noqa: A003
        self._data[key] = value


# --------------------------------------------------------------------------- #
# 油猴：GM 消息令牌
# --------------------------------------------------------------------------- #
class UserscriptTokenTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        from litebrowser.crypto import DataVault

        vault = DataVault(self.root)
        vault.initialize()
        self.store = us.UserScriptStore(vault, _Config(), self.root)
        patcher = mock.patch.object(us.safefetch, "request",
                                    return_value=SimpleNamespace(body=b""))
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_bootstrap_contains_token_and_early_bind(self) -> None:
        self.store.commit(self.store.parse_text(SCRIPT_WITH_GRANT % "https://example.com/lib.js",
                                                 "demo.user.js"))
        js = self.store.build_bootstrap(token="tok-abc-123")
        self.assertIn("var TOKEN = \"tok-abc-123\";", js)
        self.assertIn("message.__lb_token = TOKEN", js)
        self.assertIn("HOST_POST = window.chrome.webview.postMessage.bind", js)
        self.assertIn("window.crypto.getRandomValues", js)
        self.assertIn("randomId()", js)
        # 占位符必须已被替换
        self.assertNotIn("__LB_TOKEN__", js)
        self.assertNotIn("__LB_SCRIPTS__", js)

    def test_token_is_closed_over_not_global(self) -> None:
        self.store.commit(self.store.parse_text(SCRIPT_WITH_GRANT % "https://example.com/lib.js",
                                                 "demo.user.js"))
        js = self.store.build_bootstrap(token="tok-abc-123")
        # 令牌只出现在 IIFE 内的 var TOKEN 声明里（不是 window.TOKEN）
        self.assertNotIn("window.TOKEN", js)
        self.assertNotIn("window.__lb_token", js)

    def test_empty_token_still_placeholders_replaced(self) -> None:
        js = self.store.build_bootstrap()
        self.assertIn('var TOKEN = "";', js)
        self.assertNotIn("__LB_TOKEN__", js)


class RequireHardeningTests(unittest.TestCase):
    def test_split_require(self) -> None:
        digest = "a" * 64
        self.assertEqual(
            us.split_require(f"https://example.com/lib.js#sha256={digest}"),
            ("https://example.com/lib.js", digest),
        )
        self.assertEqual(
            us.split_require("https://example.com/lib.js"),
            ("https://example.com/lib.js", ""),
        )
        self.assertEqual(us.split_require(""), ("", ""))

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        from litebrowser.crypto import DataVault

        vault = DataVault(self.root)
        vault.initialize()
        self.store = us.UserScriptStore(vault, _Config(), self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_http_require_is_not_fetched(self) -> None:
        script = self.store.parse_text(SCRIPT_WITH_GRANT % "http://example.com/lib.js", "x.user.js")
        with mock.patch.object(us.safefetch, "request") as fake:
            count = self.store.cache_requires(script)
        self.assertEqual(count, 0)
        fake.assert_not_called()

    def test_https_require_cached_with_matching_hash(self) -> None:
        import hashlib

        body = b"var lib = 1;"
        digest = hashlib.sha256(body).hexdigest()
        script = self.store.parse_text(
            SCRIPT_WITH_GRANT % f"https://example.com/lib.js#sha256={digest}", "x.user.js"
        )
        fake_result = SimpleNamespace(body=body)
        with mock.patch.object(us.safefetch, "request", return_value=fake_result):
            self.store.commit(script)
        self.assertEqual(self.store.count(), 1)
        js = self.store.build_bootstrap(token="t")
        self.assertIn("var lib = 1;", js)

    def test_https_require_rejected_when_hash_mismatch(self) -> None:
        wrong = "0" * 64
        script = self.store.parse_text(
            SCRIPT_WITH_GRANT % f"https://example.com/lib.js#sha256={wrong}", "x.user.js"
        )
        fake_result = SimpleNamespace(body=b"evil code")
        with mock.patch.object(us.safefetch, "request", return_value=fake_result):
            self.store.commit(script)
        js = self.store.build_bootstrap(token="t")
        self.assertNotIn("evil code", js)

    def test_bootstrap_skips_http_require_even_if_cached(self) -> None:
        import hashlib

        script = self.store.parse_text(SCRIPT_WITH_GRANT % "http://example.com/lib.js", "x.user.js")
        cache = self.store.require_dir() / (
            hashlib.sha1(b"http://example.com/lib.js").hexdigest()[:16] + ".js"
        )
        cache.write_text("http_even_if_cached", encoding="utf-8")
        with mock.patch.object(us.safefetch, "request"):
            self.store.commit(script)
        js = self.store.build_bootstrap(token="t")
        self.assertNotIn("http_even_if_cached", js)


# --------------------------------------------------------------------------- #
# WebView2 引导安装器
# --------------------------------------------------------------------------- #
class WebView2DoctorHardeningTests(unittest.TestCase):
    def test_run_installer_refuses_unsigned_file(self) -> None:
        from litebrowser import webview2doctor

        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "fake-setup.exe"
            fake.write_bytes(b"MZ" + b"\0" * 2048)
            with mock.patch.object(webview2doctor, "verify_authenticode",
                                   return_value=(False, "签名无效（NotSigned）")) as check, \
                    mock.patch.object(webview2doctor.subprocess, "Popen") as popen:
                ok, detail = webview2doctor.run_installer(str(fake))
        self.assertFalse(ok)
        self.assertIn("拒绝运行", detail)
        check.assert_called_once()
        popen.assert_not_called()

    def test_source_uses_private_temp_dir_and_safefetch(self) -> None:
        source = (ROOT / "litebrowser" / "webview2doctor.py").read_text(encoding="utf-8")
        self.assertIn("tempfile.mkdtemp(", source)
        self.assertNotIn("urlopen(", source, "不应再用裸 urlopen 下载安装器")
        self.assertIn("safefetch.request(", source)
        self.assertIn("verify_authenticode", source)
        self.assertIn("DOWNLOAD_URL = \"https://", source)


# --------------------------------------------------------------------------- #
# shelllink / safefetch / errors
# --------------------------------------------------------------------------- #
class ShellLinkQuoteTests(unittest.TestCase):
    def test_apostrophe_doubled(self) -> None:
        self.assertEqual(shelllink._ps_quote("C:\\Users\\O'Brien\\x.exe"),
                         "'C:\\Users\\O''Brien\\x.exe'")

    def test_injection_attempt_neutralised(self) -> None:
        quoted = shelllink._ps_quote("x'; Start-Process calc; '")
        self.assertEqual(quoted, "'x''; Start-Process calc; '''")
        # 只剩被包裹的字面量：开头的 ' 闭合不了
        self.assertTrue(quoted.startswith("'") and quoted.endswith("'"))
        inner = quoted[1:-1]
        # 内部奇数个单引号不存在（成对出现）
        index = 0
        while index < len(inner):
            if inner[index] == "'":
                self.assertEqual(inner[index + 1:index + 2], "'", "单引号必须成对")
                index += 2
            else:
                index += 1


class SafeFetchHardeningTests(unittest.TestCase):
    def test_userinfo_rejected(self) -> None:
        with self.assertRaises(safefetch.FetchError):
            safefetch.validate_url("https://user:pass@example.com/x")

    def test_host_header_value_has_no_userinfo(self) -> None:
        self.assertEqual(safefetch.host_header_value("https", "example.com", 443), "example.com")
        self.assertEqual(safefetch.host_header_value("https", "example.com", 8443),
                         "example.com:8443")
        self.assertEqual(safefetch.host_header_value("http", "example.com", 80), "example.com")
        self.assertEqual(safefetch.host_header_value("https", "::1", 443), "[::1]")


class ErrorsEscapingTests(unittest.TestCase):
    def test_script_close_tag_escaped(self) -> None:
        payload = "https://x/</script><script>alert(1)</script>"
        out = errors._js_json(payload)
        self.assertNotIn("</", out)
        self.assertIn("<\\/script>", out)
        # 转义后仍能还原成原字符串
        self.assertEqual(json.loads(out.replace("<\\/", "</")), payload)


# --------------------------------------------------------------------------- #
# 证书例外与"本次放行"
# --------------------------------------------------------------------------- #
class CertificateAndAllowOnceTests(unittest.TestCase):
    def test_certificate_action_is_one_time(self) -> None:
        import re

        source = (ROOT / "litebrowser" / "wv2engine.py").read_text(encoding="utf-8")
        match = re.search(r"    def _set_certificate_action.*?(?=\n    def )", source, re.S)
        self.assertIsNotNone(match)
        body = match.group(0)
        self.assertIn('"Allow"', body)
        self.assertNotIn('"AlwaysAllow"', body,
                         "一次性放行不应传入 AlwaysAllow（会记住例外）")
        self.assertNotIn(".AlwaysAllow", body)

    def test_webview2_allow_once_is_consumed(self) -> None:
        from PySide6.QtWidgets import QApplication

        from litebrowser.wv2engine import WebView2Engine

        QApplication.instance() or QApplication([])
        engine = WebView2Engine()
        try:
            engine.rotate_ruffle_token = lambda: None  # type: ignore[method-assign]
            engine.security_manager = None
            engine._url = ""
            url = "https://suspicious.example/x"
            engine._allow_once.add(url)
            args = SimpleNamespace(Uri=url, Cancel=False)
            engine._on_nav_starting(None, args)
            self.assertNotIn(url, engine._allow_once, "命中一次后必须消费掉")
        finally:
            engine.deleteLater()

    def test_qt_allow_once_is_consumed(self) -> None:
        from litebrowser.qtengine import QtWebEngine

        class Fake:
            _internal_page = False
            security_manager = None
            _blocked_url = ""

            def __init__(self):
                self._allow_once = {"https://suspicious.example/x"}

            def handle_internal_url(self, url):
                return False

        fake = Fake()
        allowed = QtWebEngine.intercept_navigation(fake, "https://suspicious.example/x", True)
        self.assertFalse(allowed)
        self.assertNotIn("https://suspicious.example/x", fake._allow_once)


# --------------------------------------------------------------------------- #
# 权限请求默认拒绝
# --------------------------------------------------------------------------- #
class PermissionDenyTests(unittest.TestCase):
    def test_webview2_permission_handler_denies_and_reports(self) -> None:
        from PySide6.QtWidgets import QApplication

        from litebrowser.wv2engine import WebView2Engine

        QApplication.instance() or QApplication([])
        engine = WebView2Engine()
        try:
            status: list[str] = []
            engine.status_message.connect(status.append)
            args = SimpleNamespace(PermissionKind="Camera", Uri="https://a.example/x")
            WebView2Engine._on_permission_requested(engine, None, args)
            self.assertTrue(any("已拒绝网页权限请求" in item for item in status))
        finally:
            engine.deleteLater()

    def test_qt_has_permission_handler(self) -> None:
        source = (ROOT / "litebrowser" / "qtengine.py").read_text(encoding="utf-8")
        self.assertIn("featurePermissionRequested", source)
        self.assertIn("PermissionDeniedByUser", source)


# --------------------------------------------------------------------------- #
# 更新对话框只打开本仓库 https 页面
# --------------------------------------------------------------------------- #
class UpdateDialogUrlTests(unittest.TestCase):
    def test_unsafe_scheme_falls_back(self) -> None:
        from litebrowser import updatedialog

        dialog = updatedialog.UpdateDialog.__new__(updatedialog.UpdateDialog)
        opened: list[str] = []
        with mock.patch.object(updatedialog, "QDesktopServices") as desktop:
            desktop.openUrl.side_effect = lambda url: opened.append(url.toString())
            for bad in ("javascript:alert(1)", "file:///C:/x.html",
                        "https://evil.example/release"):
                dialog.result = SimpleNamespace(latest=SimpleNamespace(html_url=bad))
                updatedialog.UpdateDialog.open_release_page(dialog)
            good = "https://github.com/lvzian1203-lite/lite-browser/releases/tag/v1.7.9"
            dialog.result = SimpleNamespace(latest=SimpleNamespace(html_url=good))
            updatedialog.UpdateDialog.open_release_page(dialog)
        self.assertEqual(opened.count(
            "https://github.com/lvzian1203-lite/lite-browser/releases"), 3)
        self.assertEqual(opened[-1], good)


# --------------------------------------------------------------------------- #
# 依赖与 CI
# --------------------------------------------------------------------------- #
class DependencyPolicyTests(unittest.TestCase):
    def test_requirements_pin_new_pyside6(self) -> None:
        text = (ROOT / "requirements.txt").read_text(encoding="utf-8")
        # 要求 PySide6 ≥ 6.12（QtWebEngine Chromium 140），同时允许 Dependabot 做小版本升级
        self.assertRegex(text, r"(?m)^PySide6==6\.(?:1[2-9]|[2-9]\d)\.\d+")
        self.assertNotIn("PySide6==6.8.3", text)
        self.assertRegex(text, r"(?m)^cryptography>=\d[\d.]*,<52\s*$")
        self.assertRegex(text, r"(?m)^pythonnet>=\d[\d.]*,<4\b")

    def test_ci_has_pip_audit_and_dependabot(self) -> None:
        security = ROOT / ".github" / "workflows" / "security.yml"
        self.assertTrue(security.exists())
        text = security.read_text(encoding="utf-8")
        self.assertIn("pip-audit", text)
        self.assertIn("schedule", text)
        dependabot = ROOT / ".github" / "dependabot.yml"
        self.assertTrue(dependabot.exists())
        self.assertIn("pip", dependabot.read_text(encoding="utf-8"))

    def test_decrypt_tool_defaults_to_getpass(self) -> None:
        source = (ROOT / "tools" / "decrypt_data.py").read_text(encoding="utf-8")
        self.assertIn("getpass.getpass", source)


# --------------------------------------------------------------------------- #
# 更新清单签名（与 updater 测试互补，这里验证 check() 的接线）
# --------------------------------------------------------------------------- #
class UpdateSignatureWiringTests(unittest.TestCase):
    def test_check_propagates_signature_validity(self) -> None:
        body = "SHA256(lite-browser-1.7.9-setup.exe) = " + "c" * 64
        payload = {
            "tag_name": "v1.7.9",
            "name": "v1.7.9",
            "published_at": "2026-12-31T00:00:00Z",
            "body": body,
            "html_url": "https://github.com/x/y/releases/tag/v1.7.9",
            "prerelease": False,
            "assets": [{
                "name": "lite-browser-1.7.9-setup.exe",
                "size": 100,
                "browser_download_url": "https://github.com/x/y/releases/download/v1.7.9/s.exe",
            }],
        }
        with mock.patch.object(updater, "_fetch_json", return_value=payload):
            unsigned = updater.check(current="1.7.8")
        self.assertFalse(unsigned.signature_valid)
        self.assertFalse(unsigned.verified_manifest)

        with mock.patch.object(updater, "_fetch_json", return_value=payload), \
                mock.patch.object(updater, "verify_checksums_signature", return_value=True):
            signed = updater.check(current="1.7.8")
        self.assertTrue(signed.signature_valid)
        self.assertTrue(signed.verified_manifest)



# --------------------------------------------------------------------------- #
# Authenticode 验证（Windows）
# --------------------------------------------------------------------------- #
@unittest.skipUnless(sys.platform == "win32", "仅 Windows")
class WinVerifyTests(unittest.TestCase):
    """v1.7.9：改用 WinVerifyTrust + CryptQueryObject（纯 ctypes，无 PowerShell）。

    用系统自带的 explorer.exe 作为"有嵌入签名且签发者含 Microsoft"的样本；
    它不存在时退回当前 Python 解释器（python.org 的签名同样有效）。
    """

    @classmethod
    def setUpClass(cls) -> None:
        from litebrowser import winverify

        cls.mod = winverify
        win = Path(os.environ.get("SystemRoot", r"C:\Windows"))
        cls.sample = win / "explorer.exe"
        if not cls.sample.is_file():
            cls.sample = Path(sys.executable)
        cls.publisher = "Microsoft" if cls.sample.name.lower() == "explorer.exe" else "Python"
        cls.sample_ok, cls.sample_detail = cls.mod.verify_authenticode(cls.sample)

    def test_signed_binary_is_valid(self) -> None:
        self.assertTrue(self.sample_ok, self.sample_detail)
        self.assertTrue(self.sample_detail, "应能读出发行者名称")

    def test_matching_publisher_is_accepted(self) -> None:
        ok, detail = self.mod.verify_authenticode(self.sample, publisher_contains=self.publisher)
        self.assertTrue(ok, detail)

    def test_wrong_publisher_is_rejected(self) -> None:
        ok, _detail = self.mod.verify_authenticode(self.sample, publisher_contains="TotallyWrong")
        self.assertFalse(ok)

    def test_unsigned_file_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "fake.exe"
            fake.write_bytes(b"MZ" + b"\0" * 1024)
            ok, detail = self.mod.verify_authenticode(fake)
        self.assertFalse(ok)
        self.assertTrue(detail)

    def test_missing_file_is_rejected(self) -> None:
        ok, _detail = self.mod.verify_authenticode(Path(tempfile.gettempdir()) / "no-such-179.exe")
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main(verbosity=2)
