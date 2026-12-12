"""油猴脚本（userscript）支持测试。

覆盖：
* 元数据解析（@match / @include / @exclude / @run-at / @grant / @require）；
* URL 匹配规则（含 `<all_urls>`、通配、正则写法、glob 兜底）；
* 存储层：两阶段安装（先解析、用户确认后再落盘）、启停、删除、
  GM 数据加密往返、引导脚本生成；
* 宿主侧 GM 消息处理（存值 / 删值 / 菜单 / 打开标签页 / 未知指令）。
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

from litebrowser import userscripts as us  # noqa: E402

SAMPLE = """// ==UserScript==
// @name         演示脚本
// @namespace    https://example.com/demo
// @version      1.4.2
// @description  在示例站点上插入一条提示
// @match        https://example.com/*
// @match        *://*.example.org/*
// @exclude      https://example.com/private/*
// @run-at       document-idle
// @grant        GM_setValue
// @grant        GM_getValue
// @require      https://example.com/lib.js
// ==/UserScript==
document.title = '由油猴脚本改写';
"""


class _Config:
    """最小配置替身：只实现 get/set。"""

    def __init__(self) -> None:
        self._data: dict = {}

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value, save=True):  # noqa: A003
        self._data[key] = value


class PatternTests(unittest.TestCase):
    def test_match_scheme_host_path(self) -> None:
        regex = us.pattern_to_regex("https://example.com/*")
        self.assertTrue(regex)
        import re

        self.assertTrue(re.match(regex, "https://example.com/a/b"))
        self.assertFalse(re.match(regex, "http://example.com/a"))     # scheme 不符
        self.assertFalse(re.match(regex, "https://other.com/a"))      # host 不符

    def test_all_urls(self) -> None:
        import re

        regex = us.pattern_to_regex("<all_urls>")
        for url in ("https://a.com/", "http://b.cn/x?y=1", "file:///C:/x.html"):
            self.assertTrue(re.match(regex, url), url)

    def test_wildcard_scheme_and_host(self) -> None:
        import re

        regex = us.pattern_to_regex("*://*/*")
        self.assertTrue(re.match(regex, "https://any.example.com/path"))
        self.assertTrue(re.match(regex, "http://x.y/z"))

    def test_subdomain_wildcard(self) -> None:
        import re

        regex = us.pattern_to_regex("*://*.example.org/*")
        self.assertTrue(re.match(regex, "https://a.example.org/x"))
        self.assertTrue(re.match(regex, "http://b.example.org/"))
        self.assertFalse(re.match(regex, "https://example.com/x"))

    def test_regex_literal(self) -> None:
        self.assertEqual(us.pattern_to_regex("/foo.*bar/"), "foo.*bar")

    def test_glob_fallback(self) -> None:
        import re

        regex = us.pattern_to_regex("example.com/*")
        self.assertTrue(re.match(regex, "example.com/anything"))

    def test_empty(self) -> None:
        self.assertEqual(us.pattern_to_regex(""), "")
        self.assertEqual(us.pattern_to_regex(None), "")


class ParseTests(unittest.TestCase):
    def test_metadata(self) -> None:
        script = us.parse_userscript(SAMPLE)
        self.assertEqual(script.name, "演示脚本")
        self.assertEqual(script.version, "1.4.2")
        self.assertEqual(script.namespace, "https://example.com/demo")
        self.assertEqual(script.run_at, "document-idle")
        self.assertEqual(script.grants, ["GM_setValue", "GM_getValue"])
        self.assertEqual(script.requires, ["https://example.com/lib.js"])
        self.assertEqual(len(script.matches), 2)
        self.assertEqual(script.excludes, ["https://example.com/private/*"])
        self.assertTrue(script.id)
        self.assertIn("document.title", script.source)

    def test_missing_metadata_raises(self) -> None:
        with self.assertRaises(ValueError):
            us.parse_userscript("console.log('not a userscript');")

    def test_default_pattern_when_absent(self) -> None:
        """v1.7.7：没有 @match/@include 时**不再**兜底成 *://*/*，脚本不会运行。"""
        text = SAMPLE.replace("// @match        https://example.com/*\n", "")
        text = text.replace("// @match        *://*.example.org/*\n", "")
        script = us.parse_userscript(text)
        self.assertEqual(script.matches, [])
        self.assertEqual(script.includes, [])
        self.assertEqual(script.patterns, [])
        # 关键断言：不匹配任何 URL（包括它原本想生效的站点）
        self.assertFalse(script.matches_url("https://example.com/page"))
        self.assertFalse(script.matches_url("https://anything.example/"))
        # 界面文案也要如实告诉用户"不会运行"
        self.assertIn("不会运行", script.patterns_text)

    def test_matches_url(self) -> None:
        script = us.parse_userscript(SAMPLE)
        self.assertTrue(script.matches_url("https://example.com/page"))
        self.assertTrue(script.matches_url("http://sub.example.org/x"))
        self.assertFalse(script.matches_url("https://example.com/private/secret"))
        self.assertFalse(script.matches_url("https://other.net/"))

    def test_patterns_text(self) -> None:
        script = us.parse_userscript(SAMPLE)
        self.assertIn("example.com", script.patterns_text)


class StoreTests(unittest.TestCase):
    def setUp(self) -> None:
        import tempfile

        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        from litebrowser.crypto import DataVault

        self.vault = DataVault(self.root)
        self.vault.initialize()
        self.config = _Config()
        self.store = us.UserScriptStore(self.vault, self.config, self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_two_phase_install(self) -> None:
        """先解析不落盘；commit 之后才真正安装。"""
        script = self.store.parse_text(SAMPLE, "demo.user.js")
        self.assertEqual(self.store.count(), 0, "parse 阶段不应写入")
        self.assertEqual(list(self.store.directory().glob("*.user.js")), [])

        self.store.commit(script)
        self.assertEqual(self.store.count(), 1)
        files = list(self.store.directory().glob("*.user.js"))
        self.assertEqual(len(files), 1)
        self.assertTrue(files[0].name.endswith(".user.js"))

    def test_discard_leaves_nothing(self) -> None:
        script = self.store.parse_text(SAMPLE, "demo.user.js")
        self.store.discard(script)
        self.assertEqual(self.store.count(), 0)
        self.assertEqual(list(self.store.directory().glob("*.user.js")), [])

    def test_reload_persists(self) -> None:
        self.store.commit(self.store.parse_text(SAMPLE, "demo.user.js"))
        again = us.UserScriptStore(self.vault, self.config, self.root)
        self.assertEqual(again.count(), 1)
        self.assertEqual(again.all()[0].name, "演示脚本")

    def test_enable_disable(self) -> None:
        script = self.store.commit(self.store.parse_text(SAMPLE, "demo.user.js"))
        self.store.set_enabled(script.id, False)
        self.assertEqual(len(self.store.enabled()), 0)
        self.assertEqual(self.store.matching("https://example.com/x"), [])
        # 停用状态要落进配置
        self.assertIn(script.id, self.config.get("disabled_userscripts") or [])
        self.store.set_enabled(script.id, True)
        self.assertEqual(len(self.store.matching("https://example.com/x")), 1)

    def test_remove(self) -> None:
        script = self.store.commit(self.store.parse_text(SAMPLE, "demo.user.js"))
        self.assertTrue(self.store.remove(script.id))
        self.assertEqual(self.store.count(), 0)
        self.assertEqual(list(self.store.directory().glob("*.user.js")), [])

    def test_gm_values_round_trip(self) -> None:
        script = self.store.commit(self.store.parse_text(SAMPLE, "demo.user.js"))
        self.store.set_value(script.id, "theme", {"dark": True})
        again = us.UserScriptStore(self.vault, self.config, self.root)
        self.assertEqual(again.values_for(script.id), {"theme": {"dark": True}})
        again.delete_value(script.id, "theme")
        self.assertEqual(again.values_for(script.id), {})

    def test_gm_values_are_encrypted_on_disk(self) -> None:
        """GM 数据必须加密落盘，明文不应出现在文件里。"""
        script = self.store.commit(self.store.parse_text(SAMPLE, "demo.user.js"))
        self.store.set_value(script.id, "secret", "不该以明文出现")
        blob = (self.root / "data" / "userscripts.dat").read_bytes()
        self.assertNotIn("不该以明文出现".encode("utf-8"), blob)

    def test_bootstrap_contains_script(self) -> None:
        script = self.store.commit(self.store.parse_text(SAMPLE, "demo.user.js"))
        js = self.store.build_bootstrap()
        self.assertIn(script.id, js)
        self.assertIn("document.title", js)          # 脚本体已内联
        self.assertIn("https://example.com/*", js)   # 匹配规则已转成正则
        self.assertIn("__lbGmResult", js)            # GM 回调入口在
        self.assertNotIn("__LB_SCRIPTS__", js)       # 占位符已替换
        self.assertNotIn("__LB_VERSION__", js)       # 版本占位符已替换

    def test_bootstrap_empty_when_no_scripts(self) -> None:
        self.assertNotIn("演示脚本", self.store.build_bootstrap())


class GmMessageTests(unittest.TestCase):
    def setUp(self) -> None:
        import tempfile

        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        from litebrowser.crypto import DataVault

        self.vault = DataVault(self.root)
        self.vault.initialize()
        self.store = us.UserScriptStore(self.vault, _Config(), self.root)
        self.script = self.store.commit(
            self.store.parse_text(SAMPLE, "demo.user.js")
        )
        self.posted: list[str] = []
        self.opened: list[str] = []

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _handle(self, payload: dict) -> bool:
        return us.handle_gm_message(
            payload, self.store,
            post_to_page=lambda js: self.posted.append(js),
            open_tab=lambda url: self.opened.append(url),
        )

    def _commit_with_grants(self, *grants: str):
        """用指定 @grant 造一个新脚本（id 由 namespace|name|version 决定，需要改名）。"""
        text = SAMPLE
        # 去掉原有的两行 grant
        text = text.replace("// @grant        GM_setValue\n", "")
        text = text.replace("// @grant        GM_getValue\n", "")
        extra = "".join("// @grant        %s\n" % g for g in grants)
        text = text.replace("// @require", extra + "// @require")
        text = text.replace("// @name         演示脚本", "// @name         演示脚本-" + "-".join(grants))
        return self.store.commit(self.store.parse_text(text, "demo2.user.js"))

    def test_value_set_and_delete(self) -> None:
        self.assertTrue(self._handle({
            "__lite_gm": "value", "id": self.script.id, "key": "a", "value": 1,
        }))
        self.assertEqual(self.store.values_for(self.script.id), {"a": 1})
        self.assertTrue(self._handle({
            "__lite_gm": "value", "id": self.script.id, "key": "a", "remove": True,
        }))
        self.assertEqual(self.store.values_for(self.script.id), {})

    def test_open_tab_requires_grant(self) -> None:
        """v1.7.7：没有 @grant GM_openInTab 的脚本，伪造 open 消息也不生效。"""
        self.assertTrue(self._handle({"__lite_gm": "open", "url": "https://example.com/"}))
        self.assertEqual(self.opened, [])

    def test_open_tab_with_grant(self) -> None:
        script = self._commit_with_grants("GM_openInTab")
        self.assertTrue(self._handle({
            "__lite_gm": "open", "id": script.id, "url": "https://example.com/",
        }))
        self.assertEqual(self.opened, ["https://example.com/"])

    def test_menu_command_requires_grant(self) -> None:
        self.assertTrue(self._handle({
            "__lite_gm": "menu", "id": self.script.id,
            "commandId": "cmd1", "name": "打开设置",
        }))
        self.assertNotIn(self.script.id, self.store.menu_commands)

    def test_menu_command_with_grant(self) -> None:
        script = self._commit_with_grants("GM_registerMenuCommand")
        self.assertTrue(self._handle({
            "__lite_gm": "menu", "id": script.id,
            "commandId": "cmd1", "name": "打开设置",
        }))
        self.assertEqual(self.store.menu_commands[script.id][0][0], "打开设置")

    def test_unknown_op_is_ignored(self) -> None:
        self.assertFalse(self._handle({"__lite_gm": "nope"}))
        self.assertFalse(self._handle({"not_gm": True}))

    def test_plain_message_is_not_gm(self) -> None:
        """页面原有的 hover/adpick 消息不能被当成 GM 请求。"""
        self.assertFalse(self._handle({"__lite": "hover", "url": "https://a/"}))
        self.assertEqual(self.posted, [])


class TampermonkeyLinkTests(unittest.TestCase):
    """界面里必须给出导向油猴官网的链接（用户自己去挑脚本）。"""

    def test_official_urls(self) -> None:
        self.assertEqual(us.TAMPERMONKEY_URL, "https://www.tampermonkey.net/")
        self.assertTrue(us.GREASYFORK_URL.startswith("https://greasyfork.org"))

    def test_dialog_references_official_url(self) -> None:
        source = (ROOT / "litebrowser" / "plugindialogs.py").read_text(encoding="utf-8")
        self.assertIn("TAMPERMONKEY_URL", source)
        self.assertIn("获取脚本", source)
        # 安装确认框必须存在，且默认按钮是"取消"
        self.assertIn("class UserScriptConfirmDialog", source)
        self.assertIn("setDefault(True)", source)

    def test_install_is_user_decided(self) -> None:
        """安装必须经过确认：browser.py 里 .user.js 走询问流程。"""
        source = (ROOT / "litebrowser" / "browser.py").read_text(encoding="utf-8")
        self.assertIn("offer_userscript_install", source)
        self.assertIn("Parse", source.replace("parse_url", "Parse"))
        # 用户取消时必须丢弃，不得偷偷装上
        self.assertIn("discard(", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
