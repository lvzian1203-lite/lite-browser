"""qt-material 集成层。

只做四件事，且每一件都能独立失败而不影响主程序：

1. **资源目录重定向** —— qt-material 默认把 100+ 个 SVG 生成到 ``~/.qt_material``，
   在只读/受限环境下会抛 ``PermissionError``。这里重定向到程序自己的数据目录；
2. **主题映射** —— 把我们的主题 id 映射到 qt-material 的内置 xml；
3. **应用** —— 调官方 ``apply_stylesheet()`` 并叠加项目自己的调色板；
4. **失败回退** —— 任何异常都返回 ``False``，由 :class:`ThemeManager` 回退到经典自绘。

不修改 qt-material 的任何源码，只通过公开常量与公开函数控制。
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Optional

from PySide6.QtWidgets import QApplication

from .. import theme as theme_mod
from ..config import data_dir

log = logging.getLogger(__name__)

#: qt-material 是否可用（导入成功 + 四种目标主题齐全）
_AVAILABLE = False
#: 导入失败原因（供诊断面板显示）
_REASON = ""
#: 资源目录是否已重定向过
_REDIRECTED = False
#: 是否启用 qt-material 后端。
#: v1.7.8 第四批开启：HarmonyOS / 哈基米走 material 后端，
#: XP / Windows 2000 仍走完全自绘（经典控件外观不能被 Material 覆盖）。
#: 设为 False 可一键回退到全部经典自绘。
ENABLED = True

#: 我们的主题 id → (qt-material 主题文件, extra 配置)
#:
#: ``extra`` 里可以放 qt-material 支持的任何键：
#: ``primaryColor``（实测唯一能真正改主色的键）/ ``font_family`` / ``density_scale``。
MATERIAL_THEMES: dict[str, tuple[str, dict]] = {
    "harmony": (
        "light_blue.xml",
        {
            "font_family": "Microsoft YaHei UI",
            "density_scale": "0",
            # 鸿蒙蓝。qt-material 只认 primaryColor，写 primary 不会生效
            "primaryColor": "#007DFF",
        },
    ),
    "cat": (
        "light_teal.xml",
        {
            "font_family": "Microsoft YaHei UI",
            "density_scale": "0",
            # 樱花粉：把 teal 的绿色主色压掉，否则按钮/滑块会是薄荷绿
            "primaryColor": "#F08FB0",
        },
    ),
}

#: 允许用于独立测试窗口的四种 qt-material 内置主题
PREVIEW_THEMES = (
    "light_blue.xml",
    "light_teal.xml",
    "dark_blue.xml",
    "dark_teal.xml",
)


def resource_dir() -> Path:
    """qt-material 资源生成目录（跟随程序数据目录，不污染用户主目录）。"""
    return data_dir() / "qt_material"


def _redirect_resources() -> None:
    """把 qt-material 的资源目录指向 :func:`resource_dir`。

    必须**同时**改两处：

    * ``qt_material.RESOURCES_PATH`` —— 供 ``apply_stylesheet`` 读取；
    * ``qt_material.resources.generate.RESOURCES_PATH`` —— ``ResourseGenerator``
      内部用的是这个模块级全局，只改上面那个不会影响生成路径。
    """
    global _REDIRECTED
    if _REDIRECTED:
        return
    import qt_material
    import qt_material.resources.generate as generator

    target = str(resource_dir())
    qt_material.RESOURCES_PATH = target
    generator.RESOURCES_PATH = target
    _REDIRECTED = True
    log.debug("qt-material 资源目录重定向到 %s", target)


def load() -> bool:
    """尝试加载 qt-material，返回是否可用。失败不抛异常。"""
    global _AVAILABLE, _REASON
    if _AVAILABLE:
        return True
    try:
        import qt_material  # noqa: F401
        from qt_material import list_themes
    except Exception as exc:  # noqa: BLE001 - 缺依赖是正常情况
        _REASON = f"qt-material 导入失败：{exc}"
        _AVAILABLE = False
        return False

    try:
        names = set(list_themes())
    except Exception as exc:  # noqa: BLE001
        _REASON = f"list_themes() 失败：{exc}"
        _AVAILABLE = False
        return False

    missing = [item for item in PREVIEW_THEMES if item not in names]
    if missing:
        _REASON = f"qt-material 缺少内置主题：{', '.join(missing)}"
        _AVAILABLE = False
        return False

    _AVAILABLE = True
    _REASON = ""
    return True


def available() -> bool:
    return _AVAILABLE


def reason() -> str:
    """不可用时的原因（可用时为空串）。"""
    return _REASON


def supports(theme_id: str) -> bool:
    """该主题是否走 qt-material 后端（受 :data:`ENABLED` 总开关控制）。"""
    return bool(ENABLED) and _AVAILABLE and theme_id in MATERIAL_THEMES


def apply_material(app: Optional[QApplication], spec) -> bool:
    """把 qt-material 样式应用到 ``app``，成功返回 ``True``。

    调用前必须先 :func:`load`。任何异常都只记日志并返回 ``False``，
    **绝不向上抛**——主题是观感问题，不该让浏览器启动失败。
    """
    if not ENABLED or not _AVAILABLE:
        return False
    entry = MATERIAL_THEMES.get(getattr(spec, "id", ""))
    if entry is None:
        return False
    theme_file, extra = entry
    app = app or QApplication.instance()
    if app is None:
        return False

    try:
        _redirect_resources()
        from qt_material import apply_stylesheet
    except Exception as exc:  # noqa: BLE001
        log.warning("qt-material 初始化失败，回退经典主题：%s", exc)
        return False

    try:
        apply_stylesheet(app, theme=theme_file, extra=dict(extra))
    except Exception as exc:  # noqa: BLE001
        log.warning("qt-material 应用主题 %s 失败，回退经典主题：%s", theme_file, exc)
        return False

    # 追加项目自定义控件的覆盖层：material 不认识我们的 objectName
    try:
        from . import overlay

        tail = overlay.full_overlay(spec)
        if tail:
            app.setStyleSheet(app.styleSheet() + "\n" + tail)
    except Exception as exc:  # noqa: BLE001 - 覆盖层失败只影响观感
        log.warning("覆盖层生成失败（material 样式仍然生效）：%s", exc)

    # 调色板仍由项目自己的 ThemeSpec 决定：标题栏、菜单栏等自绘部分依赖它
    try:
        theme_mod.apply_palette(app, spec)
    except Exception as exc:  # noqa: BLE001
        log.debug("应用调色板失败（可忽略）：%s", exc)
    return True


def apply_builtin(app: Optional[QApplication], theme_file: str,
                  extra: Optional[dict] = None) -> bool:
    """直接应用一个 qt-material 内置主题（供独立测试窗口使用）。"""
    if not _AVAILABLE:
        return False
    app = app or QApplication.instance()
    if app is None:
        return False
    if theme_file not in PREVIEW_THEMES:
        raise ValueError(f"不支持的预览主题：{theme_file}")
    try:
        _redirect_resources()
        from qt_material import apply_stylesheet

        apply_stylesheet(app, theme=theme_file, extra=dict(extra or {}))
        return True
    except Exception as exc:  # noqa: BLE001
        log.warning("应用预览主题 %s 失败：%s", theme_file, exc)
        return False


def clear_cache() -> None:
    """删除已生成的资源目录（测试与排错用）。"""
    target = resource_dir()
    if not target.exists():
        return
    for root, dirs, files in os.walk(target, topdown=False):
        for name in files:
            try:
                os.unlink(os.path.join(root, name))
            except OSError:
                pass
        for name in dirs:
            try:
                os.rmdir(os.path.join(root, name))
            except OSError:
                pass
    try:
        os.rmdir(target)
    except OSError:
        pass


def reset() -> None:
    """重置模块级缓存状态（测试用）。"""
    global _AVAILABLE, _REASON, _REDIRECTED
    _AVAILABLE = False
    _REASON = ""
    _REDIRECTED = False


__all__ = [
    "MATERIAL_THEMES",
    "PREVIEW_THEMES",
    "apply_builtin",
    "apply_material",
    "available",
    "clear_cache",
    "load",
    "reason",
    "resource_dir",
    "supports",
]
