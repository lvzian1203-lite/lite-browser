"""GitHub Releases 更新检测。

本模块只做三件事，且每一件都不碰"安装"：

1. **查询**：从固定仓库的 Releases API 取最新版本信息（HTTPS + 固定 host）；
2. **比较**：用 SemVer 规则判断是否比当前版本新；
3. **下载与校验**：把资产下载到临时目录，边写边算 SHA-256，与 Release 正文里的
   可信校验清单比对；不一致就删掉。

安全边界（与 :mod:`litebrowser.safefetch` 的分工）：

* 查询与下载都只允许 **HTTPS**，下载 host 限定为 GitHub 的发布域名；
* 下载体积有硬上限，超限中止；
* **不执行、不提权、不自动安装**：本版只把校验通过的文件留在临时目录，
  由用户自己决定是否运行它；
* 校验清单必须来自 Release 正文（发布者写的），缺失即视为"无法验证"，
  不会因为"没写"就当作通过。

线程模型：:class:`UpdateChecker` 内部起 ``threading.Thread``，结果通过 Qt 信号
回到主线程，**不会阻塞 UI**。
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import socket
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable, Optional
from urllib.parse import urlsplit

from PySide6.QtCore import QObject, Signal

from . import safefetch
from .version import APP_NAME, APP_VERSION

log = logging.getLogger(__name__)

# --------------------------------------------------------------------------- #
# 固定更新源（不接受外部注入）
# --------------------------------------------------------------------------- #
REPO_OWNER = "lvzian1203-lite"
REPO_NAME = "lite-browser"
REPO_URL = f"https://github.com/{REPO_OWNER}/{REPO_NAME}"
RELEASES_PAGE = f"{REPO_URL}/releases"
API_LATEST = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/releases/latest"
API_LIST = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/releases?per_page=30"

#: GitHub API 返回体的体积上限（正常 < 200 KB）
API_MAX_BYTES = 2 * 1024 * 1024
#: 更新包的体积上限（安装包目前约 150 MB）
DOWNLOAD_MAX_BYTES = 400 * 1024 * 1024
#: 默认超时（秒）
QUERY_TIMEOUT = 15.0
DOWNLOAD_TIMEOUT = 120.0
#: 下载允许的 host（含 GitHub 的重定向域名）
ALLOWED_DOWNLOAD_HOSTS = frozenset(
    {
        "github.com",
        "api.github.com",
        "objects.githubusercontent.com",
        "release-assets.githubusercontent.com",
        "codeload.github.com",
    }
)

#: 资产类型
ASSET_SETUP = "setup"
ASSET_PORTABLE = "portable"
ASSET_OTHER = "other"

_SETUP_PATTERN = re.compile(r"setup.*\.exe$", re.I)
_PORTABLE_PATTERN = re.compile(r"portable.*\.zip$", re.I)
_SHA_LINE = re.compile(r"([A-Za-z0-9._-]+\.(?:exe|zip))\D{0,4}([0-9a-fA-F]{64})")

# --------------------------------------------------------------------------- #
# 校验清单签名（v1.7.9）
#
# v1.7.7 起更新包用 Release 正文里的 SHA-256 校验，但那份清单本身没有签名：
# GitHub 账号 / Release 被篡改时，替换的安装包一样能通过校验。这里再加一层：
# 发布者用**离线 Ed25519 私钥**对规范化后的校验清单签名，客户端用下面硬编码
# 的公钥验证。验签不通过或没有签名块，一律视为"未验证"并拒绝下载。
#
# 规范化文本：把 parse_checksums() 解析出的 (文件名, sha256) 按文件名排序，
# 每行 ``文件名=sha256``，用 \n 连接（无结尾换行），UTF-8 编码。
# 签名工具见 tools/sign_release.py。
# --------------------------------------------------------------------------- #
#: Ed25519 公钥（raw 32 字节 base64）；对应私钥离线保存，不在仓库里
UPDATE_SIGNING_PUBLIC_KEY = "buNv8JrPL/vQLSKh4C2vzx9MxwbnHpVo3q9plmmmNLA="

SIGNATURE_BEGIN = "-----BEGIN LITE BROWSER SIGNATURE-----"
SIGNATURE_END = "-----END LITE BROWSER SIGNATURE-----"

_SIGNATURE_BLOCK = re.compile(
    re.escape(SIGNATURE_BEGIN) + r"\s*([A-Za-z0-9+/=\s]+?)\s*" + re.escape(SIGNATURE_END)
)


class UpdateError(Exception):
    """更新检测/下载失败。"""


class RateLimited(UpdateError):
    """被 GitHub 限流。"""


class NoRelease(UpdateError):
    """仓库还没有可用的正式版。"""


# --------------------------------------------------------------------------- #
# 版本比较（SemVer）
# --------------------------------------------------------------------------- #
_PRE_ORDER = {"dev": 0, "pre": 1, "alpha": 1, "a": 1, "beta": 2, "b": 2, "rc": 3}


@dataclass(frozen=True)
class Version:
    """一个可比较的版本号。

    支持 ``1.7.6`` / ``v1.7.6`` / ``1.7.6.1`` / ``1.7.6-beta.2`` 这几种写法。
    预发布版本按 SemVer 规则**低于**同号的正式版（``1.7.6-rc.1 < 1.7.6``）。
    """

    major: int = 0
    minor: int = 0
    patch: int = 0
    build: int = 0
    pre: tuple[str, ...] = ()

    @property
    def is_prerelease(self) -> bool:
        return bool(self.pre)

    def _pre_key(self) -> tuple:
        if not self.pre:
            return (1,)          # 正式版排在同号预发布之后
        return (0,) + tuple(_pre_token(item) for item in self.pre)

    def _core(self) -> tuple[int, int, int, int]:
        return (self.major, self.minor, self.patch, self.build)

    def __lt__(self, other: "Version") -> bool:  # noqa: D105
        if self._core() != other._core():
            return self._core() < other._core()
        return self._pre_key() < other._pre_key()

    def __eq__(self, other: object) -> bool:  # noqa: D105
        if not isinstance(other, Version):
            return NotImplemented
        return self._core() == other._core() and self._pre_key() == other._pre_key()

    def __str__(self) -> str:  # pragma: no cover - 仅展示
        text = f"{self.major}.{self.minor}.{self.patch}"
        if self.build:
            text += f".{self.build}"
        if self.pre:
            text += "-" + ".".join(self.pre)
        return text


def _pre_token(item: str) -> tuple[int, int, str]:
    """预发布标识排序键：先按语义（alpha<beta<rc<其它），再按数字/字典序。"""
    text = item.strip().lower()
    match = re.match(r"^(.*?)[.-]?(\d*)$", text)
    head, number = (match.group(1), match.group(2)) if match else (text, "")
    rank = _PRE_ORDER.get(head, 50)
    if number:
        return (rank, int(number), "")
    return (rank, 0, head)


def parse_version(text: str) -> Version:
    """把版本字符串解析成 :class:`Version`；无法解析时返回 ``Version()``（0.0.0）。"""
    raw = str(text or "").strip()
    if raw.lower().startswith("v"):
        raw = raw[1:]
    if not raw:
        return Version()
    core, _, pre = raw.partition("-")
    parts: list[int] = []
    for chunk in core.split("."):
        digits = re.match(r"\d+", chunk.strip())
        if not digits:
            break
        parts.append(int(digits.group()))
        if len(parts) == 4:
            break
    if not parts:
        # 完全解析不出数字（例如 "not-a-version"）：当作 0.0.0，且不携带预发布标记
        return Version()
    while len(parts) < 4:
        parts.append(0)
    pre_parts: tuple[str, ...] = ()
    if pre:
        pre_parts = tuple(item for item in re.split(r"[.\-+]", pre) if item)
    return Version(parts[0], parts[1], parts[2], parts[3], pre_parts)


def is_newer(candidate: str, current: str = APP_VERSION) -> bool:
    """``candidate`` 是否比 ``current`` 新。"""
    return parse_version(current) < parse_version(candidate)


# --------------------------------------------------------------------------- #
# 资产与校验清单
# --------------------------------------------------------------------------- #
@dataclass
class AssetInfo:
    name: str
    size: int
    url: str
    kind: str = ASSET_OTHER


def classify_asset(name: str) -> str:
    lower = (name or "").lower()
    if _SETUP_PATTERN.search(lower):
        return ASSET_SETUP
    if _PORTABLE_PATTERN.search(lower):
        return ASSET_PORTABLE
    return ASSET_OTHER


def pick_asset(assets: Iterable[AssetInfo], kind: str = ASSET_SETUP) -> Optional[AssetInfo]:
    """按类型挑一个资产；同类型多个时取名字最短的（通常是标准命名）。"""
    matched = [item for item in assets if item.kind == kind]
    if not matched:
        return None
    return min(matched, key=lambda item: (len(item.name), item.name))


def parse_checksums(body: str) -> dict[str, str]:
    """从 Release 正文里解析 ``文件名 → SHA-256`` 清单。

    支持的写法（宽松匹配，但要求 64 位十六进制）：

        SHA256(lite-browser-1.7.6-setup.exe) = 394a…
        SHA256: lite-browser-1.7.6-setup.exe 394a…
        lite-browser-1.7.6-setup.exe: 394a…
    """
    table: dict[str, str] = {}
    for match in _SHA_LINE.finditer(body or ""):
        name = match.group(1).strip()
        digest = match.group(2).strip().lower()
        if len(digest) == 64:
            table[name] = digest
    return table


def canonical_checksum_text(checksums: dict[str, str]) -> str:
    """把校验清单规范化成待签名文本（按文件名排序，每行 ``name=digest``）。"""
    return "\n".join(
        f"{name}={digest.strip().lower()}"
        for name, digest in sorted((checksums or {}).items())
    )


def parse_signature(body: str) -> str:
    """从 Release 正文里取出签名块（base64，去掉空白）；没有则返回空串。"""
    match = _SIGNATURE_BLOCK.search(body or "")
    if not match:
        return ""
    return re.sub(r"\s+", "", match.group(1))


def verify_checksums_signature(
    checksums: dict[str, str],
    signature_b64: str,
    public_key_b64: str = UPDATE_SIGNING_PUBLIC_KEY,
) -> bool:
    """验证校验清单的 Ed25519 签名。任何一步缺失/失败都返回 ``False``。"""
    if not checksums or not signature_b64 or not public_key_b64:
        return False
    try:
        import base64

        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

        key = Ed25519PublicKey.from_public_bytes(base64.b64decode(public_key_b64))
        key.verify(
            base64.b64decode(signature_b64),
            canonical_checksum_text(checksums).encode("utf-8"),
        )
        return True
    except Exception:  # noqa: BLE001 - 验签失败一律当作"未验证"
        log.warning("更新校验清单签名验证失败")
        return False


# --------------------------------------------------------------------------- #
# API 查询
# --------------------------------------------------------------------------- #
@dataclass
class UpdateInfo:
    tag: str
    version: Version
    name: str
    published_at: str
    body: str
    html_url: str
    prerelease: bool
    assets: list[AssetInfo] = field(default_factory=list)

    @property
    def checksums(self) -> dict[str, str]:
        return parse_checksums(self.body)

    @property
    def checksum_signature(self) -> str:
        """Release 正文里的校验清单签名（base64）；没有则为空串。"""
        return parse_signature(self.body)

    @property
    def signature_valid(self) -> bool:
        """校验清单是否带有有效的发布者签名。"""
        return verify_checksums_signature(self.checksums, self.checksum_signature)


def _github_headers() -> dict[str, str]:
    return {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{APP_NAME}/{APP_VERSION}",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def _fetch_json(url: str, timeout: float = QUERY_TIMEOUT) -> object:
    """取一个 GitHub API JSON；统一把各类失败翻译成 :class:`UpdateError`。"""
    try:
        result = safefetch.request(
            url,
            headers=_github_headers(),
            max_bytes=API_MAX_BYTES,
            timeout=timeout,
        )
    except safefetch.UnsupportedScheme as exc:
        raise UpdateError(f"更新源地址不合法：{exc}") from exc
    except safefetch.BlockedAddress as exc:
        raise UpdateError(f"更新源解析到非公网地址：{exc}") from exc
    except safefetch.FetchError as exc:
        raise UpdateError(f"连接更新源失败：{exc}") from exc

    if result.status in (403, 429):
        raise RateLimited(
            "GitHub API 暂时限流（403/429），请稍后再试"
        )
    if result.status != 200:
        raise UpdateError(f"更新源返回 HTTP {result.status}")
    try:
        return json.loads(result.body.decode("utf-8", errors="replace"))
    except ValueError as exc:
        raise UpdateError(f"更新源返回的不是合法 JSON：{exc}") from exc


def _parse_release(payload: dict) -> UpdateInfo:
    tag = str(payload.get("tag_name") or payload.get("name") or "").strip()
    if not tag:
        raise UpdateError("更新源返回的 Release 缺少 tag_name")
    assets = []
    for item in payload.get("assets") or []:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "")
        if not name:
            continue
        assets.append(
            AssetInfo(
                name=name,
                size=int(item.get("size") or 0),
                url=str(item.get("browser_download_url") or ""),
                kind=classify_asset(name),
            )
        )
    return UpdateInfo(
        tag=tag,
        version=parse_version(tag),
        name=str(payload.get("name") or tag),
        published_at=str(payload.get("published_at") or ""),
        body=str(payload.get("body") or ""),
        html_url=str(payload.get("html_url") or RELEASES_PAGE),
        prerelease=bool(payload.get("prerelease")),
        assets=assets,
    )


def fetch_latest(include_prerelease: bool = False,
                 timeout: float = QUERY_TIMEOUT) -> UpdateInfo:
    """查询最新版本。

    :param include_prerelease: ``True`` 时也会考虑预发布版本
    """
    if not include_prerelease:
        payload = _fetch_json(API_LATEST, timeout)
        if not isinstance(payload, dict):
            raise UpdateError("更新源返回结构异常（期望对象）")
        info = _parse_release(payload)
        if info.prerelease:
            # /latest 理论上不会返回预发布，但防御一下
            raise NoRelease("只返回了预发布版本")
        return info

    payload = _fetch_json(API_LIST, timeout)
    if not isinstance(payload, list):
        raise UpdateError("更新源返回结构异常（期望列表）")
    released: list[UpdateInfo] = []
    for item in payload:
        if not isinstance(item, dict):
            continue
        if item.get("draft"):
            continue
        try:
            released.append(_parse_release(item))
        except UpdateError:
            continue
    if not released:
        raise NoRelease("仓库还没有发布任何版本")
    # 预发布也参与比较：按版本号取最大
    best = released[0]
    for item in released[1:]:
        if best.version < item.version:
            best = item
    return best


# --------------------------------------------------------------------------- #
# 下载
# --------------------------------------------------------------------------- #
class _HttpsRedirectGuard(urllib.request.HTTPRedirectHandler):
    """只允许跳到白名单里的 HTTPS host，其余一律拒绝。"""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D102
        if not _download_url_ok(newurl):
            raise UpdateError(f"拒绝重定向到非白名单地址：{newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _download_url_ok(url: str) -> bool:
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    if (parts.scheme or "").lower() != "https":
        return False
    host = (parts.hostname or "").lower()
    return host in ALLOWED_DOWNLOAD_HOSTS


def _open_stream(url: str, timeout: float):
    """打开下载流；只允许 HTTPS + 白名单 host。"""
    if not _download_url_ok(url):
        raise UpdateError(f"下载地址不在白名单内：{url}")
    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(),
        _HttpsRedirectGuard(),
    )
    request = urllib.request.Request(
        url,
        headers={"User-Agent": f"{APP_NAME}/{APP_VERSION}", "Accept": "application/octet-stream"},
    )
    try:
        return opener.open(request, timeout=timeout)
    except urllib.error.HTTPError as exc:
        raise UpdateError(f"下载失败：HTTP {exc.code}") from exc
    except (urllib.error.URLError, socket.timeout, OSError) as exc:
        raise UpdateError(f"下载失败：{exc}") from exc


ProgressCallback = Callable[[int, int], None]


def download_asset(
    url: str,
    dest: Path,
    expected_sha256: str = "",
    *,
    signature_valid: bool = False,
    timeout: float = DOWNLOAD_TIMEOUT,
    max_bytes: int = DOWNLOAD_MAX_BYTES,
    progress: ProgressCallback | None = None,
) -> Path:
    """把资产下载到 ``dest``，边写边算 SHA-256。

    :param expected_sha256: 可信清单里的哈希。
    :param signature_valid: 该清单是否已通过发布者 Ed25519 签名验证。
        v1.7.9 起，没有哈希**或**签名无效时直接拒绝下载（``UpdateError``），
        不再"仍然下载、标为未验证"——未签名的清单可能来自被篡改的 Release。
    :return: 写入完成的文件路径
    :raises UpdateError: 未通过签名验证、下载失败、超限、或哈希不匹配
        （不匹配时会删除文件）
    """
    if not expected_sha256 or not signature_valid:
        log.warning("拒绝下载：校验清单未通过签名验证（%s）", url)
        raise UpdateError("更新清单未通过发布者签名验证，已拒绝下载")
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    hasher = hashlib.sha256()
    written = 0
    response = _open_stream(url, timeout)
    tmp = dest.with_suffix(dest.suffix + ".part")
    try:
        total = 0
        try:
            total = int(response.headers.get("Content-Length") or 0)
        except (TypeError, ValueError):
            total = 0
        if total and total > max_bytes:
            raise UpdateError(f"文件体积 {total} 超过上限 {max_bytes}")
        with open(tmp, "wb") as handle:
            while True:
                chunk = response.read(256 * 1024)
                if not chunk:
                    break
                written += len(chunk)
                if written > max_bytes:
                    raise UpdateError("下载体积超过上限，已中止")
                hasher.update(chunk)
                handle.write(chunk)
                if progress is not None:
                    try:
                        progress(written, total)
                    except Exception:  # noqa: BLE001 - 进度回调不应打断下载
                        pass
    except UpdateError:
        _silent_unlink(tmp)
        raise
    except (OSError, urllib.error.URLError, socket.timeout) as exc:
        _silent_unlink(tmp)
        raise UpdateError(f"下载中断：{exc}") from exc
    finally:
        try:
            response.close()
        except Exception:  # noqa: BLE001
            pass

    actual = hasher.hexdigest()
    if actual != expected_sha256.strip().lower():
        _silent_unlink(tmp)
        raise UpdateError(
            f"SHA-256 校验失败（期望 {expected_sha256[:12]}…，实际 {actual[:12]}…），已删除文件"
        )

    try:
        tmp.replace(dest)
    except OSError as exc:
        _silent_unlink(tmp)
        raise UpdateError(f"保存下载文件失败：{exc}") from exc
    return dest


def _silent_unlink(path: Path) -> None:
    try:
        path.unlink()
    except OSError:
        pass


# --------------------------------------------------------------------------- #
# 检查结果
# --------------------------------------------------------------------------- #
@dataclass
class CheckResult:
    """一次检查的完整结果（直接给 UI 用）。"""

    current: Version
    latest: UpdateInfo
    update_available: bool
    asset: Optional[AssetInfo]
    expected_sha256: str
    #: v1.7.9：清单是否通过发布者 Ed25519 签名验证（False 时禁止下载）
    signature_valid: bool = False

    @property
    def verified_manifest(self) -> bool:
        """校验值存在**且**发布者签名有效，才算"已验证"。"""
        return bool(self.expected_sha256) and bool(self.signature_valid)


def check(current: str = APP_VERSION, include_prerelease: bool = False,
          timeout: float = QUERY_TIMEOUT) -> CheckResult:
    """同步检查一次更新（供后台线程调用）。"""
    latest = fetch_latest(include_prerelease=include_prerelease, timeout=timeout)
    asset = pick_asset(latest.assets, ASSET_SETUP) or pick_asset(
        latest.assets, ASSET_PORTABLE
    )
    checksums = latest.checksums
    expected = checksums.get(asset.name, "") if asset is not None else ""
    if asset is not None and not expected:
        log.warning("Release 正文里没有 %s 的 SHA-256，无法验证", asset.name)
    signature_ok = verify_checksums_signature(checksums, latest.checksum_signature)
    if not signature_ok:
        log.warning("Release 校验清单缺少有效签名，更新下载将被禁止")
    return CheckResult(
        current=parse_version(current),
        latest=latest,
        update_available=parse_version(current) < latest.version,
        asset=asset,
        expected_sha256=expected,
        signature_valid=signature_ok,
    )


# --------------------------------------------------------------------------- #
# 线程化的检查器
# --------------------------------------------------------------------------- #
class UpdateChecker(QObject):
    """在后台线程检查更新，结果通过信号回到主线程。

    用法::

        checker = UpdateChecker(parent)
        checker.finished.connect(self._on_update_checked)
        checker.failed.connect(self._on_update_failed)
        checker.start(include_prerelease=False)
    """

    finished = Signal(object)     # CheckResult
    failed = Signal(str)
    started = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._thread: Optional[threading.Thread] = None
        self._busy = False

    @property
    def busy(self) -> bool:
        return self._busy

    def start(self, include_prerelease: bool = False) -> bool:
        """启动一次检查；已有任务在跑时返回 ``False``（不会并发）。"""
        if self._busy:
            log.debug("更新检查已在进行中，忽略重复请求")
            return False
        self._busy = True
        self.started.emit()

        def worker() -> None:
            try:
                result = check(include_prerelease=include_prerelease)
            except RateLimited as exc:
                self._emit_failed(str(exc))
            except NoRelease as exc:
                self._emit_failed(str(exc))
            except UpdateError as exc:
                self._emit_failed(str(exc))
            except Exception as exc:  # noqa: BLE001 - 兜底，绝不让线程静默死掉
                log.exception("更新检查出现未预期错误")
                self._emit_failed(f"检查更新失败：{exc}")
            else:
                self._busy = False
                try:
                    self.finished.emit(result)
                except RuntimeError:  # 对象已销毁
                    pass

        self._thread = threading.Thread(target=worker, name="update-checker", daemon=True)
        self._thread.start()
        return True

    def _emit_failed(self, message: str) -> None:
        self._busy = False
        try:
            self.failed.emit(message)
        except RuntimeError:  # 对象已销毁
            pass

    def wait(self, timeout: Optional[float] = None) -> None:  # 供测试使用
        if self._thread is not None:
            self._thread.join(timeout)


# --------------------------------------------------------------------------- #
# 自动检查的"该不该现在查"
# --------------------------------------------------------------------------- #
INTERVAL_HOURS = {
    "startup": 0,        # 每次启动都查
    "daily": 24,
    "weekly": 24 * 7,
    "manual": -1,        # 只手动
}


def should_check_now(interval: str, last_check_ts: float, now: Optional[float] = None) -> bool:
    """按频率设置判断现在要不要自动检查。

    ``last_check_ts`` 是上次检查的时间戳（0 表示从没查过）。
    """
    hours = INTERVAL_HOURS.get((interval or "daily").lower(), 24)
    if hours < 0:
        return False
    if hours == 0:
        return True
    if not last_check_ts:
        return True
    now = time.time() if now is None else now
    return (now - last_check_ts) >= hours * 3600


__all__ = [
    "ALLOWED_DOWNLOAD_HOSTS",
    "SIGNATURE_BEGIN",
    "SIGNATURE_END",
    "UPDATE_SIGNING_PUBLIC_KEY",
    "canonical_checksum_text",
    "parse_signature",
    "verify_checksums_signature",
    "API_LATEST",
    "API_LIST",
    "ASSET_OTHER",
    "ASSET_PORTABLE",
    "ASSET_SETUP",
    "AssetInfo",
    "CheckResult",
    "DOWNLOAD_MAX_BYTES",
    "INTERVAL_HOURS",
    "NoRelease",
    "RELEASES_PAGE",
    "REPO_NAME",
    "REPO_OWNER",
    "REPO_URL",
    "RateLimited",
    "UpdateChecker",
    "UpdateError",
    "UpdateInfo",
    "Version",
    "check",
    "classify_asset",
    "download_asset",
    "fetch_latest",
    "is_newer",
    "parse_checksums",
    "parse_version",
    "pick_asset",
    "should_check_now",
]
