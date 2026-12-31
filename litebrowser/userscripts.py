"""油猴（用户脚本）支持（v1.7.5 自 1.0.test 移植并适配）。

* 解析 Greasemonkey / Tampermonkey 的 ``==UserScript==`` 元数据块；
* 支持 ``@match`` / ``@include`` / ``@exclude`` / ``@run-at`` / ``@grant`` / ``@require``；
* 生成注入脚本：内置 GM API 兼容层（GM_getValue / GM_setValue / GM_addStyle /
  GM_xmlhttpRequest / GM_openInTab / GM_notification / GM_registerMenuCommand /
  GM_setClipboard / unsafeWindow / GM_info）；
* GM 数据由宿主持久化（与书签、历史一样走加密存储），
  ``GM_xmlhttpRequest`` 由宿主发起请求，从而绕过浏览器同源限制。

脚本目录：``<数据目录>/userscripts/<脚本 ID>.user.js``
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import shutil
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional
from urllib.parse import urlsplit

from PySide6.QtCore import QObject, Signal

from .crypto import DataVault
from .i18n import tr
from .version import APP_VERSION
from . import safefetch

#: 代表脚本/宿主发请求时使用的 UA（不伪装成具体浏览器版本，避免被站点判为异常）
USERSCRIPT_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) lite browser'
#: 官方脚本站点（界面里的「获取脚本」入口）
TAMPERMONKEY_URL = 'https://www.tampermonkey.net/'
GREASYFORK_URL = 'https://greasyfork.org/'

META_BLOCK = re.compile(r"//\s*==UserScript==(.*?)//\s*==/UserScript==", re.S)
META_LINE = re.compile(r"^\s*//\s*@(\S+)\s*(.*)$", re.M)
REQUIRE_LIMIT = 512 * 1024

log = logging.getLogger(__name__)

# --------------------------------------------------------------------------- #
# 权限模型（v1.7.7）
#
# Tampermonkey 的语义：脚本能拿到哪些 ``GM_*`` 函数，完全由它声明的 ``@grant``
# 决定；没写 ``@grant`` 或写了 ``@grant none`` 的脚本**不获得任何特权 API**。
# v1.7.6 及更早版本把 ``@grant`` 解析出来却从没用于裁剪，等于所有脚本都拿到
# 全量能力（含跨域请求），这是本次要修的第二个 P0。
# --------------------------------------------------------------------------- #
#: 可以通过 @grant 申请的特权 API（顺序即注入顺序，unsafeWindow 放最前）
GRANTABLE_APIS: tuple[str, ...] = (
    "unsafeWindow",
    "GM_getValue",
    "GM_setValue",
    "GM_deleteValue",
    "GM_listValues",
    "GM_addStyle",
    "GM_log",
    "GM_setClipboard",
    "GM_notification",
    "GM_openInTab",
    "GM_registerMenuCommand",
    "GM_xmlhttpRequest",
)
#: 不涉及特权、始终注入的只读信息
ALWAYS_APIS: tuple[str, ...] = ("GM_info",)
#: 宿主侧能力 → 需要哪个 grant
CAP_STORAGE = "storage"
CAP_OPEN = "open"
CAP_MENU = "menu"
CAP_XHR = "xhr"
_CAP_REQUIRES: dict[str, tuple[str, ...]] = {
    CAP_STORAGE: ("GM_getValue", "GM_setValue", "GM_deleteValue", "GM_listValues"),
    CAP_OPEN: ("GM_openInTab",),
    CAP_MENU: ("GM_registerMenuCommand",),
    CAP_XHR: ("GM_xmlhttpRequest",),
}
_GRANT_LOOKUP = {name.lower(): name for name in GRANTABLE_APIS}


def normalize_grants(raw: object) -> set[str]:
    """把 ``@grant`` 的原始列表归一成受支持的能力集合。

    * 空 / ``None`` → 空集合（无特权，只保留 ``GM_info``）；
    * 出现 ``none``（大小写不敏感）→ 直接返回空集合，覆盖其它取值；
    * 不认识的 grant 名忽略（并记 debug 日志），不会当作"全部允许"。
    """
    if not raw:
        return set()
    items = raw if isinstance(raw, (list, tuple, set)) else [raw]
    resolved: set[str] = set()
    for item in items:
        name = str(item or "").strip()
        if not name:
            continue
        if name.lower() == "none":
            return set()
        canonical = _GRANT_LOOKUP.get(name.lower())
        if canonical:
            resolved.add(canonical)
        else:
            log.debug("忽略不支持的 @grant：%s", name)
    return resolved


# --------------------------------------------------------------------------- #
# 匹配规则
# --------------------------------------------------------------------------- #
def _glob_to_regex(pattern: str) -> str:
    escaped = re.escape(pattern)
    escaped = escaped.replace(r"\*", ".*").replace(r"\?", ".")
    return "^" + escaped + "$"


_REQUIRE_HASH = re.compile(r"#sha256=([0-9a-fA-F]{64})\s*$")


def split_require(raw: str) -> tuple[str, str]:
    """拆分 ``@require`` 的 URL 与可选的 ``#sha256=<hex>`` 校验值。

    返回 ``(url_without_fragment, sha256_lower)``；没有哈希时第二项为空串。
    """
    text = str(raw or "").strip()
    match = _REQUIRE_HASH.search(text)
    if not match:
        return text, ""
    return text[: match.start()].strip(), match.group(1).lower()


def pattern_to_regex(pattern: str) -> str:
    """把 Chrome 匹配模式 / glob / 正则写成 Python 正则字符串。"""
    pattern = (pattern or "").strip()
    if not pattern:
        return ""
    if pattern == "<all_urls>":
        return r"^(https?|file|ftp):/{1,2}.*$"
    if len(pattern) > 2 and pattern.startswith("/") and pattern.endswith("/"):
        return pattern[1:-1]

    parts = re.match(r"^(\*|https?|file|ftp)://([^/]*)(/.*)?$", pattern)
    if not parts:
        return _glob_to_regex(pattern)

    scheme, host, path = parts.group(1), parts.group(2), parts.group(3) or "/*"
    scheme_re = r"https?" if scheme == "*" else re.escape(scheme)
    if host == "*":
        host_re = r"[^/]+"
    else:
        host_re = re.escape(host).replace(r"\*", "[^/]*")
    if path == "/*":
        path_re = r"/.*"
    else:
        path_re = re.escape(path).replace(r"\*", ".*")
    return f"^{scheme_re}://{host_re}{path_re}$"


@dataclass
class UserScript:
    """一个用户脚本。"""

    id: str
    name: str = ""
    namespace: str = ""
    version: str = ""
    description: str = ""
    matches: list[str] = field(default_factory=list)
    includes: list[str] = field(default_factory=list)
    excludes: list[str] = field(default_factory=list)
    run_at: str = "document-end"
    grants: list[str] = field(default_factory=list)
    connects: list[str] = field(default_factory=list)
    requires: list[str] = field(default_factory=list)
    source: str = ""
    path: Optional[Path] = None
    enabled: bool = True
    installed_at: float = field(default_factory=time.time)
    error: str = ""

    @property
    def display_name(self) -> str:
        return self.name or self.id

    @property
    def grants_effective(self) -> set[str]:
        """实际生效的特权 API 集合（``@grant none`` / 未声明 → 空）。"""
        return normalize_grants(self.grants)

    @property
    def api_names(self) -> list[str]:
        """注入到脚本作用域的参数名列表（``GM_info`` 恒定在首位）。"""
        granted = self.grants_effective
        names = list(ALWAYS_APIS)
        names.extend(api for api in GRANTABLE_APIS if api in granted)
        return names

    def has_grant(self, *apis: str) -> bool:
        """是否拥有其中任意一个 grant。"""
        granted = self.grants_effective
        return any(api in granted for api in apis)

    def has_capability(self, capability: str) -> bool:
        """按宿主侧能力名判断（``storage`` / ``open`` / ``menu`` / ``xhr``）。"""
        return self.has_grant(*_CAP_REQUIRES.get(capability, ()))

    @property
    def patterns(self) -> list[str]:
        return list(self.matches) + list(self.includes)

    def match_regex(self) -> list[re.Pattern]:
        compiled = []
        for pattern in self.patterns:
            regex = pattern_to_regex(pattern)
            if regex:
                try:
                    compiled.append(re.compile(regex))
                except re.error:
                    continue
        return compiled

    def exclude_regex(self) -> list[re.Pattern]:
        compiled = []
        for pattern in self.excludes:
            regex = pattern_to_regex(pattern)
            if regex:
                try:
                    compiled.append(re.compile(regex))
                except re.error:
                    continue
        return compiled

    def matches_url(self, url: str) -> bool:
        if not url:
            return False
        includes = self.match_regex()
        if not includes:
            return False
        if not any(item.match(url) for item in includes):
            return False
        return not any(item.match(url) for item in self.exclude_regex())

    @property
    def patterns_text(self) -> str:
        if not self.patterns:
            return tr("（未指定 @match/@include，不会运行）")
        text = ", ".join(self.patterns[:3])
        if len(self.patterns) > 3:
            text += f" 等 {len(self.patterns)} 条"
        return text


def parse_userscript(text: str, fallback_name: str = "userscript") -> UserScript:
    """解析 .user.js 内容。"""
    text = text.replace("\r\n", "\n")
    block = META_BLOCK.search(text)
    if not block:
        raise ValueError(tr("没有找到 ==UserScript== 元数据块，不是有效的用户脚本"))

    metadata: dict[str, list[str]] = {}
    for line in META_LINE.finditer(block.group(1)):
        key = line.group(1).strip().lower()
        value = line.group(2).strip()
        metadata.setdefault(key, []).append(value)

    def first(key: str, default: str = "") -> str:
        values = metadata.get(key)
        return values[0] if values else default

    name = first("name", fallback_name)
    namespace = first("namespace")
    script_id = hashlib.sha1(
        f"{namespace}|{name}|{first('version')}".encode("utf-8")
    ).hexdigest()[:16]

    script = UserScript(
        id=script_id,
        name=name,
        namespace=namespace,
        version=first("version"),
        description=first("description"),
        matches=list(metadata.get("match", [])),
        includes=list(metadata.get("include", [])),
        excludes=list(metadata.get("exclude", [])),
        run_at=(first("run-at", "document-end") or "document-end").lower(),
        grants=list(metadata.get("grant", [])),
        connects=list(metadata.get("connect", [])),
        requires=list(metadata.get("require", [])),
        source=text,
    )
    # v1.7.7：没有 @match / @include 的脚本**不会运行**。
    # 旧版本会在这里兜底成 ``*://*/*``，等于让一个"忘了写范围"的脚本在
    # 所有网站上执行——这与 Tampermonkey 的语义相反，也放大了误装风险。
    return script


def _host_of(url: str) -> str:
    """取 URL 的 hostname（小写）；无法解析时返回空串。"""
    try:
        return (urlsplit(url or "").hostname or "").lower()
    except ValueError:
        return ""


def connect_allowed(script: UserScript, url: str, page_url: str = "") -> bool:
    """``@connect`` 白名单判定：脚本能否访问 ``url``。

    语义对齐 Tampermonkey：

    * 列出 ``*`` → 允许任何 host；
    * 列出 ``self`` → 允许脚本当前运行页面所在的 host；
    * 列出 ``*.example.com`` → 允许 ``example.com`` 及其子域；
    * 列出 ``example.com`` / ``example.com:8080`` → 精确匹配 host（端口忽略，
      端口层面的限制由 safefetch 的公网校验负责）；
    * **没有写 ``@connect``** → 只允许页面自身 host（默认拒绝跨站）。

    注意：本函数只管"目标是否在白名单"，channel 级的 SSRF 防护（拒绝
    ``file:``、内网地址、云元数据）仍由 :mod:`litebrowser.safefetch` 负责，
    两者是并联关系，缺一不可。
    """
    host = _host_of(url)
    if not host:
        return False
    page_host = _host_of(page_url)

    rules = [str(item or "").strip().lower() for item in (script.connects or [])]
    rules = [item for item in rules if item]
    if not rules:
        return bool(page_host) and host == page_host

    for rule in rules:
        if rule == "*":
            return True
        if rule == "self":
            if page_host and host == page_host:
                return True
            continue
        if rule.startswith("*."):
            suffix = rule[2:]
            if suffix and (host == suffix or host.endswith("." + suffix)):
                return True
            continue
        # 允许 "example.com:8080" / "example.com/path" 这类写法，只取 host 部分
        rule_host = rule.split("/", 1)[0].split(":", 1)[0]
        if rule_host and host == rule_host:
            return True
    return False


class UserScriptStore(QObject):
    """用户脚本集合 + GM 数据存储。"""

    changed = Signal()

    def __init__(self, vault: DataVault, config, data_dir: Path, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.vault = vault
        self.config = config
        self.data_dir = Path(data_dir)
        self.directory().mkdir(parents=True, exist_ok=True)
        self.require_dir().mkdir(parents=True, exist_ok=True)
        self.values_path = self.data_dir / "data" / "userscripts.dat"
        self.values_legacy = self.data_dir / "userscripts_values.json"
        self._scripts: list[UserScript] = []
        self._values: dict[str, dict] = {}
        #: GM_registerMenuCommand 注册的命令 {script_id: [(name, command_id)]}
        self.menu_commands: dict[str, list[tuple[str, str]]] = {}
        self.load()

    # -- 路径 ------------------------------------------------------------- #
    def directory(self) -> Path:
        return self.data_dir / "userscripts"

    def require_dir(self) -> Path:
        return self.directory() / "requires"

    def _disabled(self) -> set[str]:
        return set(self.config.get("disabled_userscripts") or [])

    def _set_disabled(self, values: set[str]) -> None:
        self.config.set("disabled_userscripts", sorted(values))

    # -- 载入 ------------------------------------------------------------- #
    def load(self) -> None:
        disabled = self._disabled()
        scripts: list[UserScript] = []
        for path in sorted(self.directory().glob("*.user.js")):
            try:
                script = parse_userscript(path.read_text(encoding="utf-8-sig"), path.stem)
            except (OSError, ValueError) as exc:
                script = UserScript(id=path.stem, name=path.stem, path=path, error=str(exc))
            script.path = path
            script.enabled = script.id not in disabled
            scripts.append(script)
        self._scripts = scripts
        self._load_values()

    def save_values(self) -> None:
        try:
            self.vault.write_text(
                json.dumps({"version": 1, "values": self._values}, ensure_ascii=False),
                self.values_path,
                self.values_legacy,
            )
        except OSError:
            pass

    def _load_values(self) -> None:
        text = self.vault.read_text(self.values_path, self.values_legacy)
        if not text:
            self._values = {}
            return
        try:
            payload = json.loads(text)
        except ValueError:
            self._values = {}
            return
        values = payload.get("values") if isinstance(payload, dict) else None
        self._values = values if isinstance(values, dict) else {}

    # -- 查询 ------------------------------------------------------------- #
    def all(self) -> list[UserScript]:
        return list(self._scripts)

    def count(self) -> int:
        return len(self._scripts)

    def at(self, script_id: str) -> Optional[UserScript]:
        for script in self._scripts:
            if script.id == script_id:
                return script
        return None

    def enabled(self) -> list[UserScript]:
        return [item for item in self._scripts if item.enabled and not item.error]

    def matching(self, url: str) -> list[UserScript]:
        return [item for item in self.enabled() if item.matches_url(url)]

    # -- 安装 / 管理 ------------------------------------------------------ #
    # -- 两阶段安装：先解析，用户确认后再落盘 ----------------------------- #
    def parse_text(self, text: str, filename: str = "script.user.js") -> UserScript:
        """只解析，不写磁盘（用于"先问用户是否安装"的流程）。"""
        return parse_userscript(text, Path(filename).stem)

    def parse_url(self, url: str, timeout: int = 20) -> UserScript:
        """只下载并解析，不写磁盘。失败抛异常，由调用方提示用户。

        v1.7.6：改走 safefetch（只允许 http/https、拒绝内网地址、限制体积），
        避免"拖一个链接进来"就能让本程序去探测内网。
        """
        result = safefetch.request(
            url,
            headers={"User-Agent": USERSCRIPT_UA},
            max_bytes=REQUIRE_LIMIT * 4,
            timeout=float(timeout),
        )
        text = result.body.decode("utf-8", errors="replace")
        name = url.split("?")[0].rstrip("/").split("/")[-1] or "script.user.js"
        if not name.endswith(".js"):
            name += ".user.js"
        return self.parse_text(text, name)

    def commit(self, script: UserScript) -> UserScript:
        """把已解析的脚本写入 userscripts/ 并启用（安装的最后一步）。"""
        target = self.directory() / f"{script.id}.user.js"
        if script.path is not None and Path(script.path).exists():
            target = Path(script.path)
        target.write_text(script.source, encoding="utf-8")
        script.path = target
        script.error = ""

        self._scripts = [item for item in self._scripts if item.id != script.id]
        script.enabled = True
        self._scripts.append(script)
        disabled = self._disabled()
        disabled.discard(script.id)
        self._set_disabled(disabled)

        self.cache_requires(script)
        self.changed.emit()
        return script

    def discard(self, script: UserScript) -> None:
        """用户放弃安装：此时还没写过任何文件，仅保留此显式语义。"""
        if script.path is not None and Path(script.path).exists():
            try:
                Path(script.path).unlink()
            except OSError:
                pass
        script.path = None

    def install_text(self, text: str, filename: str = "script.user.js") -> UserScript:
        """解析并立即安装（管理窗口里"从文件安装"用）。"""
        return self.commit(self.parse_text(text, filename))

    def install_file(self, path: Path) -> UserScript:
        path = Path(path)
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        return self.install_text(text, path.name)

    def install_url(self, url: str, timeout: int = 20) -> UserScript:
        """从网址安装用户脚本（例如 Greasy Fork 的 .user.js 链接）。"""
        return self.commit(self.parse_url(url, timeout))

    def cache_requires(self, script: UserScript) -> int:
        """下载 @require 依赖并缓存，注入时直接内联。

        v1.7.9：只接受 **HTTPS** 的 ``@require``；若 URL 带
        ``#sha256=<hex>``，下载后必须与哈希一致才会缓存（已有缓存不符则重新下载）。
        """
        count = 0
        for raw in script.requires:
            url, expected = split_require(raw)
            if not url.lower().startswith("https://"):
                log.warning("拒绝非 HTTPS 的 @require：%s", raw)
                continue
            target = self.require_dir() / f"{hashlib.sha1(url.encode()).hexdigest()[:16]}.js"
            cached_ok = target.exists()
            if cached_ok and expected:
                try:
                    cached_ok = hashlib.sha256(target.read_bytes()).hexdigest() == expected
                except OSError:
                    cached_ok = False
                if not cached_ok:
                    log.warning("已缓存的 @require 哈希不匹配，重新下载：%s", url)
            if cached_ok:
                count += 1
                continue
            try:
                result = safefetch.request(
                    url,
                    headers={"User-Agent": USERSCRIPT_UA},
                    max_bytes=REQUIRE_LIMIT,
                    timeout=20.0,
                )
                if expected and hashlib.sha256(result.body).hexdigest() != expected:
                    log.warning("@require 哈希不匹配，已拒绝缓存：%s", url)
                    continue
                target.write_bytes(result.body)
                count += 1
            except Exception:
                continue
        return count

    def set_enabled(self, script_id: str, enabled: bool) -> None:
        disabled = self._disabled()
        if enabled:
            disabled.discard(script_id)
        else:
            disabled.add(script_id)
        self._set_disabled(disabled)
        script = self.at(script_id)
        if script is not None:
            script.enabled = enabled
        self.changed.emit()

    def remove(self, script_id: str) -> bool:
        script = self.at(script_id)
        if script is None:
            return False
        if script.path is not None:
            try:
                script.path.unlink()
            except OSError:
                pass
        self._scripts = [item for item in self._scripts if item.id != script_id]
        self._values.pop(script_id, None)
        self.save_values()
        self.changed.emit()
        return True

    # -- GM 数据 ---------------------------------------------------------- #
    def values_for(self, script_id: str) -> dict:
        return dict(self._values.get(script_id) or {})

    def set_value(self, script_id: str, key: str, value) -> None:
        self._values.setdefault(script_id, {})[str(key)] = value
        self.save_values()

    def delete_value(self, script_id: str, key: str) -> None:
        store = self._values.get(script_id)
        if store and str(key) in store:
            del store[str(key)]
            self.save_values()

    # -- 注入 ------------------------------------------------------------- #
    def build_bootstrap(self, token: str = "") -> str:
        """生成注入到每个页面的引导脚本（内含按 URL 匹配的逻辑）。

        :param token: 宿主签发的随机令牌（v1.7.9）。引导脚本会把它放进每条
            GM 消息里，宿主校验通过才受理——否则任意网页只要知道脚本 id
            （它是元数据的 SHA-1，可公开推算）就能伪造 GM 请求。
        """
        blocks = []
        for script in self.enabled():
            patterns = [pattern_to_regex(item) for item in script.patterns]
            patterns = [item for item in patterns if item]
            excludes = [pattern_to_regex(item) for item in script.excludes]
            excludes = [item for item in excludes if item]

            requires = []
            for raw in script.requires:
                url, expected = split_require(raw)
                if not url.lower().startswith("https://"):
                    continue
                cached = self.require_dir() / f"{hashlib.sha1(url.encode()).hexdigest()[:16]}.js"
                if not cached.exists():
                    continue
                try:
                    data = cached.read_bytes()
                except OSError:
                    continue
                if expected and hashlib.sha256(data).hexdigest() != expected:
                    log.warning("@require 缓存与声明的哈希不符，已跳过：%s", url)
                    continue
                requires.append(data.decode("utf-8", errors="replace"))

            blocks.append(
                {
                    "id": script.id,
                    "name": script.name,
                    "version": script.version,
                    "namespace": script.namespace,
                    "description": script.description,
                    "runAt": script.run_at,
                    "includes": patterns,
                    "excludes": excludes,
                    "code": script.source,
                    "requires": requires,
                    "seed": self.values_for(script.id),
                    # v1.7.7：把该脚本**实际生效**的 grant 集合下发到页面，
                    # 由 runBlock 按它裁剪 new Function 的参数表。
                    # 这不是"提示"，而是硬约束：没授权的名字根本不会成为
                    # 脚本作用域里的变量，调用它只会得到 ReferenceError。
                    "grants": sorted(script.grants_effective),
                }
            )

        payload = json.dumps(blocks, ensure_ascii=False).replace("</", "<\\/")
        return (
            _BOOTSTRAP_JS.replace("__LB_SCRIPTS__", payload)
            .replace("__LB_VERSION__", APP_VERSION)
            .replace("__LB_TOKEN__", json.dumps(str(token or "")))
        )


# --------------------------------------------------------------------------- #
# 注入脚本模板
# --------------------------------------------------------------------------- #
_BOOTSTRAP_JS = r"""
(function () {
  if (window.__liteBrowserScriptsInstalled) { return; }
  window.__liteBrowserScriptsInstalled = true;

  var SCRIPTS = __LB_SCRIPTS__;
  // v1.7.9：令牌只存在于本闭包里；页面拿不到它，就无法伪造 GM 消息。
  var TOKEN = __LB_TOKEN__;
  // 在页面脚本运行之前把原生 postMessage 抓住并绑定：页面之后
  // 覆盖 window.chrome.webview.postMessage 也截获不到脚本发出的消息。
  var HOST_POST = null;
  try {
    if (window.chrome && window.chrome.webview && window.chrome.webview.postMessage) {
      HOST_POST = window.chrome.webview.postMessage.bind(window.chrome.webview);
    }
  } catch (e) {}
  function randomId() {
    try {
      if (window.crypto && window.crypto.getRandomValues) {
        var buf = new Uint32Array(4);
        window.crypto.getRandomValues(buf);
        var out = '';
        for (var i = 0; i < buf.length; i++) { out += buf[i].toString(16); }
        return out;
      }
    } catch (e) {}
    return String(Math.random()).slice(2) + Date.now();
  }
  var HOST = {
    send: function (message) {
      try {
        if (HOST_POST) {
          message.__lb_token = TOKEN;
          HOST_POST(JSON.stringify(message));
          return true;
        }
      } catch (e) {}
      return false;
    }
  };
  var LOCAL_PREFIX = '__lite_gm_';
  var asyncId = 0;
  var callbacks = {};
  var menus = [];

  // 宿主回包入口。**必须不可被页面覆盖**：旧版直接赋值成普通全局函数，
  // 任意网页把它替换掉就能截获其他脚本的 GM_xmlhttpRequest 响应
  // （包括本应只给脚本看的 Cookie / 内网数据）。
  function __lbGmResult(id, payload) {
    var entry = callbacks[id];
    if (!entry) { return; }
    delete callbacks[id];
    try { entry(payload); } catch (e) { console.error('[lite browser] GM 回调异常', e); }
  }

  function __lbGmMenu(scriptId, commandId) {
    for (var i = 0; i < menus.length; i++) {
      if (menus[i].scriptId === scriptId && menus[i].commandId === commandId) {
        try { menus[i].fn(); } catch (e) { console.error(e); }
        return;
      }
    }
  }

  function __lbInstallBridge(name, fn) {
    try {
      Object.defineProperty(window, name, {
        value: fn, writable: false, enumerable: false, configurable: false
      });
      return;
    } catch (e) { /* 页面上已有不可配置的同名属性 */ }
    try { window[name] = fn; } catch (e) { /* 冻结的 window，放弃 */ }
  }

  __lbInstallBridge('__lbGmResult', __lbGmResult);
  __lbInstallBridge('__lbGmMenu', __lbGmMenu);

  function localKey(scriptId, key) { return LOCAL_PREFIX + scriptId + '_' + key; }

  function makeGM(block) {
    var id = block.id;
    var seed = block.seed || {};
    var values = {};
    for (var k in seed) { if (Object.prototype.hasOwnProperty.call(seed, k)) { values[k] = seed[k]; } }
    // 兼容：宿主不可用时用 localStorage 兜底
    try {
      for (var i = 0; i < localStorage.length; i++) {
        var lk = localStorage.key(i);
        if (lk && lk.indexOf(LOCAL_PREFIX + id + '_') === 0) {
          var realKey = lk.substring((LOCAL_PREFIX + id + '_').length);
          if (!(realKey in values)) {
            try { values[realKey] = JSON.parse(localStorage.getItem(lk)); } catch (e) {}
          }
        }
      }
    } catch (e) {}

    function persist(key, value, remove) {
      var ok = HOST.send({ __lite_gm: 'value', id: id, key: key, value: value, remove: !!remove });
      if (!ok) {
        try {
          if (remove) { localStorage.removeItem(localKey(id, key)); }
          else { localStorage.setItem(localKey(id, key), JSON.stringify(value)); }
        } catch (e) {}
      }
    }

    var gm = {};
    gm.GM_info = {
      script: {
        name: block.name, namespace: block.namespace, version: block.version,
        description: block.description, matches: block.includes
      },
      scriptHandler: 'lite browser',
      version: '__LB_VERSION__'
    };
    gm.unsafeWindow = window;
    gm.GM_getValue = function (key, def) {
      return Object.prototype.hasOwnProperty.call(values, key) ? values[key] : def;
    };
    gm.GM_setValue = function (key, value) { values[key] = value; persist(key, value, false); };
    gm.GM_deleteValue = function (key) { delete values[key]; persist(key, null, true); };
    gm.GM_listValues = function () { return Object.keys(values); };
    gm.GM_addStyle = function (css) {
      var style = document.createElement('style');
      style.textContent = css;
      (document.head || document.documentElement).appendChild(style);
      return style;
    };
    gm.GM_log = function () {
      try { console.log.apply(console, ['[' + block.name + ']'].concat([].slice.call(arguments))); } catch (e) {}
    };
    gm.GM_setClipboard = function (text) {
      if (navigator.clipboard) { navigator.clipboard.writeText(String(text)); }
    };
    gm.GM_notification = function (text, title) {
      try {
        if (window.Notification && Notification.permission === 'granted') {
          new Notification(title || block.name, { body: String(text) });
        } else {
          console.log('[' + block.name + '] ' + text);
        }
      } catch (e) {}
    };
    gm.GM_openInTab = function (url, options) {
      // v1.7.7：必须带上 id，宿主才能按该脚本的 @grant 判定它有没有这个权限
      HOST.send({ __lite_gm: 'open', id: id, url: String(url), background: !!(options && options.active === false) });
      return { close: function () {} };
    };
    gm.GM_registerMenuCommand = function (name, fn) {
      var commandId = 'cmd' + (menus.length + 1);
      menus.push({ scriptId: id, commandId: commandId, name: name, fn: fn });
      HOST.send({ __lite_gm: 'menu', id: id, commandId: commandId, name: String(name) });
    };
    gm.GM_xmlhttpRequest = function (details) {
      details = details || {};
      // 请求号不可预测：页面即使能调用全局 __lbGmResult，也猜不到在途的 id
      var requestId = 'x' + randomId();
      var finished = false;
      function finish(payload) {
        if (finished) { return; }
        finished = true;
        var response = {
          readyState: 4,
          status: payload.status || 0,
          statusText: payload.statusText || '',
          responseText: payload.body || '',
          response: payload.body || '',
          finalUrl: payload.url || details.url
        };
        try {
          if (details.onload && payload.ok) { details.onload(response); }
          else if (details.onerror && !payload.ok) { details.onerror(response); }
          if (details.onloadend) { details.onloadend(response); }
        } catch (e) { console.error(e); }
      }
      if (!HOST.send({
        __lite_gm: 'xhr', id: id, requestId: requestId, details: {
          method: details.method || 'GET', url: details.url,
          headers: details.headers || {}, data: details.data || null,
          timeout: details.timeout || 20000
        }
      })) {
        // 宿主不可用：退回 fetch
        fetch(details.url, {
          method: details.method || 'GET',
          headers: details.headers || {},
          body: details.data || undefined
        }).then(function (r) {
          return r.text().then(function (t) { finish({ ok: r.ok, status: r.status, statusText: r.statusText, body: t }); });
        }).catch(function (e) { finish({ ok: false, status: 0, statusText: String(e) }); });
        return { abort: function () { finished = true; } };
      }
      callbacks[requestId] = finish;
      if (details.ontimeout) { setTimeout(function () { if (!finished) { details.ontimeout(); } }, (details.timeout || 20000) + 500); }
      return { abort: function () { finished = true; delete callbacks[requestId]; } };
    };
    return gm;
  }

  function shouldRun(block, url) {
    var ok = false;
    for (var i = 0; i < block.includes.length; i++) {
      try { if (new RegExp(block.includes[i]).test(url)) { ok = true; break; } } catch (e) {}
    }
    if (!ok) { return false; }
    for (var j = 0; j < block.excludes.length; j++) {
      try { if (new RegExp(block.excludes[j]).test(url)) { return false; } } catch (e) {}
    }
    return true;
  }

  function runBlock(block) {
    var gm;
    try { gm = makeGM(block); } catch (e) { console.error('[lite browser] 初始化失败', e); return; }
    // v1.7.7：按 @grant 裁剪注入参数。
    // GM_info 恒定可用（只读元信息）；其余 API 只有脚本显式 @grant 才会
    // 成为它的作用域变量，未授权时调用只会得到 ReferenceError。
    var ALL = ['unsafeWindow', 'GM_getValue', 'GM_setValue', 'GM_deleteValue',
               'GM_listValues', 'GM_addStyle', 'GM_log', 'GM_setClipboard',
               'GM_notification', 'GM_openInTab', 'GM_registerMenuCommand',
               'GM_xmlhttpRequest'];
    var granted = block.grants || [];
    var names = ['GM_info'];
    for (var g = 0; g < ALL.length; g++) {
      if (granted.indexOf(ALL[g]) >= 0) { names.push(ALL[g]); }
    }
    var args = names.map(function (n) { return gm[n]; });
    try {
      var body = '';
      for (var r = 0; r < block.requires.length; r++) { body += block.requires[r] + '\n;\n'; }
      body += block.code;
      var factory = new Function(names.join(','), body);
      factory.apply(window, args);
      console.log('[lite browser] 已运行用户脚本：' + block.name);
    } catch (e) {
      console.error('[lite browser] 用户脚本执行失败：' + block.name, e);
    }
  }

  function schedule(block) {
    if (!shouldRun(block, location.href)) { return; }
    var runAt = (block.runAt || 'document-end').toLowerCase();
    if (runAt === 'document-start') {
      runBlock(block);
    } else if (runAt === 'document-idle') {
      window.addEventListener('load', function () { setTimeout(function () { runBlock(block); }, 0); });
    } else {
      if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function () { runBlock(block); });
      } else {
        runBlock(block);
      }
    }
  }

  for (var i = 0; i < SCRIPTS.length; i++) { schedule(SCRIPTS[i]); }
})();
"""


# --------------------------------------------------------------------------- #
# GM 消息处理（宿主侧）
# --------------------------------------------------------------------------- #
def handle_gm_message(
    payload: dict,
    store: UserScriptStore,
    post_to_page: Callable[[str], None],
    open_tab: Optional[Callable[[str], None]] = None,
    page_url: str = "",
) -> bool:
    """处理页面发来的 GM 请求，返回是否已处理。

    **安全须知**：网页能直接调用本函数（``chrome.webview.postMessage``），
    所以每条分支都必须自己把好关。

    v1.7.6 起：

    * ``value`` / ``menu`` 只允许操作**已安装脚本**的存储（``store.at(id)`` 命中才行）；
    * ``open`` 只允许 http/https；
    * ``xhr`` 交给 :func:`_perform_request`，由 safefetch 做 SSRF 校验。

    v1.7.7 起再加一层——**按该脚本声明的 ``@grant`` 做二次鉴权**：

    * 没声明 ``GM_xmlhttpRequest`` 的脚本，即使伪造 ``xhr`` 消息也会被丢弃；
    * ``open`` / ``menu`` / ``value`` 同理，分别要求 ``GM_openInTab`` /
      ``GM_registerMenuCommand`` / 任意一个存储类 grant；
    * ``xhr`` 额外要求目标命中脚本的 ``@connect`` 白名单（未写则只允许页面自身 host）。

    页面侧的 ``runBlock`` 已经不把这些函数放进脚本作用域了，这里是**纵深防御**：
    防止页面绕过注入层、直接构造消息骗宿主。
    """
    op = payload.get("__lite_gm")
    if not op:
        return False

    script_id = str(payload.get("id") or "")
    script = store.at(script_id) if script_id else None

    def allowed(capability: str) -> bool:
        return script is not None and script.has_capability(capability)

    if op == "value":
        if not allowed(CAP_STORAGE):
            log.debug("拒绝未授权的 GM 存储操作：id=%s", script_id)
            return True
        key = str(payload.get("key") or "")
        if payload.get("remove"):
            store.delete_value(script_id, key)
        else:
            store.set_value(script_id, key, payload.get("value"))
        return True

    if op == "open":
        if not allowed(CAP_OPEN):
            log.debug("拒绝未授权的 GM_openInTab：id=%s", script_id)
            return True
        url = str(payload.get("url") or "").strip()
        if not url or open_tab is None:
            return True
        if not url.lower().startswith(("http://", "https://")):
            log.info("GM_openInTab 被拒绝（非 http/https）：%s", url)
            return True
        open_tab(url)
        return True

    if op == "menu":
        if not allowed(CAP_MENU):
            log.debug("拒绝未授权的 GM_registerMenuCommand：id=%s", script_id)
            return True
        store.menu_commands.setdefault(script_id, []).append(
            (str(payload.get("name") or "菜单命令"), str(payload.get("commandId") or ""))
        )
        return True

    if op == "xhr":
        if not allowed(CAP_XHR):
            log.debug("拒绝未授权的 GM_xmlhttpRequest：id=%s", script_id)
            return True
        request_id = str(payload.get("requestId") or "")
        details = payload.get("details") or {}
        target_url = str(details.get("url") or "")
        if script is not None and not connect_allowed(script, target_url, page_url):
            log.warning(
                "GM 跨域请求被 @connect 白名单拒绝：id=%s url=%s", script_id, target_url
            )
            _post_failure(post_to_page, request_id, target_url, "@connect 白名单不允许该目标")
            return True
        log.debug("GM 跨域请求 %s：%s %s", request_id, details.get("method"), target_url)

        def worker() -> None:
            result = _perform_request(details, script=script, page_url=page_url)
            log.debug("GM 请求完成 %s：status=%s bytes=%s", request_id,
                      result.get("status"), len(result.get("body") or ""))
            js = (
                "window.__lbGmResult && window.__lbGmResult(%s, %s);"
                % (json.dumps(request_id), json.dumps(result, ensure_ascii=False))
            )
            try:
                post_to_page(js)
            except Exception as exc:  # noqa: BLE001
                log.warning("GM 回传页面失败：%r", exc)

        threading.Thread(target=worker, daemon=True).start()
        return True

    if op == "log":
        log.info("[userscript] %s", payload.get("message"))
        return True

    return False


def _post_failure(post_to_page: Callable[[str], None], request_id: str,
                  url: str, reason: str) -> None:
    """把"请求被拒"作为一次失败回调送回页面，让脚本的 onerror 能收到。"""
    result = {"ok": False, "status": 0, "statusText": reason, "body": "", "url": url}
    js = (
        "window.__lbGmResult && window.__lbGmResult(%s, %s);"
        % (json.dumps(request_id), json.dumps(result, ensure_ascii=False))
    )
    try:
        post_to_page(js)
    except Exception as exc:  # noqa: BLE001
        log.warning("GM 回传页面失败：%r", exc)


def _perform_request(details: dict, *, script: Optional[UserScript] = None,
                     page_url: str = "") -> dict:
    """代表用户脚本发起 HTTP 请求（不受同源策略限制）。

    **安全须知**：本函数由网页侧消息触发，因此绝不能使用裸
    ``urllib.request.urlopen``——那会顺着 ``FileHandler`` 读到 ``file://``
    本地文件，并让任意网页把本程序当成内网探针。这里统一走
    :func:`litebrowser.safefetch.request`：scheme 白名单（仅 http/https）、
    全部解析地址必须是公网、TCP 钉住已校验 IP、逐跳重新校验、体积上限，
    与 Ruffle 代理共用同一套 SSRF 防护。

    v1.7.7：额外叠加 **``@connect`` 白名单**，并且对**每一次重定向**重新判定，
    避免"首跳在名单内、第二跳跳去别处"的绕过。
    """
    url = str(details.get("url") or "")
    method = str(details.get("method") or "GET").upper()
    headers = details.get("headers") or {}
    data = details.get("data")
    timeout = min(int(details.get("timeout") or 20000) / 1000.0, 60.0)

    body = None
    if data is not None:
        body = data.encode("utf-8") if isinstance(data, str) else bytes(data)

    extra = {str(k): str(v) for k, v in (headers or {}).items()}
    if not any(k.lower() == "user-agent" for k in extra):
        extra["User-Agent"] = USERSCRIPT_UA

    def _hop_check(hop_url: str) -> None:
        """每一跳（含重定向后的新目标）都要过 @connect 白名单。"""
        if script is not None and not connect_allowed(script, hop_url, page_url):
            raise safefetch.FetchError(f"@connect 白名单不允许访问 {hop_url}")

    try:
        result = safefetch.request(
            url,
            method=method,
            headers=extra,
            body=body,
            max_bytes=REQUIRE_LIMIT * 8,
            timeout=timeout,
            on_hop=_hop_check,
        )
        raw = result.body
        charset = ""
        for key, value in result.headers.items():
            if key.lower() == "content-type" and "charset=" in value.lower():
                charset = value.lower().split("charset=", 1)[1].split(";", 1)[0].strip()
        try:
            text = raw.decode(charset or "utf-8", errors="replace")
        except LookupError:
            text = raw.decode("utf-8", errors="replace")
        return {
            "ok": 200 <= result.status < 400,
            "status": result.status,
            "statusText": "",
            "body": text,
            "url": result.final_url,
        }
    except safefetch.FetchError as exc:
        # 被安全策略拒绝（file: / 私网地址 / 体积超限 …）一律按失败返回
        log.info("GM 请求被拒绝：%s -> %s", url, exc)
        return {"ok": False, "status": 0, "statusText": str(exc), "body": "", "url": url}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "status": 0, "statusText": str(exc), "body": "", "url": url}
