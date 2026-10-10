"""首页地址解析测试（需求：打开浏览器后主页要能正确加载）。

回归背景：配置里的首页常常写成 ``cn.bing.com``（没有协议头），
也可能被填成关键字。原先只有**启动路径**会补全，「主页」按钮、
错误页的「回到主页」和「＋ 新标签页」直接把原始值丢给内核，
于是这些入口会加载失败——地址栏看着对，页面却打不开。
"""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))

from litebrowser.browser import MainWindow  # noqa: E402
from litebrowser.config import DEFAULT_HOMEPAGE, SEARCH_ENGINES  # noqa: E402


class _Config:
    """只提供首页解析需要的两个接口。"""

    def __init__(self, homepage: str, engine_id: str = "bing") -> None:
        self.homepage = homepage
        self._engine_id = engine_id

    def get(self, key, default=None):
        if key == "search_engine":
            return self._engine_id
        return default

    def search_url(self, text: str) -> str:
        for engine in SEARCH_ENGINES:
            if engine["id"] == self._engine_id:
                from urllib.parse import quote

                return engine["url"].replace("{query}", quote(text))
        return DEFAULT_HOMEPAGE


class _Host:
    """把 MainWindow 的首页解析方法挂到一个轻量宿主上。"""

    normalize_homepage = staticmethod(MainWindow.normalize_homepage)
    home_url = MainWindow.home_url
    _startup_url = MainWindow._startup_url

    def __init__(self, homepage: str) -> None:
        self.config = _Config(homepage)


class HomeUrlTests(unittest.TestCase):
    def test_bare_domain_gets_https(self) -> None:
        """最常踩的坑：首页写成不带协议头的域名。"""
        for value in ("cn.bing.com", "www.example.com", "example.com/path"):
            with self.subTest(value=value):
                self.assertEqual(_Host(value).home_url(), "https://" + value)

    def test_full_url_untouched(self) -> None:
        for value in ("https://example.com/", "http://localhost:8123/x",
                      "about:blank", "file:///D:/x.html", "lite:home"):
            with self.subTest(value=value):
                self.assertEqual(_Host(value).home_url(), value)

    def test_local_addresses(self) -> None:
        self.assertEqual(_Host("localhost:8123").home_url(), "http://localhost:8123")
        self.assertEqual(_Host("127.0.0.1:9000").home_url(), "http://127.0.0.1:9000")

    def test_empty_falls_back_to_default(self) -> None:
        for value in ("", "   ", None):
            with self.subTest(value=value):
                self.assertEqual(_Host(value).home_url(), DEFAULT_HOMEPAGE)

    def test_keyword_goes_to_search(self) -> None:
        """首页被填成关键字时要交给搜索引擎，而不是当成网址去加载。"""
        target = _Host("哈基米").home_url()
        self.assertIn("cn.bing.com/search", target)
        self.assertIn("%E5%93%88%E5%9F%BA%E7%B1%B3", target)

    def test_keyword_with_space_goes_to_search(self) -> None:
        target = _Host("lite browser 下载").home_url()
        self.assertIn("cn.bing.com/search", target)

    def test_startup_url_uses_same_resolution(self) -> None:
        """启动路径与「主页」按钮必须给出同一个地址。"""
        for value in ("cn.bing.com", "example.com", "哈基米", ""):
            with self.subTest(value=value):
                host = _Host(value)
                self.assertEqual(host._startup_url(), host.home_url())

    def test_no_code_path_bypasses_home_url(self) -> None:
        """静态检查：除了 home_url() 自己，不允许再直接读 config.homepage。"""
        source = (ROOT / "litebrowser" / "browser.py").read_text(encoding="utf-8")
        offenders = [
            f"{index}: {line.strip()}"
            for index, line in enumerate(source.splitlines(), 1)
            if "config.homepage" in line and "raw = str(" not in line
        ]
        self.assertEqual(offenders, [],
                         "这些地方绕过了 home_url()，首页补全会失效：\n" + "\n".join(offenders))


if __name__ == "__main__":
    unittest.main(verbosity=2)
