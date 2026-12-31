"""弹性测试（v1.7.7 / P1-10）：下载中断、页面崩溃、标签恢复。

这些场景的共同点是"出问题时不能把已有数据弄坏"，所以断言都盯着
**副作用**（文件是否被清理/保留、状态是否复位、是否只延迟加载），
而不是"有没有弹个提示"。

运行：
    python -m pytest tests/test_resilience.py -v
"""

from __future__ import annotations

import hashlib
import os
import socket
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

from litebrowser import updater  # noqa: E402
from litebrowser.engine import BrowserEngine  # noqa: E402
from litebrowser.updater import UpdateError  # noqa: E402

_app = QApplication.instance() or QApplication([])

_OK_URL = "https://github.com/lvzian1203-lite/lite-browser/releases/download/v1.7.7/x.exe"


# --------------------------------------------------------------------------- #
# 下载中断
# --------------------------------------------------------------------------- #
class _BrokenResponse:
    """读到一半抛异常，模拟连接被掐断。"""

    def __init__(self, data: bytes, error: Exception, chunk: int = 8):
        self._data = data
        self._error = error
        self._chunk = chunk
        self._pos = 0
        self.headers = {"Content-Length": str(len(data))}

    def read(self, size: int) -> bytes:
        if self._pos >= len(self._data):
            raise self._error
        chunk = self._data[self._pos:self._pos + self._chunk]
        self._pos += len(chunk)
        return chunk

    def close(self) -> None:
        pass


class DownloadInterruptTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def _run(self, response):
        with mock.patch.object(updater, "_open_stream", return_value=response):
            return updater.download_asset(_OK_URL, self.root / "pkg.exe", "0" * 64, signature_valid=True)

    def test_oserror_leaves_no_partial_file(self):
        with self.assertRaises(UpdateError):
            self._run(_BrokenResponse(b"x" * 64, OSError("connection reset")))
        self.assertFalse((self.root / "pkg.exe").exists())
        self.assertFalse((self.root / "pkg.exe.part").exists())

    def test_timeout_leaves_no_partial_file(self):
        with self.assertRaises(UpdateError):
            self._run(_BrokenResponse(b"y" * 64, socket.timeout("timed out")))
        self.assertFalse((self.root / "pkg.exe").exists())
        self.assertFalse((self.root / "pkg.exe.part").exists())

    def test_existing_file_survives_failed_download(self):
        """失败的下载不能破坏上一次成功下载的文件。"""
        existing = self.root / "pkg.exe"
        existing.write_bytes(b"old good build")
        before = existing.read_bytes()
        with self.assertRaises(UpdateError):
            self._run(_BrokenResponse(b"z" * 64, OSError("boom")))
        self.assertEqual(existing.read_bytes(), before, "旧文件被破坏了")

    def test_hash_mismatch_keeps_old_file(self):
        existing = self.root / "pkg.exe"
        existing.write_bytes(b"old good build")
        response = _BrokenResponse(b"new", OSError("never reached"))
        response._data = b"new payload"      # 完整读完再比对哈希
        with mock.patch.object(updater, "_open_stream", return_value=_WholeResponse(b"new payload")):
            with self.assertRaises(UpdateError):
                updater.download_asset(_OK_URL, existing, "0" * 64, signature_valid=True)
        self.assertEqual(existing.read_bytes(), b"old good build")

    def test_success_overwrites_atomically(self):
        existing = self.root / "pkg.exe"
        existing.write_bytes(b"old")
        data = b"new payload"
        digest = hashlib.sha256(data).hexdigest()
        with mock.patch.object(updater, "_open_stream", return_value=_WholeResponse(data)):
            updater.download_asset(_OK_URL, existing, digest, signature_valid=True)
        self.assertEqual(existing.read_bytes(), data)


class _WholeResponse:
    def __init__(self, data: bytes):
        self._data = data
        self.headers = {"Content-Length": str(len(data))}

    def read(self, size: int) -> bytes:
        data, self._data = self._data, b""
        return data

    def close(self) -> None:
        pass


# --------------------------------------------------------------------------- #
# 页面/渲染进程崩溃
# --------------------------------------------------------------------------- #
class _CrashArgs:
    def __init__(self, kind: int):
        self.ProcessFailedKind = kind


class ProcessCrashTests(unittest.TestCase):
    def setUp(self):
        from litebrowser.wv2engine import WebView2Engine

        self.engine = WebView2Engine()
        self.status: list[str] = []
        self.finished: list[bool] = []
        self.engine.status_message.connect(self.status.append)
        self.engine.load_finished.connect(self.finished.append)

    def tearDown(self):
        self.engine.deleteLater()

    def test_crash_reports_and_finishes(self):
        self.engine._on_process_failed(None, _CrashArgs(2))
        self.assertTrue(self.status, "崩溃必须给出状态提示")
        self.assertEqual(self.finished, [False], "崩溃应当以失败收尾，而不是一直转圈")

    def test_missing_kind_does_not_raise(self):
        class _Bare:
            pass

        self.engine._on_process_failed(None, _Bare())
        self.assertEqual(self.finished, [False])

    def test_crash_does_not_clear_document_origin(self):
        """崩溃不该伪造"同源"状态：origin 保持原样，恢复后仍按新文档重算。"""
        self.engine._url = "https://a.example/"
        self.engine._on_content_loading(None, None)
        before = self.engine._document_origin
        self.engine._on_process_failed(None, _CrashArgs(1))
        self.assertEqual(self.engine._document_origin, before)


# --------------------------------------------------------------------------- #
# 标签恢复
# --------------------------------------------------------------------------- #
class _FakeTabs:
    def __init__(self, engines):
        self._engines = list(engines)
        self.labels: dict[int, str] = {}

    def count(self) -> int:
        return len(self._engines)

    def widget(self, index: int):
        return self._engines[index] if 0 <= index < len(self._engines) else None

    def indexOf(self, widget) -> int:
        try:
            return self._engines.index(widget)
        except ValueError:
            return -1

    def setTabText(self, index: int, text: str) -> None:
        self.labels[index] = text


class _FakeConfig:
    def __init__(self, data=None):
        self._data = dict(data or {})
        self.saved: dict = {}

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value, save=True):  # noqa: A003
        self._data[key] = value
        self.saved[key] = value


def _fake_engine(url: str):
    from unittest.mock import MagicMock

    engine = MagicMock(spec=BrowserEngine)
    engine.current_url.return_value = url
    engine._pending_url = ""
    return engine


class SessionRestoreTests(unittest.TestCase):
    def test_session_tabs_filters_blank(self):
        from litebrowser.browser import MainWindow

        engines = [
            _fake_engine("https://a.example/"),
            _fake_engine("about:blank"),
            _fake_engine(""),
            _fake_engine("https://b.example/"),
        ]
        fake = mock.MagicMock()
        fake.tabs = _FakeTabs(engines)
        urls = MainWindow._session_tabs(fake)
        self.assertEqual(urls, ["https://a.example/", "https://b.example/"])

    def test_save_session_skipped_when_disabled(self):
        from litebrowser.browser import MainWindow

        fake = mock.MagicMock()
        fake.config = _FakeConfig({"restore_session": False})
        fake._session_tabs = lambda: ["https://a.example/"]
        MainWindow._save_session(fake)
        self.assertEqual(fake.config.saved, {}, "关闭会话恢复时不应写入 session_tabs")

    def test_save_session_writes_when_enabled(self):
        from litebrowser.browser import MainWindow

        fake = mock.MagicMock()
        fake.config = _FakeConfig({"restore_session": True})
        fake._session_tabs = lambda: ["https://a.example/", "https://b.example/"]
        MainWindow._save_session(fake)
        self.assertEqual(
            fake.config.saved["session_tabs"], ["https://a.example/", "https://b.example/"]
        )

    def test_open_startup_page_restores_lazily(self):
        from litebrowser.browser import MainWindow

        saved = ["https://a.example/", "https://b.example/", "https://c.example/"]
        fake = mock.MagicMock()
        fake.initial_url = ""
        fake.config = _FakeConfig({"restore_session": True, "session_tabs": saved})
        fake.tabs = _FakeTabs([])
        created: list[tuple[str, bool]] = []

        def new_tab(url, switch=True, autoload=True):
            created.append((url, autoload))
            engine = _fake_engine(url)
            fake.tabs._engines.append(engine)      # 真实实现里 new_tab 会 addTab
            return engine

        fake.new_tab.side_effect = new_tab
        MainWindow._open_startup_page(fake)

        self.assertEqual(created[0], ("https://a.example/", True), "首个标签页立即加载")
        self.assertEqual(
            [item for item in created[1:]],
            [("https://b.example/", False), ("https://c.example/", False)],
            "其余标签页必须延迟加载",
        )
        engines = fake.tabs._engines
        # 第一个标签页已在加载，不应有 pending_url；其余两个记下待加载地址
        self.assertEqual(engines[0]._pending_url, "")
        self.assertEqual(
            [engine._pending_url for engine in engines[1:]], saved[1:]
        )

    def test_open_startup_page_without_session_uses_startup_url(self):
        from litebrowser.browser import MainWindow

        fake = mock.MagicMock()
        fake.initial_url = ""
        fake.config = _FakeConfig({"restore_session": False})
        fake._startup_url = lambda: "https://home.example/"
        MainWindow._open_startup_page(fake)
        fake.new_tab.assert_called_once_with("https://home.example/")


if __name__ == "__main__":
    unittest.main()
