"""Windows 版本识别与兼容性判定（v1.7.5 需求 2）。

为什么要单独一个模块：本程序的运行栈是 **Python 3.13 + Qt 6**，
两者都要求 Windows 10 及以上。因此在 Windows 7 / 8.1 上，
`python313.dll` / `Qt6*.dll` 在**加载阶段**就会失败——任何"应用内弹个友好提示"
的代码都来不及执行。真正有效的位置是：

* **安装程序**（C# / .NET Framework 4.x，Win7 起都能跑）在解包前检查系统；
* **便携版**附带一个只用 cmd 内建命令的检查脚本（XP 起都能跑）；
* 本模块负责：在**能跑起来**的情况下（Win10/11，或将来基于 Qt5 的旧系统构建）
  识别系统、给出支持等级、并让 `--env-report` 把结论写进诊断报告。

判定依据是内核版本号：
* 5.1 → XP；5.2 → XP x64 / Server 2003；6.0 → Vista；**6.1 → 7**；
  **6.2 → 8**；**6.3 → 8.1**；10.0 → 10（build ≥ 22000 为 11）。
"""

from __future__ import annotations

import platform
import sys
from dataclasses import dataclass

#: 支持等级
LEVEL_FULL = "full"            # 完整支持
LEVEL_LIMITED = "limited"      # 可运行但功能受限（旧系统构建）
LEVEL_UNSUPPORTED = "unsupported"  # 当前构建无法运行

#: 当前构建（Python 3.13 + Qt 6）的最低要求
MIN_BUILD_MAJOR = 10


@dataclass(frozen=True)
class WindowsVersion:
    """解析后的 Windows 版本。"""

    major: int
    minor: int
    build: int = 0
    raw: str = ""

    @property
    def os_id(self) -> str:
        """规范化系统标识：xp / vista / 7 / 8 / 8.1 / 10 / 11 / unknown。"""
        if (self.major, self.minor) == (5, 1):
            return "xp"
        if (self.major, self.minor) == (5, 2):
            return "xp64"
        if (self.major, self.minor) == (6, 0):
            return "vista"
        if (self.major, self.minor) == (6, 1):
            return "7"
        if (self.major, self.minor) == (6, 2):
            return "8"
        if (self.major, self.minor) == (6, 3):
            return "8.1"
        if self.major == 10:
            # Windows 11 的内核版本也是 10.0，用 build 号区分（22000 起）
            return "11" if self.build >= 22000 else "10"
        return "unknown"

    @property
    def display_name(self) -> str:
        return {
            "xp": "Windows XP",
            "xp64": "Windows XP x64 / Server 2003",
            "vista": "Windows Vista",
            "7": "Windows 7",
            "8": "Windows 8",
            "8.1": "Windows 8.1",
            "10": "Windows 10",
            "11": "Windows 11",
        }.get(self.os_id, self.raw or "未知系统")

    @property
    def is_legacy(self) -> bool:
        """是否属于"当前构建跑不起来"的旧系统。"""
        return self.os_id in {"xp", "xp64", "vista", "7", "8", "8.1"}

    def support_level(self) -> str:
        if self.os_id in {"xp", "xp64", "vista"}:
            return LEVEL_UNSUPPORTED
        if self.os_id in {"7", "8", "8.1"}:
            return LEVEL_LIMITED
        if self.os_id in {"10", "11"}:
            return LEVEL_FULL
        return LEVEL_UNSUPPORTED


def parse_version(text: str) -> WindowsVersion:
    """把 ``platform.version()`` 之类的字符串解析成版本对象（纯函数，可测）。"""
    raw = (text or "").strip()
    numbers: list[int] = []
    for part in raw.split("."):
        digits = ""
        for ch in part:
            if ch.isdigit():
                digits += ch
            else:
                break
        if not digits:
            break
        numbers.append(int(digits))
        if len(numbers) >= 3:
            break
    major = numbers[0] if numbers else 0
    minor = numbers[1] if len(numbers) > 1 else 0
    build = numbers[2] if len(numbers) > 2 else 0
    return WindowsVersion(major, minor, build, raw)


def current() -> WindowsVersion:
    """当前系统版本。非 Windows 返回 0.0.0。"""
    if sys.platform != "win32":
        return WindowsVersion(0, 0, 0, sys.platform)
    return parse_version(platform.version())


def support_level() -> str:
    return current().support_level()


def describe() -> str:
    """给诊断报告用的一行描述。"""
    version = current()
    level_text = {
        LEVEL_FULL: "完整支持",
        LEVEL_LIMITED: "可运行但功能受限",
        LEVEL_UNSUPPORTED: "当前构建无法运行",
    }.get(version.support_level(), "未知")
    return (
        f"{version.display_name}（内核 {version.major}.{version.minor}"
        f"{'.' + str(version.build) if version.build else ''}）→ {level_text}"
    )


def requirement_text() -> str:
    """当前构建的最低系统要求（中文，给用户看）。"""
    return (
        "本程序当前使用 Python 3.13 + Qt 6 构建，"
        "需要 Windows 10 或 Windows 11（64 位）。"
    )


def legacy_advice() -> str:
    """旧系统上该怎么办（中文，给用户与维护者看）。"""
    return (
        "Windows 7 SP1 / 8.1 可以用 Qt 5.15 + Python 3.8 的旧系统构建，"
        "但需要重新编译（把 PySide6 换成 PySide2、Qt6 枚举写法换成 Qt5 写法），"
        "并且 WebView2 运行时在 Win7 上最高只支持到 Edge 109。\n"
        "Windows XP SP3 无法运行：Qt 从 5.7 起不再支持 XP，"
        "WebView2 也从未支持 XP。"
    )


def startup_warning() -> str | None:
    """启动时若系统不满足要求，返回提示文本；满足则返回 None。"""
    version = current()
    if version.support_level() == LEVEL_FULL:
        return None
    if version.support_level() == LEVEL_UNSUPPORTED:
        return (
            f"当前系统：{version.display_name}\n\n"
            f"{requirement_text()}\n\n{legacy_advice()}"
        )
    return (
        f"当前系统：{version.display_name}（可运行但功能受限）\n\n"
        "界面与网页渲染依赖的组件在旧系统上可能不完整，"
        "视频播放、WebView2 内核相关功能可能不可用。\n\n"
        f"{legacy_advice()}"
    )
