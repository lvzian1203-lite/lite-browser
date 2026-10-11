"""两个用户反馈问题的回归测试（v1.7.4 附带修复）。

1. **主页黑屏**：WebView2 的空白文档（about:blank、「使用空白页」启动、
   首帧之前的加载空窗）默认渲染为纯黑——实测页面区域 RGB (18,18,18)。
   修法：显式设置 DefaultBackgroundColor，并在引擎就绪 / DOM 加载后
   注入一层白色底；且**只在 html 与 body 都没有背景时**才注入，
   否则会把真实网站自己的背景色顶掉（实测演示页 #F7F9FC 会变纯白）。

2. **创建桌面快捷方式.bat 不能运行**：仓库里的 .bat 是 LF 行尾，
   而 cmd.exe 需要 CRLF——实测 `%EXE%` 展开为空、
   命令行碎片被当成命令执行（'E' is not recognized ...）。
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


class BlankPageBackgroundTests(unittest.TestCase):
    """空白页必须有白色底，且不得覆盖真实网页的背景。"""

    @classmethod
    def setUpClass(cls) -> None:
        cls.source = (ROOT / "litebrowser" / "wv2engine.py").read_text(encoding="utf-8")

    def test_injects_white_background_for_blank_documents(self) -> None:
        self.assertIn("_BLANK_BACKGROUND_JS", self.source)
        self.assertIn("#FFFFFF", self.source)

    def test_only_fills_transparent_backgrounds(self) -> None:
        """必须在"两边都透明"时才补白，否则会顶掉网站自己的背景色。"""
        self.assertIn("function transparent(", self.source)
        self.assertIn("if(!transparent(h)){return;}", self.source)
        self.assertIn("if(!transparent(b)){return;}", self.source)
        self.assertIn("rgba(0, 0, 0, 0)", self.source)

    def test_injection_is_wired_to_ready_and_dom_loaded(self) -> None:
        self.assertIn("def ensure_page_background", self.source)
        # 引擎就绪时补一次
        self.assertRegex(self.source, r"self\.set_state\(EngineState\.READY\)[\s\S]{0,200}ensure_page_background\(\)")
        # DOM 加载后补一次（about:blank 不执行文档创建期注入的脚本，必须主动补）
        self.assertRegex(self.source, r"def _on_dom_loaded[\s\S]{0,300}ensure_page_background\(\)")

    def test_sets_default_background_color_with_assembly_reference(self) -> None:
        """设 DefaultBackgroundColor 前必须先 AddReference("System.Drawing")。

        少这一步 import 会抛 ModuleNotFoundError 并被 except 吞掉，
        表现为"设了背景色却没效果"——上一版就是这样白改的。
        """
        self.assertIn('clr.AddReference("System.Drawing")', self.source)
        self.assertIn("DefaultBackgroundColor", self.source)
        index_ref = self.source.index('clr.AddReference("System.Drawing")')
        index_use = self.source.index("controller.DefaultBackgroundColor")
        self.assertLess(index_ref, index_use, "必须先在前面加载程序集")


class BatchFileLineEndingTests(unittest.TestCase):
    """.bat 必须是 CRLF 行尾，否则 cmd.exe 会拆碎 if(...) 块与变量展开。"""

    def test_all_batch_files_use_crlf(self) -> None:
        bats = sorted(ROOT.glob("*.bat"))
        self.assertTrue(bats, "仓库里应当有 .bat 脚本")
        for path in bats:
            with self.subTest(bat=path.name):
                data = path.read_bytes()
                lone_lf = data.count(b"\n") - data.count(b"\r\n")
                self.assertEqual(lone_lf, 0, f"{path.name} 含 {lone_lf} 个单独的 LF 行尾")
                self.assertGreater(data.count(b"\r\n"), 0)

    def test_shortcut_script_passes_ascii_to_powershell(self) -> None:
        """创建快捷方式脚本只允许把 ASCII 传给 PowerShell。

        中文经 cmd → PowerShell 传递时编码容易被误解，
        表现为快捷方式属性为空（实测 $s.TargetPath=''）。
        """
        path = ROOT / "创建桌面快捷方式.bat"
        self.assertTrue(path.exists(), "缺少「创建桌面快捷方式.bat」")
        text = path.read_bytes().decode("utf-8")
        powershell_lines = [
            line for line in text.splitlines() if "powershell" in line or line.strip().startswith('"$')
        ]
        self.assertTrue(powershell_lines, "应当能找到 PowerShell 命令行")
        for line in powershell_lines:
            with self.subTest(line=line[:40]):
                non_ascii = [ch for ch in line if ord(ch) > 127]
                self.assertEqual(non_ascii, [], f"PowerShell 参数里不应出现非 ASCII：{non_ascii}")

    def test_shortcut_script_uses_env_vars(self) -> None:
        """路径通过环境变量传给 PowerShell，避免引号与中文路径被拆。"""
        text = (ROOT / "创建桌面快捷方式.bat").read_bytes().decode("utf-8")
        self.assertIn("$env:EXE", text)
        self.assertIn("$env:EXEDIR", text)
        self.assertIn("$env:LNK", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
