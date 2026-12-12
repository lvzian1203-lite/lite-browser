"""Flash 插件声明的真实性与一致性测试（v1.7.8 / 第六批）。

任务要求：Flash 说明书必须准确反映实际能力，不能夸大。
本测试从**四个方面**守住这条线：

1. 关键位置必须出现"兼容性有限 / 不保证可用"类的诚实表述；
2. 全仓不得出现"完全支持 / 兼容性良好 / 可以正常运行 Flash 游戏"这类承诺；
3. README、帮助系统、设置窗口三处说法必须一致（都带限制说明）；
4. Ruffle 的第三方许可证声明必须仍然存在（不得因改文案而丢失）。

运行：
    python -m pytest tests/test_flash_disclosure.py -v
"""

from __future__ import annotations

import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

#: 必须出现的诚实表述（任意一条命中即算达标）
HONEST_MARKERS = (
    "极小概率",
    "不保证",
    "兼容性有限",
    "有限支持",
    "不能视为完整",
    "a very small fraction",
    "not guarantee",
    "limited degree",
    "limited compatibility",
)

#: 禁止出现的夸大表述
FORBIDDEN = (
    "完整支持 Flash",
    "完全支持 Flash",
    "兼容性良好",
    "可以正常运行 Flash 游戏",
    "Flash 游戏可以正常玩",
    "small fraction of cases are supported",
    "fully supports Flash",
    "full Flash support",
    "works perfectly",
)

#: 检查范围：文档 + 界面文案
#: 当前文档（必须完全干净）
DOC_FILES = ("README.md",)
#: 历史记录（允许保留原文，但必须有勘误标注）
HISTORY_FILES = ("CHANGELOG.md",)
UI_FILES = ("litebrowser/help.py", "litebrowser/dialogs.py", "litebrowser/browser.py")


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8", errors="replace")


class HonestDisclosureTests(unittest.TestCase):
    def test_readme_states_limited_compatibility(self):
        text = _read("README.md")
        self.assertTrue(
            any(marker in text for marker in HONEST_MARKERS),
            "README 必须说明 Flash 兼容性有限/不保证可用",
        )

    def test_help_topic_states_limited_compatibility(self):
        text = _read("litebrowser/help.py")
        segment = text[text.find('"flash"') : text.find('"adblock"')]
        self.assertTrue(segment, "找不到 flash 帮助主题")
        self.assertTrue(
            any(marker in segment for marker in HONEST_MARKERS),
            "帮助页的 Flash 主题必须说明兼容性有限",
        )

    def test_settings_dialog_states_limited_compatibility(self):
        text = _read("litebrowser/dialogs.py")
        self.assertIn("极小概率", text, "设置页 Flash 说明必须写明实测结果")
        self.assertIn("不保证", text, "设置页必须写明不保证可用")

    def test_three_places_are_consistent(self):
        """README / 帮助 / 设置页三处都必须带限制说明，不能只有一处改。"""
        places = {
            "README.md": _read("README.md"),
            "help.py": _read("litebrowser/help.py"),
            "dialogs.py": _read("litebrowser/dialogs.py"),
        }
        for name, text in places.items():
            with self.subTest(place=name):
                self.assertTrue(
                    any(marker in text for marker in HONEST_MARKERS),
                    f"{name} 缺少 Flash 兼容性限制说明",
                )


class ForbiddenClaimTests(unittest.TestCase):
    def test_no_overstated_claims_in_docs(self):
        for rel in DOC_FILES:
            text = _read(rel)
            for bad in FORBIDDEN:
                with self.subTest(file=rel, claim=bad):
                    self.assertNotIn(bad, text, f"{rel} 不应出现「{bad}」这类承诺")

    def test_no_overstated_claims_in_ui(self):
        for rel in UI_FILES:
            text = _read(rel)
            for bad in FORBIDDEN:
                with self.subTest(file=rel, claim=bad):
                    self.assertNotIn(bad, text, f"{rel} 不应出现「{bad}」这类承诺")

    def test_no_promotional_phrasing_about_games(self):
        """检查历史文案里出现过的"可玩/游玩"式宣传。

        带「勘误」标注的行是在**纠错**（引用旧说法并否定它），不算宣传，跳过。
        """
        patterns = (
            r"Flash 小游戏[^\n]{0,12}(可玩|游玩)",
            r"小游戏[^\n]{0,10}实测可玩",
            r"were tested and are playable",
        )
        for rel in DOC_FILES + UI_FILES:
            with self.subTest(file=rel):
                offenders = []
                for lineno, line in enumerate(_read(rel).splitlines(), 1):
                    if "勘误" in line:
                        continue
                    if any(re.search(pattern, line) for pattern in patterns):
                        offenders.append(f"{lineno}: {line.strip()[:90]}")
                self.assertEqual(offenders, [], f"{rel} 仍存在夸大宣传：\n" + "\n".join(offenders))


class HistoryErratumTests(unittest.TestCase):
    """CHANGELOG 保留历史原文，但必须带勘误说明。"""

    def test_changelog_has_erratum(self):
        text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8", errors="replace")
        self.assertIn("勘误（v1.7.8）", text, "CHANGELOG 中关于 Flash 可玩性的旧表述必须加勘误")

    def test_erratum_states_the_truth(self):
        text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8", errors="replace")
        idx = text.find("勘误（v1.7.8）")
        self.assertGreater(idx, -1)
        segment = text[idx : idx + 400]
        self.assertIn("极小概率", segment)
        self.assertIn("不保证", segment)


class LicencePreservationTests(unittest.TestCase):
    def test_ruffle_licence_files_present(self):
        base = ROOT / "lib" / "ruffle"
        self.assertTrue(base.is_dir(), "lib/ruffle 目录必须存在")
        names = {item.name.upper() for item in base.iterdir()}
        self.assertTrue(
            any("LICENSE" in name for name in names),
            f"lib/ruffle 下必须保留许可证文件，实际: {sorted(names)}",
        )

    def test_readme_keeps_third_party_notice(self):
        text = _read("README.md")
        self.assertIn("Ruffle", text)
        self.assertTrue(
            "MIT" in text and "Apache" in text,
            "README 必须保留 Ruffle 的 MIT / Apache-2.0 许可声明",
        )


class WordingDetailTests(unittest.TestCase):
    def test_settings_label_mentions_limited_support(self):
        text = _read("litebrowser/dialogs.py")
        self.assertIn("有限支持", text, "设置页复选框文案应提示「有限支持」")

    def test_menu_tooltip_mentions_limit(self):
        text = _read("litebrowser/browser.py")
        self.assertIn("兼容性有限", text, "菜单提示应说明兼容性有限")

    def test_help_title_drops_ad_free_claim(self):
        """标题从「Flash 小游戏（无广告）」改为「Flash 兼容（Ruffle）」，避免暗示可玩。"""
        text = _read("litebrowser/help.py")
        self.assertIn('tr("Flash 兼容（Ruffle）")', text)
        self.assertNotIn('tr("Flash 小游戏（无广告）")', text)


if __name__ == "__main__":
    unittest.main()
