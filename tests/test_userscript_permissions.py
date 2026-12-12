"""用户脚本权限模型测试（v1.7.7 / P0-B）。

覆盖三件事：

1. ``@grant`` 的归一与 API 暴露集合（``normalize_grants`` / ``api_names``）；
2. ``@connect`` 白名单判定，以及它与 safefetch 的**并联**关系；
3. 宿主侧的二次鉴权（``handle_gm_message``）与**重定向后重新检查**。

运行：
    python -m pytest tests/test_userscript_permissions.py -v
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))

from litebrowser import safefetch  # noqa: E402
from litebrowser import userscripts as us  # noqa: E402

#: 给 mock 用的空成功响应（线程里会被 json.dumps，必须是真 dict）
_EMPTY_RESULT = {
    "ok": True,
    "status": 200,
    "statusText": "",
    "body": "",
    "url": "https://example.com/api",
}


class _Config:
    def __init__(self) -> None:
        self._data: dict = {}

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value, save=True):  # noqa: A003
        self._data[key] = value


SAMPLE = """// ==UserScript==
// @name         perm demo
// @namespace    https://example.com/perm
// @version      1.0
// @description  demo
// @match        https://example.com/*
__GRANTS____CONNECTS__// ==/UserScript==
console.log('hi');
"""


def _split(values: str) -> list[str]:
    return [item.strip() for item in re.split(r"[,\n]", values or "") if item.strip()]


def make_script(grants="none", connects=""):
    """快速构造一个 UserScript（不落盘）。

    ``grants`` / ``connects`` 用逗号或换行分隔多个值。
    """
    grant_lines = "".join("// @grant        %s\n" % item for item in _split(grants))
    connect_lines = "".join("// @connect      %s\n" % item for item in _split(connects))
    text = SAMPLE.replace("__GRANTS__", grant_lines).replace("__CONNECTS__", connect_lines)
    return us.parse_userscript(text, "perm.user.js")


# --------------------------------------------------------------------------- #
# @grant 归一
# --------------------------------------------------------------------------- #
class GrantNormalizationTests(unittest.TestCase):
    def test_empty_means_no_privilege(self):
        self.assertEqual(us.normalize_grants([]), set())
        self.assertEqual(us.normalize_grants(None), set())
        self.assertEqual(us.normalize_grants(""), set())

    def test_none_keyword(self):
        self.assertEqual(us.normalize_grants(["none"]), set())
        self.assertEqual(us.normalize_grants(["NONE"]), set())

    def test_none_wins_over_others(self):
        self.assertEqual(us.normalize_grants(["GM_xmlhttpRequest", "none"]), set())

    def test_known_grants_case_insensitive(self):
        self.assertEqual(us.normalize_grants(["gm_setvalue"]), {"GM_setValue"})
        self.assertEqual(
            us.normalize_grants(["GM_XMLHTTPREQUEST"]), {"GM_xmlhttpRequest"}
        )

    def test_unknown_grants_ignored_not_wildcarded(self):
        resolved = us.normalize_grants(["GM_fancyNewApi", "GM_setValue"])
        self.assertEqual(resolved, {"GM_setValue"})

    def test_whitespace_tolerated(self):
        self.assertEqual(us.normalize_grants(["  GM_setValue  "]), {"GM_setValue"})

    def test_unsafe_window_is_a_grant(self):
        self.assertEqual(us.normalize_grants(["unsafeWindow"]), {"unsafeWindow"})


# --------------------------------------------------------------------------- #
# API 暴露集合
# --------------------------------------------------------------------------- #
class ApiExposureTests(unittest.TestCase):
    def test_grant_none_exposes_only_gm_info(self):
        script = make_script("none")
        self.assertEqual(script.api_names, ["GM_info"])

    def test_no_grant_line_exposes_only_gm_info(self):
        text = SAMPLE.replace("// @grant        __GRANTS__\n", "").replace(
            "__GRANTS__", ""
        ).replace("__CONNECTS__", "")
        script = us.parse_userscript(text, "x.user.js")
        self.assertEqual(script.grants, [])
        self.assertEqual(script.api_names, ["GM_info"])

    def test_specific_grant_exposes_only_that(self):
        script = make_script("GM_xmlhttpRequest")
        self.assertEqual(script.api_names, ["GM_info", "GM_xmlhttpRequest"])

    def test_multiple_grants_keep_canonical_order(self):
        script = make_script("GM_xmlhttpRequest, GM_setValue, unsafeWindow")
        self.assertEqual(
            script.api_names,
            ["GM_info", "unsafeWindow", "GM_setValue", "GM_xmlhttpRequest"],
        )

    def test_has_grant_and_capability(self):
        script = make_script("GM_xmlhttpRequest")
        self.assertTrue(script.has_grant("GM_xmlhttpRequest"))
        self.assertFalse(script.has_grant("GM_setValue"))
        self.assertTrue(script.has_capability(us.CAP_XHR))
        self.assertFalse(script.has_capability(us.CAP_STORAGE))

    def test_storage_capability_accepts_any_of_four(self):
        for api in ("GM_getValue", "GM_setValue", "GM_deleteValue", "GM_listValues"):
            with self.subTest(api=api):
                self.assertTrue(make_script(api).has_capability(us.CAP_STORAGE))

    def test_every_grantable_api_is_reachable(self):
        """所有 GRANTABLE_APIS 都能被单独授权到（防止表里漏项）。"""
        for api in us.GRANTABLE_APIS:
            with self.subTest(api=api):
                script = make_script(api)
                self.assertIn(api, script.grants_effective)
                self.assertIn(api, script.api_names)


# --------------------------------------------------------------------------- #
# @connect 白名单
# --------------------------------------------------------------------------- #
class ConnectWhitelistTests(unittest.TestCase):
    PAGE = "https://example.com/page"

    def _ok(self, connects, url, page=None):
        return us.connect_allowed(make_script("GM_xmlhttpRequest", connects), url, page or self.PAGE)

    def test_no_connect_allows_only_self_host(self):
        self.assertTrue(self._ok("", "https://example.com/api"))
        self.assertFalse(self._ok("", "https://other.example/api"))
        self.assertFalse(self._ok("", "https://sub.example.com/api"))

    def test_wildcard_allows_anything(self):
        self.assertTrue(self._ok("*", "https://any.example/api"))

    def test_self_keyword(self):
        self.assertTrue(self._ok("self", "https://example.com/api"))
        self.assertFalse(self._ok("self", "https://other.example/api"))

    def test_exact_host(self):
        self.assertTrue(self._ok("api.github.com", "https://api.github.com/x"))
        self.assertFalse(self._ok("api.github.com", "https://github.com/x"))

    def test_subdomain_wildcard(self):
        self.assertTrue(self._ok("*.example.com", "https://a.example.com/x"))
        self.assertTrue(self._ok("*.example.com", "https://example.com/x"))
        self.assertFalse(self._ok("*.example.com", "https://evilexample.com/x"))
        self.assertFalse(self._ok("*.example.com", "https://example.com.evil.net/x"))

    def test_host_with_port_or_path_in_rule(self):
        self.assertTrue(self._ok("example.com:8080", "https://example.com/x"))
        self.assertTrue(self._ok("example.com/api", "https://example.com/x"))

    def test_multiple_rules_any_match(self):
        self.assertTrue(self._ok("a.example.com\nexample.com", "https://example.com/x"))

    def test_invalid_url_rejected(self):
        self.assertFalse(self._ok("*", ""))
        self.assertFalse(self._ok("*", "http:///nohost"))
        self.assertFalse(self._ok("*", "file:///C:/x"))

    def test_parse_connect_metadata(self):
        script = make_script("GM_xmlhttpRequest", "*.example.com, example.org")
        self.assertEqual(script.connects, ["*.example.com", "example.org"])

    def test_connect_is_case_insensitive(self):
        self.assertTrue(self._ok("API.GITHUB.COM", "https://api.github.com/x"))


# --------------------------------------------------------------------------- #
# bootstrap 是否把 grant 下发到页面
# --------------------------------------------------------------------------- #
class BootstrapGrantsTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        from litebrowser.crypto import DataVault

        self.vault = DataVault(self.root)
        self.vault.initialize()
        self.store = us.UserScriptStore(self.vault, _Config(), self.root)

    def tearDown(self):
        self._tmp.cleanup()

    def _blocks(self, js: str):
        match = re.search(r"var SCRIPTS = (\[.*?\]);\n", js, re.S)
        self.assertIsNotNone(match, "bootstrap 里找不到 SCRIPTS 数组")
        return json.loads(match.group(1))

    def test_grants_passed_to_page(self):
        script = self.store.commit(make_script("GM_setValue, GM_xmlhttpRequest"))
        blocks = self._blocks(self.store.build_bootstrap())
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0]["id"], script.id)
        self.assertEqual(sorted(blocks[0]["grants"]), ["GM_setValue", "GM_xmlhttpRequest"])

    def test_grant_none_yields_empty_list(self):
        self.store.commit(make_script("none"))
        blocks = self._blocks(self.store.build_bootstrap())
        self.assertEqual(blocks[0]["grants"], [])

    def test_bootstrap_uses_grants_for_parameter_trimming(self):
        """注入脚本里必须真的按 block.grants 裁剪，而不是写死全量名单。"""
        src = us._BOOTSTRAP_JS
        self.assertIn("block.grants", src)
        self.assertIn("granted.indexOf", src)
        # 旧的写死名单不能同时存在
        self.assertNotIn(
            "var names = ['GM_info', 'unsafeWindow', 'GM_getValue'", src
        )


# --------------------------------------------------------------------------- #
# 宿主侧二次鉴权
# --------------------------------------------------------------------------- #
class HostSideGrantEnforcementTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        from litebrowser.crypto import DataVault

        self.vault = DataVault(self.root)
        self.vault.initialize()
        self.store = us.UserScriptStore(self.vault, _Config(), self.root)
        self.posted: list[str] = []
        self.opened: list[str] = []

    def tearDown(self):
        self._tmp.cleanup()

    def _handle(self, payload, page_url="https://example.com/p"):
        return us.handle_gm_message(
            payload,
            self.store,
            post_to_page=lambda js: self.posted.append(js),
            open_tab=lambda url: self.opened.append(url),
            page_url=page_url,
        )

    def test_storage_denied_without_grant(self):
        script = self.store.commit(make_script("GM_xmlhttpRequest"))
        self._handle({"__lite_gm": "value", "id": script.id, "key": "k", "value": "v"})
        self.assertEqual(self.store.values_for(script.id), {})

    def test_storage_allowed_with_grant(self):
        script = self.store.commit(make_script("GM_setValue"))
        self._handle({"__lite_gm": "value", "id": script.id, "key": "k", "value": "v"})
        self.assertEqual(self.store.values_for(script.id), {"k": "v"})

    def test_open_denied_without_grant(self):
        script = self.store.commit(make_script("GM_setValue"))
        self._handle({"__lite_gm": "open", "id": script.id, "url": "https://example.com/x"})
        self.assertEqual(self.opened, [])

    def test_menu_denied_without_grant(self):
        script = self.store.commit(make_script("GM_setValue"))
        self._handle({"__lite_gm": "menu", "id": script.id, "name": "n", "commandId": "c"})
        self.assertNotIn(script.id, self.store.menu_commands)

    def test_xhr_denied_without_grant(self):
        script = self.store.commit(make_script("GM_setValue"))
        with mock.patch.object(us, "_perform_request", return_value=dict(_EMPTY_RESULT)) as patched:
            self._handle({
                "__lite_gm": "xhr", "id": script.id, "requestId": "1",
                "details": {"url": "https://example.com/api"},
            })
        patched.assert_not_called()

    def test_xhr_denied_when_connect_missing(self):
        """有 GM_xmlhttpRequest 但没有 @connect → 只允许页面自身 host。"""
        script = self.store.commit(make_script("GM_xmlhttpRequest"))
        with mock.patch.object(us, "_perform_request", return_value=dict(_EMPTY_RESULT)) as patched:
            self._handle({
                "__lite_gm": "xhr", "id": script.id, "requestId": "1",
                "details": {"url": "https://other.example/api"},
            }, page_url="https://example.com/p")
        patched.assert_not_called()
        # 页面自身 host 允许
        with mock.patch.object(us, "_perform_request", return_value=dict(_EMPTY_RESULT)) as patched:
            self._handle({
                "__lite_gm": "xhr", "id": script.id, "requestId": "2",
                "details": {"url": "https://example.com/api"},
            }, page_url="https://example.com/p")
        patched.assert_called_once()

    def test_xhr_denied_for_unscoped_script(self):
        script = self.store.commit(make_script("none"))
        with mock.patch.object(us, "_perform_request", return_value=dict(_EMPTY_RESULT)) as patched:
            self._handle({
                "__lite_gm": "xhr", "id": script.id, "requestId": "1",
                "details": {"url": "https://example.com/api"},
            })
        patched.assert_not_called()


# --------------------------------------------------------------------------- #
# 重定向后重新检查
# --------------------------------------------------------------------------- #
class _FakeFetchResult:
    def __init__(self, body=b"ok", status=200, url="https://example.com/"):
        self.body = body
        self.status = status
        self.headers = {"content-type": "text/plain"}
        self.final_url = url
        self.redirects = 0
        self.content_type = "text/plain"


class RedirectRecheckTests(unittest.TestCase):
    def test_each_hop_is_checked(self):
        """模拟：首跳通过、重定向目标不在白名单 → 必须失败。"""
        script = make_script("GM_xmlhttpRequest", "example.com")
        seen: list[str] = []

        def fake_request(url, **kwargs):
            hop = kwargs.get("on_hop")
            self.assertIsNotNone(hop, "request() 必须收到 on_hop 回调")
            hop(url)                      # 第一跳：example.com，应通过
            seen.append(url)
            hop("https://evil.example/")  # 重定向第二跳：不在白名单 → 抛错
            return _FakeFetchResult()

        with mock.patch.object(us.safefetch, "request", side_effect=fake_request):
            result = us._perform_request(
                {"url": "https://example.com/a"},
                script=script,
                page_url="https://example.com/p",
            )
        self.assertFalse(result["ok"])
        self.assertIn("@connect", result["statusText"])
        self.assertEqual(seen, ["https://example.com/a"])

    def test_all_hops_allowed_returns_ok(self):
        script = make_script("GM_xmlhttpRequest", "example.com")

        def fake_request(url, **kwargs):
            hop = kwargs["on_hop"]
            hop(url)
            hop("https://example.com/redirected")
            return _FakeFetchResult(url="https://example.com/redirected")

        with mock.patch.object(us.safefetch, "request", side_effect=fake_request):
            result = us._perform_request(
                {"url": "https://example.com/a"},
                script=script,
                page_url="https://example.com/p",
            )
        self.assertTrue(result["ok"])

    def test_ssrf_still_applies_without_script(self):
        """没有脚本上下文时（内部调用），仍要经过 safefetch 的 SSRF 检查。"""
        result = us._perform_request({"url": "http://127.0.0.1/x"})
        self.assertFalse(result["ok"])

    def test_safefetch_still_blocks_file_scheme(self):
        script = make_script("GM_xmlhttpRequest", "*")
        result = us._perform_request(
            {"url": "file:///C:/Windows/win.ini"}, script=script
        )
        self.assertFalse(result["ok"])


# --------------------------------------------------------------------------- #
# 安装界面文案
# --------------------------------------------------------------------------- #
class InstallDialogTests(unittest.TestCase):
    def test_dialog_uses_effective_grants(self):
        src = (ROOT / "litebrowser" / "plugindialogs.py").read_text(encoding="utf-8")
        self.assertIn("grants_effective", src)
        self.assertIn("可访问域名", src)

    def test_dialog_warns_about_no_grant(self):
        src = (ROOT / "litebrowser" / "plugindialogs.py").read_text(encoding="utf-8")
        self.assertIn("拿不到任何 GM 权限", src)


if __name__ == "__main__":
    unittest.main()
