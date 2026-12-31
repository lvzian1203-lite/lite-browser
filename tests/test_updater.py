"""更新检测模块测试（v1.7.7 / P1）。

覆盖：
* SemVer 解析与比较（含 ``v`` 前缀、四段版本、预发布）；
* 资产分类/筛选与 SHA-256 清单解析；
* API 查询的各类失败（限流、非法 JSON、结构异常、超时）；
* 下载：成功、哈希不匹配即删除、超限中止、非白名单 URL 拒绝；
* 自动检查的频率判断；
* ``UpdateChecker`` 的并发保护与线程收尾；
* 静态检查：模块里不得出现执行/提权相关调用。

运行：
    python -m pytest tests/test_updater.py -v
"""

from __future__ import annotations

import base64
import hashlib
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from litebrowser import safefetch, updater  # noqa: E402
from litebrowser.updater import (  # noqa: E402
    ASSET_PORTABLE,
    ASSET_SETUP,
    AssetInfo,
    NoRelease,
    RateLimited,
    UpdateError,
    UpdateInfo,
    Version,
    classify_asset,
    is_newer,
    parse_checksums,
    parse_version,
    pick_asset,
    should_check_now,
)


# --------------------------------------------------------------------------- #
# 版本
# --------------------------------------------------------------------------- #
class VersionParseTests(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(parse_version("1.7.6"), Version(1, 7, 6))

    def test_v_prefix(self):
        self.assertEqual(parse_version("v1.7.6"), Version(1, 7, 6))
        self.assertEqual(parse_version("V1.7.6"), Version(1, 7, 6))

    def test_four_segments(self):
        self.assertEqual(parse_version("1.7.6.1"), Version(1, 7, 6, 1))

    def test_prerelease(self):
        version = parse_version("1.7.6-beta.2")
        self.assertEqual((version.major, version.minor, version.patch), (1, 7, 6))
        self.assertEqual(version.pre, ("beta", "2"))
        self.assertTrue(version.is_prerelease)

    def test_garbage_falls_back_to_zero(self):
        self.assertEqual(parse_version(""), Version())
        self.assertEqual(parse_version("not-a-version"), Version())
        self.assertEqual(parse_version(None), Version())

    def test_trailing_text_ignored(self):
        self.assertEqual(parse_version("1.7.6 build 42"), Version(1, 7, 6))


class VersionCompareTests(unittest.TestCase):
    def test_patch_bump(self):
        self.assertLess(parse_version("1.7.6"), parse_version("1.7.7"))

    def test_numeric_not_lexicographic(self):
        self.assertLess(parse_version("1.7.9"), parse_version("1.7.10"))

    def test_major_bump(self):
        self.assertLess(parse_version("1.9.9"), parse_version("2.0.0"))

    def test_prerelease_below_release(self):
        self.assertLess(parse_version("1.7.7-rc.1"), parse_version("1.7.7"))
        self.assertLess(parse_version("1.7.7-beta.2"), parse_version("1.7.7"))
        self.assertLess(parse_version("1.7.7-alpha.1"), parse_version("1.7.7-beta.1"))
        self.assertLess(parse_version("1.7.7-beta.2"), parse_version("1.7.7-rc.1"))

    def test_prerelease_above_previous_release(self):
        self.assertLess(parse_version("1.7.6"), parse_version("1.7.7-beta.1"))

    def test_equal_forms(self):
        self.assertEqual(parse_version("v1.7.6"), parse_version("1.7.6.0"))

    def test_is_newer(self):
        self.assertTrue(is_newer("1.7.7", "1.7.6"))
        self.assertFalse(is_newer("1.7.6", "1.7.6"))
        self.assertFalse(is_newer("1.7.5", "1.7.6"))
        self.assertTrue(is_newer("v1.8.0", "1.7.6"))


# --------------------------------------------------------------------------- #
# 资产与校验清单
# --------------------------------------------------------------------------- #
class AssetTests(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(classify_asset("lite-browser-1.7.6-setup.exe"), ASSET_SETUP)
        self.assertEqual(classify_asset("lite-browser-1.7.6-portable.zip"), ASSET_PORTABLE)
        self.assertEqual(classify_asset("source.tar.gz"), "other")
        self.assertEqual(classify_asset("LITE-BROWSER-SETUP.EXE"), ASSET_SETUP)

    def _assets(self):
        return [
            AssetInfo("lite-browser-1.7.6-setup.exe", 100, "https://github.com/a", ASSET_SETUP),
            AssetInfo("lite-browser-1.7.6-portable.zip", 90, "https://github.com/b", ASSET_PORTABLE),
            AssetInfo("notes.txt", 1, "https://github.com/c", "other"),
        ]

    def test_pick_setup(self):
        picked = pick_asset(self._assets(), ASSET_SETUP)
        self.assertIsNotNone(picked)
        self.assertEqual(picked.name, "lite-browser-1.7.6-setup.exe")

    def test_pick_portable(self):
        picked = pick_asset(self._assets(), ASSET_PORTABLE)
        self.assertEqual(picked.name, "lite-browser-1.7.6-portable.zip")

    def test_pick_missing_returns_none(self):
        self.assertIsNone(pick_asset([], ASSET_SETUP))

    def test_pick_prefers_shortest_name(self):
        assets = [
            AssetInfo("lite-browser-1.7.6-x64-setup.exe", 1, "", ASSET_SETUP),
            AssetInfo("lite-browser-1.7.6-setup.exe", 1, "", ASSET_SETUP),
        ]
        self.assertEqual(pick_asset(assets, ASSET_SETUP).name, "lite-browser-1.7.6-setup.exe")


class ChecksumParseTests(unittest.TestCase):
    DIGEST = "394a2837e8b1bfb9e7e825baf2ffe553d065676361047a884e5a03128eeed48f"

    def test_parenthesis_form(self):
        body = f"SHA256(lite-browser-1.7.6-setup.exe) = {self.DIGEST}"
        self.assertEqual(parse_checksums(body), {"lite-browser-1.7.6-setup.exe": self.DIGEST})

    def test_colon_form(self):
        body = f"SHA256: lite-browser-1.7.6-portable.zip {self.DIGEST}"
        self.assertEqual(
            parse_checksums(body), {"lite-browser-1.7.6-portable.zip": self.DIGEST}
        )

    def test_plain_form(self):
        body = f"lite-browser-1.7.6-setup.exe: {self.DIGEST}"
        self.assertEqual(parse_checksums(body), {"lite-browser-1.7.6-setup.exe": self.DIGEST})

    def test_uppercase_digest_normalized(self):
        body = f"SHA256(a.exe) = {self.DIGEST.upper()}"
        self.assertEqual(parse_checksums(body)["a.exe"], self.DIGEST)

    def test_multiple_entries(self):
        body = (
            f"SHA256(a-setup.exe) = {self.DIGEST}\n"
            f"SHA256(a-portable.zip) = {'0' * 64}\n"
        )
        table = parse_checksums(body)
        self.assertEqual(len(table), 2)

    def test_short_digest_ignored(self):
        self.assertEqual(parse_checksums("SHA256(a.exe) = deadbeef"), {})

    def test_empty_body(self):
        self.assertEqual(parse_checksums(""), {})


# --------------------------------------------------------------------------- #
# API 查询
# --------------------------------------------------------------------------- #
def _release_payload(tag="v1.7.7", prerelease=False, body="", assets=None):
    return {
        "tag_name": tag,
        "name": tag,
        "published_at": "2026-12-12T00:00:00Z",
        "body": body,
        "html_url": f"https://github.com/lvzian1203-lite/lite-browser/releases/tag/{tag}",
        "prerelease": prerelease,
        "assets": assets
        if assets is not None
        else [
            {
                "name": "lite-browser-1.7.7-setup.exe",
                "size": 100,
                "browser_download_url": "https://github.com/x/setup.exe",
            },
            {
                "name": "lite-browser-1.7.7-portable.zip",
                "size": 90,
                "browser_download_url": "https://github.com/x/portable.zip",
            },
        ],
    }


class FetchLatestTests(unittest.TestCase):
    def test_ok(self):
        with mock.patch.object(updater, "_fetch_json", return_value=_release_payload()):
            info = updater.fetch_latest()
        self.assertEqual(info.tag, "v1.7.7")
        self.assertEqual(info.version, Version(1, 7, 7))
        self.assertEqual(len(info.assets), 2)

    def test_missing_tag_raises(self):
        payload = _release_payload()
        payload.pop("tag_name")
        payload["name"] = ""
        with mock.patch.object(updater, "_fetch_json", return_value=payload):
            with self.assertRaises(UpdateError):
                updater.fetch_latest()

    def test_non_dict_raises(self):
        with mock.patch.object(updater, "_fetch_json", return_value=["nope"]):
            with self.assertRaises(UpdateError):
                updater.fetch_latest()

    def test_rate_limited(self):
        with mock.patch.object(updater, "safefetch") as fake:
            fake.request.return_value = safefetch.FetchResult(
                body=b"{}", content_type="application/json", final_url="", redirects=0, status=403
            )
            fake.FetchError = safefetch.FetchError
            fake.UnsupportedScheme = safefetch.UnsupportedScheme
            fake.BlockedAddress = safefetch.BlockedAddress
            with self.assertRaises(RateLimited):
                updater._fetch_json(updater.API_LATEST)

    def test_invalid_json(self):
        with mock.patch.object(updater, "safefetch") as fake:
            fake.request.return_value = safefetch.FetchResult(
                body=b"<html>nope", content_type="text/plain", final_url="", redirects=0, status=200
            )
            fake.FetchError = safefetch.FetchError
            fake.UnsupportedScheme = safefetch.UnsupportedScheme
            fake.BlockedAddress = safefetch.BlockedAddress
            with self.assertRaises(UpdateError):
                updater._fetch_json(updater.API_LATEST)

    def test_network_error_wrapped(self):
        with mock.patch.object(updater, "safefetch") as fake:
            fake.request.side_effect = safefetch.FetchError("连接失败：模拟")
            fake.FetchError = safefetch.FetchError
            fake.UnsupportedScheme = safefetch.UnsupportedScheme
            fake.BlockedAddress = safefetch.BlockedAddress
            with self.assertRaises(UpdateError):
                updater._fetch_json(updater.API_LATEST)

    def test_prerelease_selection(self):
        listing = [
            _release_payload("v1.7.7", prerelease=False),
            _release_payload("v1.8.0-rc.1", prerelease=True),
            _release_payload("v1.7.5", prerelease=False),
        ]
        with mock.patch.object(updater, "_fetch_json", return_value=listing):
            info = updater.fetch_latest(include_prerelease=True)
        self.assertEqual(info.tag, "v1.8.0-rc.1")

    def test_drafts_skipped(self):
        draft = _release_payload("v9.9.9")
        draft["draft"] = True
        listing = [_release_payload("v1.7.7"), draft]
        with mock.patch.object(updater, "_fetch_json", return_value=listing):
            info = updater.fetch_latest(include_prerelease=True)
        self.assertEqual(info.tag, "v1.7.7")

    def test_empty_listing_raises(self):
        with mock.patch.object(updater, "_fetch_json", return_value=[]):
            with self.assertRaises(NoRelease):
                updater.fetch_latest(include_prerelease=True)


class CheckResultTests(unittest.TestCase):
    def test_update_available_and_sha(self):
        digest = "a" * 64
        body = f"SHA256(lite-browser-1.7.7-setup.exe) = {digest}"
        with mock.patch.object(updater, "_fetch_json", return_value=_release_payload(body=body)), \
                mock.patch.object(updater, "verify_checksums_signature", return_value=True):
            result = updater.check(current="1.7.6")
        self.assertTrue(result.update_available)
        self.assertEqual(result.asset.kind, ASSET_SETUP)
        self.assertEqual(result.expected_sha256, digest)
        self.assertTrue(result.signature_valid)
        self.assertTrue(result.verified_manifest)

    def test_unsigned_checksum_is_not_verified(self):
        # 有哈希、但没有签名块 → 不算已验证，且禁止下载
        body = f"SHA256(lite-browser-1.7.7-setup.exe) = {'b' * 64}"
        with mock.patch.object(updater, "_fetch_json", return_value=_release_payload(body=body)):
            result = updater.check(current="1.7.6")
        self.assertFalse(result.signature_valid)
        self.assertFalse(result.verified_manifest)

    def test_no_update(self):
        with mock.patch.object(updater, "_fetch_json", return_value=_release_payload()):
            result = updater.check(current="1.7.7")
        self.assertFalse(result.update_available)

    def test_missing_checksum_marks_unverified(self):
        with mock.patch.object(updater, "_fetch_json", return_value=_release_payload(body="")):
            result = updater.check(current="1.7.6")
        self.assertFalse(result.verified_manifest)
        self.assertEqual(result.expected_sha256, "")


# --------------------------------------------------------------------------- #
# 下载
# --------------------------------------------------------------------------- #
class _FakeResponse:
    def __init__(self, data: bytes, declared: int | None = None):
        self._data = data
        self._pos = 0
        self.headers = {"Content-Length": str(len(data) if declared is None else declared)}

    def read(self, size: int) -> bytes:
        chunk = self._data[self._pos:self._pos + size]
        self._pos += len(chunk)
        return chunk

    def close(self) -> None:
        pass


class DownloadTests(unittest.TestCase):
    URL = "https://github.com/lvzian1203-lite/lite-browser/releases/download/v1.7.7/x.exe"

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_rejects_non_whitelisted_host(self):
        with self.assertRaises(UpdateError):
            updater.download_asset("https://evil.example/x.exe", self.root / "x.exe")

    def test_rejects_http_scheme(self):
        with self.assertRaises(UpdateError):
            updater.download_asset("http://github.com/x.exe", self.root / "x.exe")

    def test_rejects_file_scheme(self):
        with self.assertRaises(UpdateError):
            updater.download_asset("file:///C:/Windows/win.ini", self.root / "x")

    def test_success_with_matching_hash(self):
        data = b"hello update" * 100
        digest = hashlib.sha256(data).hexdigest()
        with mock.patch.object(updater, "_open_stream", return_value=_FakeResponse(data)):
            dest = updater.download_asset(self.URL, self.root / "x.exe", digest, signature_valid=True)
        self.assertTrue(dest.exists())
        self.assertEqual(dest.read_bytes(), data)

    def test_hash_mismatch_deletes_file(self):
        data = b"tampered"
        with mock.patch.object(updater, "_open_stream", return_value=_FakeResponse(data)):
            with self.assertRaises(UpdateError):
                updater.download_asset(self.URL, self.root / "x.exe", "0" * 64, signature_valid=True)
        self.assertFalse((self.root / "x.exe").exists())
        self.assertFalse((self.root / "x.exe.part").exists())

    def test_no_hash_rejected(self):
        data = b"no manifest"
        with mock.patch.object(updater, "_open_stream", return_value=_FakeResponse(data)):
            with self.assertRaises(UpdateError):
                updater.download_asset(self.URL, self.root / "x.exe", "", signature_valid=True)
        self.assertFalse((self.root / "x.exe").exists())

    def test_unsigned_rejected(self):
        data = b"unsigned"
        digest = hashlib.sha256(data).hexdigest()
        with mock.patch.object(updater, "_open_stream", return_value=_FakeResponse(data)):
            with self.assertRaises(UpdateError):
                updater.download_asset(self.URL, self.root / "x.exe", digest, signature_valid=False)
        self.assertFalse((self.root / "x.exe").exists())

    def test_size_limit_from_content_length(self):
        with mock.patch.object(updater, "_open_stream", return_value=_FakeResponse(b"x", declared=10 ** 9)):
            with self.assertRaises(UpdateError):
                updater.download_asset(self.URL, self.root / "x.exe", "0" * 64, signature_valid=True)
        self.assertFalse((self.root / "x.exe").exists())

    def test_size_limit_during_stream(self):
        data = b"y" * 4096
        with mock.patch.object(updater, "_open_stream", return_value=_FakeResponse(data)):
            with self.assertRaises(UpdateError):
                updater.download_asset(self.URL, self.root / "x.exe", "0" * 64,
                                       signature_valid=True, max_bytes=1000)
        self.assertFalse((self.root / "x.exe").exists())

    def test_progress_callback(self):
        data = b"z" * 1000
        seen: list[tuple[int, int]] = []
        digest = hashlib.sha256(data).hexdigest()
        with mock.patch.object(updater, "_open_stream", return_value=_FakeResponse(data)):
            updater.download_asset(
                self.URL, self.root / "x.exe", digest, signature_valid=True,
                progress=lambda done, total: seen.append((done, total)),
            )
        self.assertTrue(seen)
        self.assertEqual(seen[-1][0], len(data))

    def test_redirect_guard(self):
        guard = updater._HttpsRedirectGuard()
        with self.assertRaises(UpdateError):
            guard.redirect_request(None, None, 302, "Found", {}, "https://evil.example/x")


# --------------------------------------------------------------------------- #
# 校验清单签名（v1.7.9，Ed25519）
# --------------------------------------------------------------------------- #
class SignatureTests(unittest.TestCase):
    @staticmethod
    def _keypair():
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        key = Ed25519PrivateKey.generate()
        pub = base64.b64encode(
            key.public_key().public_bytes(
                serialization.Encoding.Raw, serialization.PublicFormat.Raw
            )
        ).decode()
        return key, pub

    def _sign(self, key, text):
        return base64.b64encode(key.sign(text.encode("utf-8"))).decode()

    def test_valid_signature(self):
        key, pub = self._keypair()
        checks = {"b.zip": "b" * 64, "a.exe": "a" * 64}
        sig = self._sign(key, updater.canonical_checksum_text(checks))
        self.assertTrue(updater.verify_checksums_signature(checks, sig, pub))

    def test_canonical_order_is_stable(self):
        self.assertEqual(
            updater.canonical_checksum_text({"b.zip": "B" * 64, "a.exe": "A" * 64}),
            "a.exe=" + "a" * 64 + "\nb.zip=" + "b" * 64,
        )

    def test_tampered_manifest_rejected(self):
        key, pub = self._keypair()
        checks = {"a.exe": "a" * 64}
        sig = self._sign(key, updater.canonical_checksum_text(checks))
        tampered = {"a.exe": "c" * 64}
        self.assertFalse(updater.verify_checksums_signature(tampered, sig, pub))

    def test_signature_from_other_key_rejected(self):
        key, _pub = self._keypair()
        _other, pub2 = self._keypair()
        checks = {"a.exe": "a" * 64}
        sig = self._sign(key, updater.canonical_checksum_text(checks))
        self.assertFalse(updater.verify_checksums_signature(checks, sig, pub2))

    def test_missing_parts_rejected(self):
        key, pub = self._keypair()
        checks = {"a.exe": "a" * 64}
        sig = self._sign(key, updater.canonical_checksum_text(checks))
        self.assertFalse(updater.verify_checksums_signature(checks, "", pub))
        self.assertFalse(updater.verify_checksums_signature({}, sig, pub))
        self.assertFalse(updater.verify_checksums_signature(checks, sig, ""))
        self.assertFalse(updater.verify_checksums_signature(checks, "not-base64!", pub))

    def test_parse_signature_from_body(self):
        key, pub = self._keypair()
        checks = {"a.exe": "a" * 64}
        sig = self._sign(key, updater.canonical_checksum_text(checks))
        body = (
            "SHA256(a.exe) = " + "a" * 64 + "\n\n"
            + "-----BEGIN LITE BROWSER SIGNATURE-----\n" + sig
            + "\n-----END LITE BROWSER SIGNATURE-----\n"
        )
        self.assertEqual(updater.parse_signature(body), sig)
        self.assertTrue(updater.verify_checksums_signature(parse_checksums(body), sig, pub))


# --------------------------------------------------------------------------- #
# 自动检查频率
# --------------------------------------------------------------------------- #
class IntervalTests(unittest.TestCase):
    def test_manual_never(self):
        self.assertFalse(should_check_now("manual", 0))

    def test_startup_always(self):
        self.assertTrue(should_check_now("startup", time.time()))

    def test_daily_not_yet(self):
        now = time.time()
        self.assertFalse(should_check_now("daily", now - 3600, now=now))

    def test_daily_due(self):
        now = time.time()
        self.assertTrue(should_check_now("daily", now - 25 * 3600, now=now))

    def test_never_checked(self):
        self.assertTrue(should_check_now("weekly", 0))

    def test_unknown_interval_defaults_daily(self):
        now = time.time()
        self.assertFalse(should_check_now("whatever", now - 3600, now=now))


# --------------------------------------------------------------------------- #
# 线程化检查器
# --------------------------------------------------------------------------- #
class UpdateCheckerTests(unittest.TestCase):
    def test_start_and_finish(self):
        checker = updater.UpdateChecker()
        results: list[object] = []
        checker.finished.connect(results.append)
        with mock.patch.object(updater, "check", return_value="RESULT"):
            self.assertTrue(checker.start())
            checker.wait(timeout=5)
        self.assertFalse(checker.busy)

    def test_no_concurrent_runs(self):
        checker = updater.UpdateChecker()
        release = __import__("threading").Event()

        def slow_check(**_kwargs):
            release.wait(timeout=5)
            return "R"

        with mock.patch.object(updater, "check", side_effect=slow_check):
            self.assertTrue(checker.start())
            self.assertFalse(checker.start(), "并发启动应当被拒绝")
            release.set()
            checker.wait(timeout=5)

    def test_failure_clears_busy(self):
        checker = updater.UpdateChecker()
        with mock.patch.object(updater, "check", side_effect=RateLimited("限流")):
            checker.start()
            checker.wait(timeout=5)
        self.assertFalse(checker.busy)

    def test_unexpected_exception_does_not_kill_thread(self):
        checker = updater.UpdateChecker()
        with mock.patch.object(updater, "check", side_effect=RuntimeError("boom")):
            checker.start()
            checker.wait(timeout=5)
        self.assertFalse(checker.busy)


# --------------------------------------------------------------------------- #
# 静态安全约束
# --------------------------------------------------------------------------- #
class StaticSafetyTests(unittest.TestCase):
    def test_no_process_launch_in_updater(self):
        source = (ROOT / "litebrowser" / "updater.py").read_text(encoding="utf-8")
        for forbidden in ("subprocess", "os.startfile", "ShellExecute", "WinExec",
                          "CreateProcess", "os.system", "popen"):
            self.assertNotIn(forbidden, source, f"更新模块不应出现 {forbidden}")

    def test_only_https(self):
        source = (ROOT / "litebrowser" / "updater.py").read_text(encoding="utf-8")
        self.assertNotIn('"http://', source, "更新模块不应出现明文 http 地址")

    def test_fixed_repo_owner(self):
        self.assertEqual(updater.REPO_OWNER, "lvzian1203-lite")
        self.assertEqual(updater.REPO_NAME, "lite-browser")
        self.assertTrue(updater.API_LATEST.startswith("https://api.github.com/repos/"))


if __name__ == "__main__":
    unittest.main()
