"""统一主题管理。

对外只有一个入口 :meth:`ThemeManager.apply`：解析主题 → 选后端 → 刷到
``QApplication`` → 广播 ``changed`` 信号。

设计约束（对应任务单 3.2）：

* 切换主题**不重建**浏览器引擎、标签页、下载任务或信号槽——这里只改
  ``QApplication`` 的样式表与调色板，窗口对象本身不动；
* 主题解析与回退逻辑集中在本模块，业务窗口不再各自拼 QSS；
* 所有失败都能降级到"当前主题 + 经典后端"，不会让主程序起不来。
"""

from __future__ import annotations

import logging
from typing import Optional

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QApplication

from .. import theme as theme_mod
from . import material
from .backend import BACKEND_CLASSIC, BACKEND_MATERIAL, ClassicBackend, backend_for

log = logging.getLogger(__name__)


class ThemeManager(QObject):
    """主题注册表 + 应用入口。"""

    #: 主题已应用（携带新的 ThemeSpec）
    changed = Signal(object)
    #: 实际使用的后端发生变化（classic / material），供诊断面板显示
    backend_changed = Signal(str)

    def __init__(self, config=None, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self._config = config
        self._current_id = ""
        self._backend_id = BACKEND_CLASSIC
        self._spec = None
        # 惰性尝试加载 qt-material：失败只会让相关主题回退经典后端
        try:
            material.load()
        except Exception as exc:  # noqa: BLE001 - 加载失败不影响主流程
            log.debug("qt-material 加载异常（将使用经典后端）：%s", exc)

    # -- 注册表 ----------------------------------------------------------- #
    @staticmethod
    def available_themes() -> list[tuple[str, str]]:
        """返回 ``[(id, 显示名), ...]``，顺序与 ``theme.THEME_ORDER`` 一致。"""
        return theme_mod.theme_names()

    @staticmethod
    def default_id() -> str:
        return theme_mod.DEFAULT_THEME

    @staticmethod
    def is_known(theme_id: str) -> bool:
        return str(theme_id or "") in theme_mod.THEMES

    def backend_of(self, theme_id: str) -> str:
        """该主题**预期**走哪个后端（不代表 qt-material 一定可用）。"""
        if theme_id and material.supports(theme_id):
            return BACKEND_MATERIAL
        return BACKEND_CLASSIC

    # -- 状态 ------------------------------------------------------------- #
    @property
    def current_id(self) -> str:
        return self._current_id

    @property
    def current_spec(self):
        return self._spec if self._spec is not None else theme_mod.current()

    @property
    def backend_id(self) -> str:
        """上一次实际生效的后端。"""
        return self._backend_id

    def describe(self) -> str:
        spec = self.current_spec
        return f"{getattr(spec, 'name', '?')}（{self._backend_id}）"

    # -- 解析 ------------------------------------------------------------- #
    def resolve(self, theme_id: Optional[str] = None,
                mode: Optional[str] = None,
                accent: Optional[str] = None):
        """把（配置 / 显式参数）解析成最终的 :class:`ThemeSpec`。

        旧主题 id 会经 ``theme.REMOVED_THEMES`` 迁移，未知值回落到默认主题。
        """
        cfg = self._config
        if theme_id is None:
            theme_id = str(cfg.get("ui_theme") or "") if cfg is not None else ""
        if mode is None:
            mode = str(cfg.get("ui_mode") or "light") if cfg is not None else "light"
        if accent is None:
            accent = str(cfg.get("ui_accent") or "") if cfg is not None else ""
        return theme_mod.spec_for(theme_id, mode, accent)

    # -- 应用 ------------------------------------------------------------- #
    def apply(self, app: Optional[QApplication] = None,
              theme_id: Optional[str] = None,
              mode: Optional[str] = None,
              accent: Optional[str] = None) -> object:
        """应用主题并返回生效的 :class:`ThemeSpec`。

        失败时尽量保证"当前样式仍然可用"：Material 后端失败会回退经典后端，
        经典后端失败则保持原样式不动（至少不会白屏）。
        """
        app = app or QApplication.instance()
        spec = self.resolve(theme_id, mode, accent)
        backend = backend_for(spec)

        ok = backend.apply(app, spec)
        if not ok and backend.id != BACKEND_CLASSIC:
            log.warning("主题 %s 应用失败，回退到经典后端", getattr(spec, "id", "?"))
            ok = ClassicBackend().apply(app, spec)
            backend_id = BACKEND_CLASSIC
        elif not ok:
            log.error("经典主题 %s 应用失败，保持原样式", getattr(spec, "id", "?"))
            backend_id = BACKEND_CLASSIC
        else:
            backend_id = backend.id
            # Material 后端内部可能已经回退过，以它的真实结果为准
            if hasattr(backend, "last_backend"):
                backend_id = backend.last_backend

        if ok:
            theme_mod.set_current(spec)
            self._spec = spec
            self._current_id = str(getattr(spec, "id", "") or "")
            if backend_id != self._backend_id:
                self._backend_id = backend_id
                self.backend_changed.emit(backend_id)
            self.changed.emit(spec)
        return spec

    def apply_from_config(self, app: Optional[QApplication] = None) -> object:
        """按当前配置应用（启动与"设置已应用"走这里）。"""
        return self.apply(app)

    # -- 便捷查询 --------------------------------------------------------- #
    def is_removed(self, theme_id: str) -> bool:
        return str(theme_id or "") in theme_mod.REMOVED_THEMES

    def migration_target(self, theme_id: str) -> str:
        return theme_mod.REMOVED_THEMES.get(str(theme_id or ""), theme_mod.DEFAULT_THEME)


#: 进程内共享实例（由主程序创建并注入；测试可自行 new）
_INSTANCE: Optional[ThemeManager] = None


def instance(config=None) -> ThemeManager:
    """取（或创建）共享实例。"""
    global _INSTANCE
    if _INSTANCE is None:
        _INSTANCE = ThemeManager(config)
    elif config is not None and _INSTANCE._config is None:  # noqa: SLF001
        _INSTANCE._config = config  # noqa: SLF001
    return _INSTANCE


def reset_instance() -> None:
    """测试用：丢弃共享实例。"""
    global _INSTANCE
    _INSTANCE = None


__all__ = [
    "ThemeManager",
    "instance",
    "reset_instance",
]
