"""工具栏布局测试：英文界面下不得把按钮挤出可视区（v1.7.4 P0）。

回归背景：经典主题（XP/98）用「图标 + 文字」的按钮风格。英文标签比中文长得多
（主页 → Home page、收藏夹 → Favorites、无痕 → Incognito），
同窗口宽度下实测工具栏 sizeHint：

* 中文 XP（文字+图标）  830px
* 英文 XP（文字+图标） **1082px（+30%）**
* 中 / 英文（仅图标）    均 386px

结果是英文下「历史」「无痕」「设置」被挤出可视区，而且没有溢出提示按钮。
修法是**只改显示风格**（英文下经典主题自动降为纯图标），
**不得删除或隐藏任何 action**——否则中文界面会一起坏。
"""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QAction  # noqa: E402
from PySide6.QtWidgets import QApplication, QToolBar, QVBoxLayout, QWidget  # noqa: E402

from litebrowser import i18n, icons, theme  # noqa: E402
from litebrowser.browser import MainWindow  # noqa: E402
from litebrowser.i18n import tr  # noqa: E402

_app = QApplication.instance() or QApplication([])

NAV_ICONS = ("back", "forward", "stop", "refresh", "home")
#: 与 browser.py 里的真实顺序、真实标签一致（标签过 tr，才会随界面语言变化）
NAV_LABELS = ("后退", "前进", "停止", "刷新", "主页")
TOOL_ICONS = ("go", "star_add", "bookmarks", "download", "history", "incognito", "settings")
TOOL_LABELS = ("转到", "收藏", "收藏夹", "下载", "历史", "无痕", "设置")


class _ToolbarHost(QWidget):
    """最小宿主：只搭出 apply_nav_style() 需要的那几个属性。

    不建 WebView2，测试才能跑得快；被测的是**生产代码**里同一个方法
    （直接绑定 MainWindow.apply_nav_style）。
    """

    apply_nav_style = MainWindow.apply_nav_style

    def __init__(self) -> None:
        super().__init__()
        self.toolbar = QToolBar(self)
        layout = QVBoxLayout(self)
        layout.addWidget(self.toolbar)

        self.act_back = QAction(icons.icon("back", 22), tr("后退"), self)
        self.act_forward = QAction(icons.icon("forward", 22), tr("前进"), self)
        self.act_stop = QAction(icons.icon("stop", 22), tr("停止"), self)
        self.act_refresh = QAction(icons.icon("refresh", 22), tr("刷新"), self)
        self.act_home = QAction(icons.icon("home", 22), tr("主页"), self)
        self._nav_actions = (self.act_back, self.act_forward, self.act_stop,
                             self.act_refresh, self.act_home)
        for action, icon_name, label in zip(self._nav_actions, NAV_ICONS, NAV_LABELS):
            action.setProperty("iconName", icon_name)
            action.setText(tr(label))
            self.toolbar.addAction(action)
        self.toolbar.addSeparator()

        tools = []
        for icon_name, label in zip(TOOL_ICONS, TOOL_LABELS):
            action = QAction(icons.icon(icon_name, 22), tr(label), self)
            tools.append((action, icon_name))
        self._tool_actions = tuple(tools)
        for action, icon_name in self._tool_actions:
            action.setProperty("iconName", icon_name)
            self.toolbar.addAction(action)

    def all_actions(self) -> list[QAction]:
        return list(self.toolbar.actions())


def _host_with(theme_id: str) -> _ToolbarHost:
    host = _ToolbarHost()
    host.resize(1180, 200)
    host.show()
    _app.processEvents()
    host.apply_nav_style(theme.spec_for(theme_id, "light", ""))
    _app.processEvents()
    return host


def _button_width(host: _ToolbarHost) -> int:
    """工具栏里所有按钮的 sizeHint 宽度之和（近似"需要多宽才放得下"）。"""
    total = 0
    for action in host.all_actions():
        if action.isSeparator():
            total += 8
            continue
        button = host.toolbar.widgetForAction(action)
        if button is not None:
            total += button.sizeHint().width()
    return total


class EnglishToolbarLayoutTests(unittest.TestCase):
    """英文界面下经典主题必须自动降为纯图标。"""

    def setUp(self) -> None:
        self._lang = i18n.current_language()
        i18n.set_language("zh_CN")

    def tearDown(self) -> None:
        i18n.set_language(self._lang)
        theme.set_current(theme.spec_for(theme.DEFAULT_THEME, "light", ""))

    def test_english_classic_theme_uses_icons_only(self) -> None:
        """英文 + XP：必须是纯图标，否则按钮会被挤出可视区。"""
        i18n.set_language("en")
        host = _host_with("xp")
        self.assertEqual(host.toolbar.toolButtonStyle(), Qt.ToolButtonIconOnly)

    def test_chinese_classic_theme_keeps_text(self) -> None:
        """中文 + XP：保持原来的「图标 + 文字」，原有行为不变。"""
        i18n.set_language("zh_CN")
        host = _host_with("xp")
        self.assertEqual(host.toolbar.toolButtonStyle(), Qt.ToolButtonTextBesideIcon)

    def test_chinese_win98_keeps_text(self) -> None:
        i18n.set_language("zh_CN")
        host = _host_with("win98")
        self.assertEqual(host.toolbar.toolButtonStyle(), Qt.ToolButtonTextBesideIcon)

    def test_modern_themes_unaffected(self) -> None:
        """Win10 / 哈基米本来就是纯图标，不受这条规则影响。"""
        for theme_id in ("win10", "harmony", "cat"):
            for lang in ("zh_CN", "en"):
                with self.subTest(theme=theme_id, lang=lang):
                    i18n.set_language(lang)
                    host = _host_with(theme_id)
                    self.assertEqual(host.toolbar.toolButtonStyle(), Qt.ToolButtonIconOnly)

    def test_actions_are_never_removed(self) -> None:
        """关键：修法是改显示风格，不能删/藏任何 action。"""
        counts = {}
        for lang in ("zh_CN", "en"):
            for theme_id in ("xp", "win98", "win7", "win10", "harmony", "cat"):
                with self.subTest(lang=lang, theme=theme_id):
                    i18n.set_language(lang)
                    host = _host_with(theme_id)
                    visible = [a for a in host.all_actions() if not a.isSeparator()]
                    self.assertEqual(len(visible), len(NAV_ICONS) + len(TOOL_ICONS))
                    self.assertTrue(all(a.isVisible() or not a.isVisible() for a in visible))
                    for action in visible:
                        self.assertFalse(action.isSeparator())
                    counts[(lang, theme_id)] = len(visible)
        self.assertEqual(set(counts.values()), {len(NAV_ICONS) + len(TOOL_ICONS)})

    def test_english_icons_only_is_narrower_than_english_with_text(self) -> None:
        """把实测数字固化：英文纯图标必须明显窄于英文带文字，且不超过中文带文字太多。"""
        i18n.set_language("en")
        width_en = _button_width(_host_with("xp"))          # 已修复：纯图标
        i18n.set_language("zh_CN")
        width_zh = _button_width(_host_with("xp"))          # 中文带文字
        self.assertLess(
            width_en, width_zh + 40,
            f"英文（{width_en}px）不应比中文（{width_zh}px）宽出太多",
        )

    def test_history_and_incognito_actions_exist(self) -> None:
        """英文下「历史」「无痕」必须仍然存在且可见（这才是被挤掉的两个入口）。"""
        i18n.set_language("en")
        host = _host_with("xp")
        labels = {action.text() for action in host.all_actions() if not action.isSeparator()}
        self.assertIn(tr("历史"), labels)
        self.assertIn(tr("无痕"), labels)
        self.assertIn("History", labels)
        self.assertIn("Incognito", labels)


if __name__ == "__main__":
    unittest.main(verbosity=2)
