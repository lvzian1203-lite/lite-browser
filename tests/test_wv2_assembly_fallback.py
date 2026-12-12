"""WebView2 程序集加载回退的单元测试（v1.7.8 / 第八批）。

背景：从 GitHub 下载的 zip 解压出来的 ``Microsoft.Web.WebView2.Core.dll``
可能被 .NET Framework 判定为“来自网络位置”，``Assembly.LoadFrom`` 会抛
``HRESULT 0x80131515``。v1.7.8 增加了兜底：把整套运行库复制到程序数据目录，
用本地副本重试。

本测试**不依赖真实的 .NET 运行时**：用一个假的 ``clr`` 对象模拟
“第一次抛异常、第二次成功”，验证：

1. 首次失败后确实会复制文件；
2. 复制的目标在程序数据目录下；
3. 第二次用的是**副本路径**；
4. 两次都失败时抛出清晰的异常，而不是静默返回。

运行：
    python -m pytest tests/test_wv2_assembly_fallback.py -v
"""

from __future__ import annotations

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

from litebrowser import wv2engine  # noqa: E402

_app = QApplication.instance() or QApplication([])

DLL_NAME = "Microsoft.Web.WebView2.Core.dll"


class FakeClr:
    """记录每次 AddReference 的路径，并可以按顺序制造失败。"""

    def __init__(self, failures: int = 1):
        self.calls: list[str] = []
        self.failures = failures

    def AddReference(self, path):  # noqa: N802 - 故意模仿 .NET 的命名
        self.calls.append(str(path))
        if len(self.calls) <= self.failures:
            raise OSError("HRESULT:0x80131515 尝试从一个网络位置加载程序集")
        return True


class AssemblyFallbackTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.vendor = self.root / "vendor"
        self.vendor.mkdir()
        (self.vendor / DLL_NAME).write_bytes(b"FAKE-DLL-CONTENT")
        (self.vendor / "WebView2Loader.dll").write_bytes(b"FAKE-LOADER")
        self.data = self.root / "data"
        self.data.mkdir()
        self._patch = mock.patch.object(wv2engine, "data_dir", return_value=self.data)
        self._patch.start()

    def tearDown(self):
        self._patch.stop()
        self._tmp.cleanup()

    def test_falls_back_to_local_copy(self):
        clr = FakeClr(failures=1)
        wv2engine._add_assembly_reference(clr, self.vendor, DLL_NAME)  # noqa: SLF001

        self.assertEqual(len(clr.calls), 2, "应当尝试两次：原路径 + 本地副本")
        self.assertTrue(clr.calls[0].endswith(DLL_NAME))
        self.assertIn("wv2_runtime", clr.calls[1], "第二次必须指向数据目录里的副本")

    def test_copy_lands_in_data_dir(self):
        clr = FakeClr(failures=1)
        wv2engine._add_assembly_reference(clr, self.vendor, DLL_NAME)  # noqa: SLF001

        cache = self.data / "wv2_runtime"
        self.assertTrue(cache.is_dir(), "应当创建 wv2_runtime 目录")
        self.assertTrue((cache / DLL_NAME).is_file(), "主程序集应当被复制")
        self.assertTrue((cache / "WebView2Loader.dll").is_file(), "同目录的加载器也要一起复制")
        self.assertEqual((cache / DLL_NAME).read_bytes(), b"FAKE-DLL-CONTENT",
                         "复制必须是原样字节")

    def test_success_first_time_does_not_copy(self):
        clr = FakeClr(failures=0)
        wv2engine._add_assembly_reference(clr, self.vendor, DLL_NAME)  # noqa: SLF001

        self.assertEqual(len(clr.calls), 1, "首次成功就不该重试")
        self.assertFalse((self.data / "wv2_runtime").exists(), "不应产生多余副本")

    def test_raises_when_both_fail(self):
        clr = FakeClr(failures=99)
        with self.assertRaises(OSError):
            wv2engine._add_assembly_reference(clr, self.vendor, DLL_NAME)  # noqa: SLF001
        self.assertEqual(len(clr.calls), 2, "失败也应当尝试过副本")

    def test_copy_failure_raises_runtime_error(self):
        clr = FakeClr(failures=99)
        with mock.patch("shutil.copy2", side_effect=OSError("disk full")):
            with self.assertRaises(RuntimeError) as ctx:
                wv2engine._add_assembly_reference(clr, self.vendor, DLL_NAME)  # noqa: SLF001
        self.assertIn("复制", str(ctx.exception))


class StripMotwTests(unittest.TestCase):
    def test_rewrites_file_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            target = folder / "a.dll"
            target.write_bytes(b"PAYLOAD")
            wv2engine._strip_motw(folder)  # noqa: SLF001
            self.assertEqual(target.read_bytes(), b"PAYLOAD", "重写不能改变内容")

    def test_survives_readonly_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            target = folder / "b.dll"
            target.write_bytes(b"X")
            os.chmod(target, 0o444)
            try:
                wv2engine._strip_motw(folder)  # noqa: SLF001 - 只要求不抛异常
            finally:
                os.chmod(target, 0o644)


if __name__ == "__main__":
    unittest.main()
