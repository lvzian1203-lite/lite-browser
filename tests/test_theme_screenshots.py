"""主题截图与 README 一致性测试（v1.7.8 / 第七批）。

守住的线：

1. README 里引用的每一张本地图片都必须**真实存在**（不能死链）；
2. 四套主题各有 main / settings / downloads / controls 四张真实截图；
3. 截图必须是**真 PNG**且尺寸合理（防止空文件或占位图）；
4. README 与 docs 中不得再出现已删除主题（Win7 / 8.1 / 10）的展示图；
5. `docs/screenshot-theme-*.png` 里不应残留旧主题文件。

运行：
    python -m pytest tests/test_theme_screenshots.py -v
"""

from __future__ import annotations

import os
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))

THEMES = ("xp", "win2000", "harmony", "cat")
SHOTS = ("main", "settings", "downloads", "controls")
DOCS = ROOT / "docs"
THEMES_DIR = DOCS / "themes"

#: 已删除主题对应的旧截图文件名
REMOVED_SHOTS = (
    "screenshot-theme-win7.png",
    "screenshot-theme-win81.png",
    "screenshot-theme-win10.png",
    "screenshot-theme-win98.png",
)


def _png_size(path: Path) -> tuple[int, int] | None:
    """读 PNG 头部拿宽高；不是合法 PNG 返回 None。"""
    try:
        with path.open("rb") as handle:
            head = handle.read(24)
    except OSError:
        return None
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


class ScreenshotExistenceTests(unittest.TestCase):
    def test_four_windows_for_each_theme(self):
        for theme_id in THEMES:
            for shot in SHOTS:
                path = THEMES_DIR / theme_id / f"{shot}.png"
                with self.subTest(theme=theme_id, shot=shot):
                    self.assertTrue(path.is_file(), f"缺少截图 {path.relative_to(ROOT)}")

    def test_screenshots_are_real_png_and_not_tiny(self):
        for theme_id in THEMES:
            for shot in SHOTS:
                path = THEMES_DIR / theme_id / f"{shot}.png"
                with self.subTest(theme=theme_id, shot=shot):
                    size = _png_size(path)
                    self.assertIsNotNone(size, f"{path.name} 不是合法 PNG")
                    width, height = size
                    self.assertGreaterEqual(width, 600, "截图宽度过小，可能是空图")
                    self.assertGreaterEqual(height, 400, "截图高度过小，可能是空图")
                    self.assertGreater(path.stat().st_size, 3000, "文件过小，疑似占位图")

    def test_main_screenshots_share_window_size(self):
        """四套主题的主窗口截图尺寸必须一致（统一窗口尺寸的要求）。"""
        sizes = {}
        for theme_id in THEMES:
            sizes[theme_id] = _png_size(THEMES_DIR / theme_id / "main.png")
        self.assertEqual(len(set(sizes.values())), 1,
                         f"主窗口截图尺寸不一致：{sizes}")


class ReadmeLinkTests(unittest.TestCase):
    def test_every_local_image_exists(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        missing = []
        for match in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", text):
            rel = match.group(1).strip()
            if rel.startswith(("http://", "https://", "#")):
                continue
            target = ROOT / rel.replace("/", os.sep)
            if not target.is_file():
                missing.append(rel)
        self.assertEqual(missing, [], "README 里存在失效图片引用：\n" + "\n".join(sorted(set(missing))))

    def test_readme_shows_all_four_themes(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for theme_id in THEMES:
            with self.subTest(theme=theme_id):
                self.assertIn(f"docs/themes/{theme_id}/main.png", text,
                              f"README 缺少 {theme_id} 主题的展示图")

    def test_readme_has_no_removed_theme_screenshots(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for name in REMOVED_SHOTS:
            with self.subTest(shot=name):
                self.assertNotIn(name, text, f"README 仍引用已删除主题的截图 {name}")

    def test_readme_has_no_win7_win81_win10_theme_claims(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        # 允许出现在「更新记录 / 变更说明」里，但不允许出现在主题展示区
        segment = text[: text.find("### 油猴脚本")] if "### 油猴脚本" in text else text
        for bad in ("Windows 7 (Aero)", "Windows 8.1", "Windows 10 |"):
            with self.subTest(claim=bad):
                self.assertNotIn(bad, segment, f"主题展示区仍有 {bad}")


class RemovedShotCleanupTests(unittest.TestCase):
    def test_removed_theme_screenshots_deleted(self):
        for name in REMOVED_SHOTS:
            with self.subTest(shot=name):
                self.assertFalse((DOCS / name).exists(), f"旧截图 {name} 应已删除")

    def test_dark_mode_screenshot_kept(self):
        """深色模式是仍支持的功能，截图应保留。"""
        self.assertTrue((DOCS / "screenshot-theme-dark.png").is_file())


if __name__ == "__main__":
    unittest.main()
