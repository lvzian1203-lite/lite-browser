"""旧主题配置迁移测试（v1.7.8 / 第二批）。

背景：v1.7.8 删除了 Windows 7 / Windows 8.1 / Windows 10 三套自绘主题。
老用户的 ``settings.json`` 里仍然写着这些 id，升级后必须：

1. 不崩、不报错；
2. 迁移到一个当前存在的主题；
3. **只改 ``ui_theme``，其他设置一个都不能丢**；
4. 迁移结果要写回磁盘，避免每次启动都重复迁移。

运行：
    python -m pytest tests/test_theme_migration.py -v
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from litebrowser import theme  # noqa: E402
from litebrowser.config import Config  # noqa: E402

_app = QApplication.instance() or QApplication([])

REMOVED = ("win7", "win81", "win10")


class RemovedThemeTests(unittest.TestCase):
    def test_removed_themes_are_gone(self):
        for tid in REMOVED:
            with self.subTest(theme=tid):
                self.assertNotIn(tid, theme.THEMES)
                self.assertNotIn(tid, theme.THEME_ORDER)

    def test_removed_themes_map_to_harmony(self):
        for tid in REMOVED:
            with self.subTest(theme=tid):
                self.assertEqual(theme.REMOVED_THEMES[tid], "harmony")
                self.assertEqual(theme.spec_for(tid).id, "harmony")

    def test_older_removed_themes_keep_their_mapping(self):
        self.assertEqual(theme.spec_for("mac").id, theme.DEFAULT_THEME)
        self.assertEqual(theme.spec_for("win11").id, "cat")

    def test_unknown_and_empty_fall_back(self):
        for tid in ("", "no-such-theme", None):
            with self.subTest(theme=tid):
                self.assertEqual(theme.spec_for(tid).id, theme.DEFAULT_THEME)

    def test_four_themes_remain(self):
        self.assertEqual(theme.THEME_ORDER, ["xp", "win2000", "harmony", "cat"])
        for tid in theme.THEME_ORDER:
            with self.subTest(theme=tid):
                self.assertTrue(theme.stylesheet(theme.THEMES[tid]))


class ConfigMigrationTests(unittest.TestCase):
    """真实读写 settings.json 的迁移行为。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.path = self.root / "settings.json"

    def tearDown(self):
        self._tmp.cleanup()

    def _config_with(self, payload: dict) -> Config:
        self.path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        with mock.patch("litebrowser.config.data_dir", return_value=self.root):
            return Config()

    def test_win10_migrates_and_keeps_other_settings(self):
        cfg = self._config_with({
            "ui_theme": "win10",
            "homepage": "https://example.com/",
            "ui_language": "en",
            "zoom": 1.25,
            "history_keep_days": 30,
            "block_popups": False,
            "update_check_interval": "weekly",
        })
        self.assertEqual(cfg.get("ui_theme"), "harmony")
        # 其余设置必须原样保留
        self.assertEqual(cfg.get("homepage"), "https://example.com/")
        self.assertEqual(cfg.get("ui_language"), "en")
        self.assertAlmostEqual(float(cfg.get("zoom")), 1.25)
        self.assertEqual(int(cfg.get("history_keep_days")), 30)
        self.assertFalse(bool(cfg.get("block_popups")))
        self.assertEqual(cfg.get("update_check_interval"), "weekly")

    def test_migration_is_written_back(self):
        self._config_with({"ui_theme": "win7", "homepage": "https://a.example/"})
        saved = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(saved["ui_theme"], "harmony")
        self.assertEqual(saved["homepage"], "https://a.example/")

    def test_valid_theme_is_not_rewritten(self):
        before = {"ui_theme": "cat", "homepage": "https://b.example/"}
        self.path.write_text(json.dumps(before), encoding="utf-8")
        mtime_before = self.path.stat().st_mtime_ns
        with mock.patch("litebrowser.config.data_dir", return_value=self.root):
            cfg = Config()
        self.assertEqual(cfg.get("ui_theme"), "cat")
        self.assertEqual(
            self.path.stat().st_mtime_ns, mtime_before,
            "主题有效时不应重写配置文件",
        )

    def test_unknown_theme_migrates_to_default(self):
        cfg = self._config_with({"ui_theme": "totally-made-up"})
        self.assertEqual(cfg.get("ui_theme"), theme.DEFAULT_THEME)

    def test_old_win98_migrates_to_win2000(self):
        """v1.7.8：win98 升级为 win2000 主题，旧配置自动迁移。"""
        self.assertEqual(theme.REMOVED_THEMES.get("win98"), "win2000")
        cfg = self._config_with({"ui_theme": "win98"})
        self.assertEqual(cfg.get("ui_theme"), "win2000")
        self.assertEqual(theme.spec_for(cfg.get("ui_theme")).id, "win2000")

    def test_missing_file_uses_defaults(self):
        with mock.patch("litebrowser.config.data_dir", return_value=self.root):
            cfg = Config()
        self.assertEqual(cfg.get("ui_theme"), theme.DEFAULT_THEME)

    def test_corrupt_json_does_not_crash(self):
        self.path.write_text("{not json", encoding="utf-8")
        with mock.patch("litebrowser.config.data_dir", return_value=self.root):
            cfg = Config()
        self.assertEqual(cfg.get("ui_theme"), theme.DEFAULT_THEME)


if __name__ == "__main__":
    unittest.main()
