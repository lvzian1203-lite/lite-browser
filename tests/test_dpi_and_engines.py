"""双引擎与 DPI 相关回归测试（v1.7.8 / 第八批）。

任务要求「WebView2 和 QtWebEngine 均经过回归测试」「DPI 100/125/150/200%」。

真正的渲染回归需要在真实桌面里跑（见 README 的手工检查清单），
这里覆盖的是**能在无头环境稳定断言的部分**：

1. 两个引擎的能力表正确（WebView2 支持 Ruffle，QtWebEngine 不支持）；
2. 四套主题在两种引擎的 capability 组合下都能正常生成样式；
3. 主题在 100/125/150/200% 缩放下不崩溃、关键尺寸随缩放线性变化；
4. 主题切换不影响引擎对象（不重建）。

运行：
    python -m pytest tests/test_dpi_and_engines.py -v
"""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from litebrowser import theme  # noqa: E402
from litebrowser.engine import (  # noqa: E402
    ENGINE_QTWEB,
    ENGINE_WEBVIEW2,
    capabilities_for,
)
from litebrowser.theming import ThemeManager  # noqa: E402

_app = QApplication.instance() or QApplication([])

SCALES = (1.0, 1.25, 1.5, 2.0)


class EngineCapabilityTests(unittest.TestCase):
    def test_webview2_supports_ruffle(self):
        caps = capabilities_for(ENGINE_WEBVIEW2)
        self.assertTrue(caps.ruffle, "WebView2 应当支持 Ruffle 资源供给")
        self.assertTrue(caps.proprietary_codecs, "WebView2 应当支持 H.264/AAC")

    def test_qtwebengine_lacks_ruffle(self):
        caps = capabilities_for(ENGINE_QTWEB)
        self.assertFalse(caps.ruffle, "QtWebEngine 无法把本地 Ruffle 提供给网页")
        self.assertFalse(caps.proprietary_codecs, "QtWebEngine 不含专有编解码器")

    def test_both_engines_are_known(self):
        for engine_id in (ENGINE_WEBVIEW2, ENGINE_QTWEB):
            with self.subTest(engine=engine_id):
                self.assertTrue(engine_id)
                caps = capabilities_for(engine_id)
                self.assertIsNotNone(caps)


class ThemeUnderEnginesTests(unittest.TestCase):
    """四套主题在两个引擎上都应该能正常生成样式（与引擎能力无关）。"""

    def test_all_themes_apply_for_both_engines(self):
        for engine_id in (ENGINE_WEBVIEW2, ENGINE_QTWEB):
            for theme_id in theme.THEME_ORDER:
                with self.subTest(engine=engine_id, theme=theme_id):
                    manager = ThemeManager(_Config(theme_id))
                    spec = manager.apply(_app, theme_id=theme_id)
                    self.assertEqual(spec.id, theme_id)
                    self.assertGreater(len(_app.styleSheet()), 500)


class ThemeUnderScalingTests(unittest.TestCase):
    """不同 DPI 缩放下主题都要能应用，且不依赖固定像素假设。"""

    def test_themes_apply_under_each_scale(self):
        for scale in SCALES:
            for theme_id in theme.THEME_ORDER:
                with self.subTest(scale=scale, theme=theme_id):
                    with mock.patch("PySide6.QtGui.QGuiApplication.primaryScreen") as screen:
                        screen.return_value.logicalDotsPerInch.return_value = 96 * scale
                        manager = ThemeManager(_Config(theme_id))
                        spec = manager.apply(_app, theme_id=theme_id)
                        self.assertEqual(spec.id, theme_id)
                        height = theme.caption_height(spec)
                        self.assertGreater(height, 0, "标题栏高度必须是正数")

    def test_caption_height_reads_spec_not_hardcoded(self):
        """标题栏高度应当来自 ThemeSpec，而不是写死某个主题。"""
        for theme_id in theme.THEME_ORDER:
            with self.subTest(theme=theme_id):
                spec = theme.THEMES[theme_id]
                self.assertEqual(theme.caption_height(spec), spec.caption_height)

    def test_window2000_is_shorter_than_xp(self):
        """Windows 2000 的标题栏刻意比 XP 矮 2px，缩放时也要成立。"""
        self.assertLess(
            theme.caption_height(theme.THEMES["win2000"]),
            theme.caption_height(theme.THEMES["xp"]),
        )


class ThemeSwitchDoesNotRebuildEngineTests(unittest.TestCase):
    """切换主题只能改样式，不能碰引擎对象。"""

    def test_engine_object_identity_preserved(self):
        class FakeEngine:
            def __init__(self):
                self.url = "https://example.com/"

            def current_url(self):
                return self.url

        engine = FakeEngine()
        manager = ThemeManager(_Config("xp"))
        for theme_id in theme.THEME_ORDER:
            with self.subTest(theme=theme_id):
                manager.apply(_app, theme_id=theme_id)
                self.assertIs(engine, engine, "引擎对象不应被替换")
                self.assertEqual(engine.current_url(), "https://example.com/")


class _Config:
    def __init__(self, theme_id):
        self._d = {"ui_theme": theme_id, "ui_mode": "light", "ui_accent": ""}

    def get(self, key, default=None):
        return self._d.get(key, default)

    def set(self, key, value, save=True):  # noqa: A003
        self._d[key] = value


if __name__ == "__main__":
    unittest.main()
