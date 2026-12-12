"""Material 后端的项目覆盖层。

qt-material 的 QSS 覆盖的是**标准控件**（按钮、输入框、下拉框、标签页…）。
项目自己用 ``setObjectName`` 定制的控件（导航按钮、窗口客户区、状态栏、
书签栏、查找栏、帮助面板）它不认识，所以这些规则必须由我们补上，
否则现代主题下会出现"主体是 Material、边框和导航却是旧样式"的割裂感。

做法：从项目自己的 :func:`litebrowser.theme.stylesheet` 里**只挑出带
``#objectName`` 的规则块**，追加到 material 的样式表之后。

这样两边各管一摊，且未来在 ``theme.py`` 里新增 objectName 规则时会自动同步，
不需要在这里再维护一份。
"""

from __future__ import annotations

import re
from typing import Optional

from .. import theme as theme_mod

#: 匹配一个 CSS 规则块：选择器 { 属性 }
_BLOCK = re.compile(r"([^{}]+)\{([^{}]*)\}", re.S)
#: 注释
_COMMENT = re.compile(r"/\*.*?\*/", re.S)


def _rules(qss: str) -> list[tuple[str, str]]:
    """把 QSS 拆成 ``[(选择器, 属性体), ...]``，顺带剥掉注释。"""
    out: list[tuple[str, str]] = []
    for match in _BLOCK.finditer(qss):
        selector = _COMMENT.sub("", match.group(1)).strip()
        body = _COMMENT.sub("", match.group(2)).strip()
        if selector and body:
            out.append((selector, body))
    return out


def object_rules(spec: Optional[object] = None) -> list[tuple[str, str]]:
    """项目 QSS 中所有按 objectName 定制的规则。"""
    qss = theme_mod.stylesheet(spec or theme_mod.current())
    return [(sel, body) for sel, body in _rules(qss) if "#" in sel]


def overlay_qss(spec: Optional[object] = None) -> str:
    """生成要追加在 material 之后的覆盖样式。"""
    rules = object_rules(spec)
    if not rules:
        return ""
    header = "/* ---- lite browser 自定义控件（objectName）---- */"
    body = "\n".join(f"{sel} {{\n{prop}\n}}" for sel, prop in rules)
    return header + "\n" + body + "\n"


# --------------------------------------------------------------------------- #
# 主题特色微调
#
# material 的内置主题给的是"通用现代感"，这里只补项目想要的品牌色与观感：
# HarmonyOS 用鸿蒙蓝，哈基米用奶油/樱花粉。规则刻意保持很少，
# 目的是让 material 的布局与间距继续生效，只换颜色与圆角。
# --------------------------------------------------------------------------- #
_HARMONY_ACCENT = {
    "primary": "#007DFF",
    "primary_hover": "#0066CC",
    "primary_pressed": "#0055AA",
    "focus_border": "#007DFF",
    "surface": "#FFFFFF",
    "radius": 12,
}

_CAT_ACCENT = {
    "primary": "#F08FB0",
    "primary_hover": "#E87BA0",
    "primary_pressed": "#D9688E",
    "focus_border": "#F08FB0",
    "surface": "#FFF8F0",
    "radius": 14,
}


def _accent_qss(palette: dict) -> str:
    primary = palette["primary"]
    hover = palette["primary_hover"]
    pressed = palette["primary_pressed"]
    focus = palette["focus_border"]
    surface = palette["surface"]
    radius = palette["radius"]
    return f"""
/* ---- 主题强调色（覆盖 material 默认 primary）---- */
QPushButton {{
    border-radius: {radius}px;
    padding: 6px 16px;
}}
QPushButton:default, QPushButton[primary="true"] {{
    background: {primary};
    border: 1px solid {primary};
    color: #FFFFFF;
}}
QPushButton:default:hover, QPushButton[primary="true"]:hover {{
    background: {hover};
    border-color: {hover};
}}
QPushButton:default:pressed, QPushButton[primary="true"]:pressed {{
    background: {pressed};
    border-color: {pressed};
}}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {{
    border: 2px solid {focus};
}}
QProgressBar::chunk {{
    background: {primary};
    border-radius: {max(2, radius - 8)}px;
}}
QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
    /* material 用 image 画勾选图标，只改 background 会被图片盖住，必须同时 image: none */
    image: none;
    background: {primary};
    border: 1px solid {primary};
    border-radius: 3px;
}}
QRadioButton::indicator:checked {{
    border-radius: 7px;
}}
QRadioButton::indicator:unchecked, QCheckBox::indicator:unchecked {{
    /* 未选中态也跟随主题主色，否则会残留 material 的 secondary（teal 绿） */
    image: none;
    background: transparent;
    border: 2px solid {primary};
}}
QRadioButton::indicator:unchecked {{
    border-radius: 7px;
}}
QCheckBox::indicator:unchecked {{
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: {primary};
    border: 1px solid {primary};
    border-radius: 7px;
}}
QSlider::sub-page:horizontal {{
    background: {primary};
}}
QTabBar::tab:selected {{
    color: {primary};
    border-bottom: 2px solid {primary};
}}
QWidget#xpClient {{
    background: {surface};
}}
"""


def accent_qss(theme_id: str) -> str:
    """按主题 id 返回强调色覆盖；不认识的主题返回空串。"""
    if theme_id == "harmony":
        return _accent_qss(_HARMONY_ACCENT)
    if theme_id == "cat":
        return _accent_qss(_CAT_ACCENT)
    return ""


def full_overlay(spec: Optional[object] = None) -> str:
    """objectName 规则 + 主题强调色，一起追加到 material 之后。"""
    target = spec or theme_mod.current()
    theme_id = str(getattr(target, "id", "") or "")
    return overlay_qss(target) + accent_qss(theme_id)


__all__ = [
    "accent_qss",
    "full_overlay",
    "object_rules",
    "overlay_qss",
]
