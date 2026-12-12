"""统一主题管理（v1.7.8）。

对外只需要记住一个入口::

    from litebrowser.theming import ThemeManager

    manager = ThemeManager(config)
    manager.apply(app)                     # 按配置应用
    manager.apply(app, theme_id="harmony")  # 临时切换
    manager.available_themes()              # [(id, 名称), ...]

后端实现见 :mod:`litebrowser.theming.backend`，qt-material 集成见
:mod:`litebrowser.theming.material`。
"""

from __future__ import annotations

from .backend import (
    BACKEND_CLASSIC,
    BACKEND_MATERIAL,
    ClassicBackend,
    MaterialBackend,
    ThemeBackend,
    backend_for,
)
from .manager import ThemeManager, instance, reset_instance

__all__ = [
    "BACKEND_CLASSIC",
    "BACKEND_MATERIAL",
    "ClassicBackend",
    "MaterialBackend",
    "ThemeBackend",
    "ThemeManager",
    "backend_for",
    "instance",
    "reset_instance",
]
