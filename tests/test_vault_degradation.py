"""DataVault 明文降级与数据保护测试（v1.7.7 / P0-C）。

对应这次修的三条路径：

1. **DPAPI 失败不再静默明文降级** —— 默认进 ``MODE_PLAIN_PENDING``，不写盘；
   用户确认后才由 :meth:`DataVault.accept_plain_fallback` 落盘；
2. **写失败要能被感知** —— :meth:`DataVault.write_text` 返回布尔值，不再静默 return；
3. **读失败的数据文件绝不被覆盖** —— 解密/编码失败会被记入
   ``unreadable_files``，后续写入直接拒绝，避免"读空 → 存空"造成数据丢失。

运行：
    python -m pytest tests/test_vault_degradation.py -v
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

from litebrowser import crypto as crypto_mod  # noqa: E402
from litebrowser.crypto import (  # noqa: E402
    MODE_DPAPI,
    MODE_PLAIN,
    MODE_PLAIN_PENDING,
    READ_CORRUPT,
    READ_LOCKED,
    READ_MISSING,
    READ_OK,
    DataVault,
    VaultError,
)

HAVE_CRYPTO = crypto_mod.CRYPTO_AVAILABLE


def _fail_dpapi(*_args, **_kwargs):
    raise VaultError("模拟 DPAPI 失败")


@unittest.skipUnless(HAVE_CRYPTO, "cryptography 不可用，跳过保险库测试")
class PlainDegradationTests(unittest.TestCase):
    """DPAPI 失败时的降级路径。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_default_does_not_write_key_file(self):
        vault = DataVault(self.root)
        with mock.patch.object(crypto_mod, "dpapi_protect", side_effect=_fail_dpapi):
            ok = vault.initialize()          # 默认 allow_plain=False
        self.assertFalse(ok)
        self.assertTrue(vault.pending_plain_confirmation)
        self.assertEqual(vault.mode, MODE_PLAIN_PENDING)
        # 关键：主密钥没有被写到磁盘上
        self.assertFalse(vault.key_path.exists())
        self.assertIn("DPAPI", vault.degradation_reason)

    def test_pending_still_has_usable_in_memory_key(self):
        vault = DataVault(self.root)
        with mock.patch.object(crypto_mod, "dpapi_protect", side_effect=_fail_dpapi):
            vault.initialize()
        self.assertTrue(vault.enabled)       # 内存里可用
        self.assertIsNotNone(vault._key)     # noqa: SLF001 - 内部状态，测试直接断言
        blob = vault.encrypt(b"hello")
        self.assertEqual(vault.decrypt(blob), b"hello")

    def test_pending_refuses_write(self):
        vault = DataVault(self.root)
        with mock.patch.object(crypto_mod, "dpapi_protect", side_effect=_fail_dpapi):
            vault.initialize()
        target = self.root / "data" / "bookmarks.dat"
        ok = vault.write_text('{"a":1}', target)
        self.assertFalse(ok)
        self.assertFalse(target.exists(), "等待确认期间不应产生任何数据文件")

    def test_accept_plain_fallback_writes_key(self):
        vault = DataVault(self.root)
        with mock.patch.object(crypto_mod, "dpapi_protect", side_effect=_fail_dpapi):
            vault.initialize()
        self.assertTrue(vault.accept_plain_fallback())
        self.assertEqual(vault.mode, MODE_PLAIN)
        self.assertTrue(vault.key_path.exists())
        payload = json.loads(vault.key_path.read_text(encoding="utf-8"))
        self.assertEqual(payload["mode"], MODE_PLAIN)

    def test_accept_plain_fallback_only_in_pending_state(self):
        vault = DataVault(self.root)
        vault.initialize(allow_plain=True)      # 正常状态
        self.assertFalse(vault.accept_plain_fallback())

    def test_allow_plain_true_keeps_old_behaviour(self):
        vault = DataVault(self.root)
        with mock.patch.object(crypto_mod, "dpapi_protect", side_effect=_fail_dpapi):
            ok = vault.initialize(allow_plain=True)
        self.assertTrue(ok)
        self.assertEqual(vault.mode, MODE_PLAIN)
        self.assertTrue(vault.key_path.exists())

    def test_describe_mentions_pending(self):
        vault = DataVault(self.root)
        with mock.patch.object(crypto_mod, "dpapi_protect", side_effect=_fail_dpapi):
            vault.initialize()
        self.assertIn("等待确认", vault.describe())

    def test_describe_mentions_degraded_plain(self):
        vault = DataVault(self.root)
        with mock.patch.object(crypto_mod, "dpapi_protect", side_effect=_fail_dpapi):
            vault.initialize(allow_plain=True)
        self.assertIn("DPAPI 不可用", vault.describe())


@unittest.skipUnless(HAVE_CRYPTO, "cryptography 不可用，跳过保险库测试")
class ReadStatusTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.vault = DataVault(self.root)
        self.assertTrue(self.vault.initialize(allow_plain=True))
        self.blob = self.root / "data" / "thing.dat"

    def tearDown(self):
        self._tmp.cleanup()

    def test_missing(self):
        text, status = self.vault.read_text_ex(self.blob)
        self.assertIsNone(text)
        self.assertEqual(status, READ_MISSING)

    def test_ok_encrypted(self):
        self.assertTrue(self.vault.write_text('{"k":1}', self.blob))
        text, status = self.vault.read_text_ex(self.blob)
        self.assertEqual(status, READ_OK)
        self.assertEqual(json.loads(text), {"k": 1})

    def test_ok_legacy_plaintext(self):
        """旧版本留下的明文 JSON 仍能读（迁移路径）。"""
        self.blob.parent.mkdir(parents=True, exist_ok=True)
        self.blob.write_text('{"legacy":true}', encoding="utf-8")
        text, status = self.vault.read_text_ex(self.blob)
        self.assertEqual(status, READ_OK)
        self.assertEqual(json.loads(text), {"legacy": True})

    def test_locked_when_key_present_but_not_unlocked(self):
        self.assertTrue(self.vault.write_text('{"k":1}', self.blob))
        fresh = DataVault(self.root)          # 同一目录，未 initialize
        text, status = fresh.read_text_ex(self.blob)
        self.assertIsNone(text)
        self.assertEqual(status, READ_LOCKED)

    def test_corrupt_marks_file_and_blocks_overwrite(self):
        """核心数据保护：解密失败后绝不能被空数据覆盖。"""
        self.assertTrue(self.vault.write_text('{"k":1}', self.blob))
        original = self.blob.read_bytes()

        # 换一个密钥来读 → 解密失败
        other_root = self.root / "other"
        other = DataVault(other_root)
        other.initialize(allow_plain=True)
        text, status = other.read_text_ex(self.blob)
        self.assertIsNone(text)
        self.assertEqual(status, READ_CORRUPT)
        self.assertIn(str(self.blob), other.unreadable_files)

        # 尝试写回 → 必须被拒绝，且文件内容不变
        ok = other.write_text("[]", self.blob)
        self.assertFalse(ok)
        self.assertEqual(self.blob.read_bytes(), original, "原始数据被覆盖了")

    def test_write_reports_failure_on_os_error(self):
        target = self.root / "nodir" / "x.dat"
        # 让 mkdir 失败：把 nodir 做成同名文件
        target.parent.write_text("block", encoding="utf-8")
        ok = self.vault.write_text("[]", target)
        self.assertFalse(ok)


@unittest.skipUnless(HAVE_CRYPTO, "cryptography 不可用，跳过保险库测试")
class CompatibilityTests(unittest.TestCase):
    """旧版本数据与密钥文件的兼容性。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_reopen_existing_vault(self):
        v1 = DataVault(self.root)
        self.assertTrue(v1.initialize(allow_plain=True))
        self.assertTrue(v1.write_text('{"x":1}', self.root / "a.dat"))

        v2 = DataVault(self.root)
        self.assertTrue(v2.initialize(allow_plain=True))
        text, status = v2.read_text_ex(self.root / "a.dat")
        self.assertEqual(status, READ_OK)
        self.assertEqual(json.loads(text), {"x": 1})

    def test_password_mode_roundtrip(self):
        v1 = DataVault(self.root)
        self.assertTrue(v1.initialize(allow_plain=True))
        v1.set_password("correct horse")
        self.assertTrue(v1.write_text('{"p":1}', self.root / "p.dat"))

        v2 = DataVault(self.root)
        self.assertFalse(v2.initialize(allow_plain=True))   # 口令模式不自动解锁
        self.assertTrue(v2.locked)
        self.assertTrue(v2.unlock("correct horse"))
        text, status = v2.read_text_ex(self.root / "p.dat")
        self.assertEqual(status, READ_OK)
        self.assertEqual(json.loads(text), {"p": 1})

    def test_wrong_password_does_not_destroy_data(self):
        v1 = DataVault(self.root)
        self.assertTrue(v1.initialize(allow_plain=True))
        v1.set_password("right")
        self.assertTrue(v1.write_text('{"keep":1}', self.root / "k.dat"))
        before = (self.root / "k.dat").read_bytes()

        v2 = DataVault(self.root)
        v2.initialize(allow_plain=True)
        self.assertFalse(v2.unlock("wrong"))
        # 解不开 → 状态 locked，且不写盘
        self.assertFalse(v2.write_text("[]", self.root / "k.dat"))
        self.assertEqual((self.root / "k.dat").read_bytes(), before)

    def test_dpapi_mode_key_file_shape(self):
        """DPAPI 可用时密钥文件结构保持不变（向后兼容）。"""
        if not crypto_mod.dpapi_available():
            self.skipTest("非 Windows，没有 DPAPI")
        vault = DataVault(self.root)
        if not vault.initialize():
            self.skipTest("当前环境 DPAPI 不可用")
        payload = json.loads(vault.key_path.read_text(encoding="utf-8"))
        self.assertEqual(payload["version"], crypto_mod.FORMAT_VERSION)
        self.assertEqual(payload["mode"], MODE_DPAPI)
        self.assertTrue(payload["data"])
        self.assertNotIn("salt", payload)


if __name__ == "__main__":
    unittest.main()
