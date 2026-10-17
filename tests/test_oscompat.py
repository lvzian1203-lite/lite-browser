"""Windows 版本识别与兼容性判定测试（v1.7.5 需求 2）。

这里测的是**纯函数**：版本号解析与支持等级判定。
真实旧系统（Win7/8.1/XP）上的行为不靠这些单测证明，而由：
* 安装程序（C# / .NET，Win7 起可运行）在解包前拦截；
* 便携版附带的 `检查系统版本.bat`（只用 cmd 内建命令，XP 起可运行）提示；
两者分别有静态检查用例，见文件末。
"""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))

from litebrowser import oscompat  # noqa: E402


class ParseVersionTests(unittest.TestCase):
    def test_windows_7(self) -> None:
        version = oscompat.parse_version("6.1.7601")
        self.assertEqual(version.os_id, "7")
        self.assertEqual(version.display_name, "Windows 7")
        self.assertTrue(version.is_legacy)

    def test_windows_8_and_81(self) -> None:
        self.assertEqual(oscompat.parse_version("6.2.9200").os_id, "8")
        self.assertEqual(oscompat.parse_version("6.3.9600").os_id, "8.1")

    def test_windows_10_and_11(self) -> None:
        self.assertEqual(oscompat.parse_version("10.0.19045").os_id, "10")
        # Win11 内核号也是 10.0，靠 build ≥ 22000 区分
        self.assertEqual(oscompat.parse_version("10.0.22631").os_id, "11")
        self.assertEqual(oscompat.parse_version("10.0.26300").os_id, "11")

    def test_xp_and_vista(self) -> None:
        self.assertEqual(oscompat.parse_version("5.1.2600").os_id, "xp")
        self.assertEqual(oscompat.parse_version("5.2.3790").os_id, "xp64")
        self.assertEqual(oscompat.parse_version("6.0.6002").os_id, "vista")

    def test_garbage_is_unknown(self) -> None:
        for text in ("", "garbage", "abc.def", None):
            with self.subTest(text=text):
                self.assertEqual(oscompat.parse_version(text).os_id, "unknown")

    def test_extra_suffix_ignored(self) -> None:
        version = oscompat.parse_version("10.0.19045.3803")
        self.assertEqual(version.major, 10)
        self.assertEqual(version.build, 19045)


class SupportLevelTests(unittest.TestCase):
    def test_full_support(self) -> None:
        for text in ("10.0.19045", "10.0.22631"):
            with self.subTest(text=text):
                self.assertEqual(
                    oscompat.parse_version(text).support_level(), oscompat.LEVEL_FULL
                )

    def test_limited_for_7_and_81(self) -> None:
        for text in ("6.1.7601", "6.2.9200", "6.3.9600"):
            with self.subTest(text=text):
                self.assertEqual(
                    oscompat.parse_version(text).support_level(), oscompat.LEVEL_LIMITED
                )

    def test_unsupported_for_xp_and_vista(self) -> None:
        for text in ("5.1.2600", "5.2.3790", "6.0.6002", "garbage"):
            with self.subTest(text=text):
                self.assertEqual(
                    oscompat.parse_version(text).support_level(),
                    oscompat.LEVEL_UNSUPPORTED,
                )


class MessageTests(unittest.TestCase):
    def test_requirement_mentions_win10(self) -> None:
        text = oscompat.requirement_text()
        self.assertIn("Windows 10", text)
        self.assertIn("Qt 6", text)

    def test_advice_is_honest_about_xp(self) -> None:
        text = oscompat.legacy_advice()
        self.assertIn("Qt 5.15", text)
        self.assertIn("Python 3.8", text)
        self.assertIn("XP", text)

    def test_describe_contains_level(self) -> None:
        text = oscompat.describe()
        self.assertTrue(any(word in text for word in ("完整支持", "功能受限", "无法运行")))

    def test_current_machine_matches_platform(self) -> None:
        """当前机器（Win11）应判为完整支持。"""
        version = oscompat.current()
        if sys.platform == "win32":
            self.assertIn(version.os_id, {"10", "11"})
            self.assertEqual(version.support_level(), oscompat.LEVEL_FULL)
            self.assertIsNone(oscompat.startup_warning())
        else:
            self.assertEqual(version.support_level(), oscompat.LEVEL_UNSUPPORTED)


class LegacyGuardWiringTests(unittest.TestCase):
    """旧系统的拦截必须放在"跑得出提示"的位置。"""

    def test_installer_checks_os_before_extracting(self) -> None:
        source = (ROOT / "tools" / "installer" / "installer.cs").read_text(encoding="utf-8")
        self.assertIn("CheckWindowsVersion", source)
        self.assertIn("RtlGetVersion", source)   # Environment.OSVersion 会误报 6.2
        # 必须在 Main 的第一行就检查，且在解包之前
        main_index = source.index("static void Main(string[] args)")
        check_index = source.index("if (!CheckWindowsVersion())", main_index)
        extract_index = source.index("Installer.Extract(dir)", check_index)
        self.assertLess(check_index, extract_index, "系统检查必须在解包之前")

    def test_portable_script_exists_and_is_crlf(self) -> None:
        path = ROOT / "tools" / "portable-check" / "检查系统版本.bat"
        self.assertTrue(path.exists(), "缺少便携版系统检查脚本")
        data = path.read_bytes()
        self.assertGreater(data.count(b"\r\n"), 0)
        self.assertEqual(data.count(b"\n") - data.count(b"\r\n"), 0, "必须是 CRLF 行尾")
        text = data.decode("utf-8")
        self.assertIn("10.0", text)     # 判定依据
        self.assertIn("XP", text)
        # 只用 cmd 内建命令：不能依赖 powershell（XP 没有）
        self.assertNotIn("powershell", text.lower())

    def test_env_report_includes_os_line(self) -> None:
        source = (ROOT / "litebrowser" / "main.py").read_text(encoding="utf-8")
        self.assertIn("oscompat.describe()", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
