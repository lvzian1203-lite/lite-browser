"""「关于」里的「界面风格」必须随当前 UI 变化（需求 1.7.3-3）。

回归背景：这段文案原先写死成 ``界面风格：Windows XP (Luna)``，
无论用户用哪套主题，「关于」都显示 XP——用户直接反馈了这个问题。
现在它取自当前主题，并在主题被切换后**动态更新**。
"""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))

from PySide6.QtWidgets import QApplication  # noqa: E402

from litebrowser import i18n, theme  # noqa: E402
from litebrowser.dialogs import AboutPanel  # noqa: E402

_app = QApplication.instance() or QApplication([])

THEMES = ("xp", "win98", "win7", "win81", "win10", "harmony", "cat")


def _style_line(panel: AboutPanel) -> str:
    for line in panel.info.text().splitlines():
        if "界面风格" in line or "UI style" in line:
            return line
    return ""


class AboutStyleTextTests(unittest.TestCase):
    def setUp(self) -> None:
        i18n.set_language("zh_CN")

    def tearDown(self) -> None:
        i18n.set_language(i18n.DEFAULT_LANGUAGE)
        theme.set_current(theme.spec_for(theme.DEFAULT_THEME, "light", ""))

    def test_follows_current_theme(self) -> None:
        """每套主题都要显示自己的名字，而不是固定的 Windows XP。"""
        seen: set[str] = set()
        for theme_id in THEMES:
            with self.subTest(theme=theme_id):
                theme.set_current(theme.spec_for(theme_id, "light", ""))
                panel = AboutPanel(None, engine_id="webview2")
                line = _style_line(panel)
                expected = theme.spec_for(theme_id, "light", "").name
                self.assertIn(expected, line)
                seen.add(line)
                panel.deleteLater()
        self.assertEqual(len(seen), len(THEMES), "不同主题应给出不同的界面风格文案")

    def test_not_hardcoded_to_xp(self) -> None:
        theme.set_current(theme.spec_for("cat", "light", ""))
        panel = AboutPanel(None, engine_id="webview2")
        self.assertNotIn("Windows XP", _style_line(panel))
        panel.deleteLater()

    def test_updates_when_theme_changes(self) -> None:
        """面板已经打开时切换主题，文本要自己跟上。"""
        theme.set_current(theme.spec_for("xp", "light", ""))
        panel = AboutPanel(None, engine_id="webview2")
        self.assertIn("Windows XP", _style_line(panel))

        theme.set_current(theme.spec_for("cat", "light", ""))
        panel.refresh_info()          # 定时器做的就是这件事
        self.assertIn(theme.spec_for("cat", "light", "").name, _style_line(panel))
        panel.deleteLater()

    def test_text_follows_interface_language(self) -> None:
        theme.set_current(theme.spec_for("cat", "light", ""))
        panel_zh = AboutPanel(None, engine_id="webview2")
        self.assertTrue(_style_line(panel_zh).startswith("界面风格："))
        panel_zh.deleteLater()

        i18n.set_language("en")
        panel_en = AboutPanel(None, engine_id="webview2")
        self.assertTrue(_style_line(panel_en).startswith("UI style:"))
        # 英文下主题名也要翻译（哈基米 -> Hakimi）
        self.assertIn("Hakimi", _style_line(panel_en))
        panel_en.deleteLater()

    def test_source_has_no_hardcoded_style(self) -> None:
        """静态检查：关于面板里不允许再出现写死的界面风格名字。"""
        source = (ROOT / "litebrowser" / "dialogs.py").read_text(encoding="utf-8")
        offenders = [
            f"{index}: {line.strip()}"
            for index, line in enumerate(source.splitlines(), 1)
            if "界面风格：" in line and "Windows XP" in line
        ]
        self.assertEqual(offenders, [], "关于面板的界面风格又被写死了：\n" + "\n".join(offenders))


if __name__ == "__main__":
    unittest.main(verbosity=2)
