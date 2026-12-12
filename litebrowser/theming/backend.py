"""主题渲染后端。

两套后端，接口一致，由 :class:`ThemeManager` 选择：

* :class:`ClassicBackend` —— 项目自绘的 QSS（``theme.stylesheet``）+ QPalette。
  Windows XP / 2000 这类高拟真主题走这里，保证经典控件外观不被 Material 覆盖。
* :class:`MaterialBackend` —— 先交给 qt-material，再回退到经典实现。
  HarmonyOS / 哈基米这类现代主题走这里。

后端只负责"把样式刷到 QApplication 上"，不碰任何窗口对象，
因此切换主题**不会重建引擎、标签页或信号槽**。
"""

from __future__ import annotations

import logging
from typing import Optional

from PySide6.QtWidgets import QApplication

from .. import theme as theme_mod
from . import material

log = logging.getLogger(__name__)

BACKEND_CLASSIC = "classic"
BACKEND_MATERIAL = "material"


class ThemeBackend:
    """后端基类。"""

    id = BACKEND_CLASSIC

    def apply(self, app: Optional[QApplication], spec) -> bool:
        raise NotImplementedError


class ClassicBackend(ThemeBackend):
    """项目自绘样式：QPalette + 自定义 QSS。"""

    id = BACKEND_CLASSIC

    def apply(self, app: Optional[QApplication], spec) -> bool:
        app = app or QApplication.instance()
        if app is None:
            return False
        try:
            theme_mod.apply_palette(app, spec)
            app.setStyleSheet(theme_mod.stylesheet(spec))
        except Exception as exc:  # noqa: BLE001 - 样式失败不应让程序崩
            log.error("经典主题应用失败：%s", exc)
            return False
        return True


class MaterialBackend(ThemeBackend):
    """qt-material 优先，失败时自动回退到经典实现。"""

    id = BACKEND_MATERIAL

    def __init__(self) -> None:
        self._fallback = ClassicBackend()
        self._last_backend = BACKEND_CLASSIC

    @property
    def last_backend(self) -> str:
        """上一次实际生效的后端 id（回退后可观察）。"""
        return self._last_backend

    def apply(self, app: Optional[QApplication], spec) -> bool:
        app = app or QApplication.instance()
        if app is None:
            return False
        if material.apply_material(app, spec):
            self._last_backend = BACKEND_MATERIAL
            return True
        log.debug("主题 %s 回退到经典后端", getattr(spec, "id", "?"))
        ok = self._fallback.apply(app, spec)
        self._last_backend = BACKEND_CLASSIC
        return ok


def backend_for(spec) -> ThemeBackend:
    """按主题 id 选择后端。

    只有明确在 ``MATERIAL_THEMES`` 里登记、且 qt-material 可用的主题
    才走 Material；其余一律经典自绘（XP / 2000 必须保持原样）。
    """
    theme_id = str(getattr(spec, "id", "") or "")
    if theme_id and material.supports(theme_id):
        return MaterialBackend()
    return ClassicBackend()


__all__ = [
    "BACKEND_CLASSIC",
    "BACKEND_MATERIAL",
    "ClassicBackend",
    "MaterialBackend",
    "ThemeBackend",
    "backend_for",
]
