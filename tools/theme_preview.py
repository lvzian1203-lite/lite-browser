#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""qt-material 独立测试窗口。

用途：在不启动整个浏览器的情况下，验证 qt-material 的四种内置主题与
常见控件（按钮 / 输入框 / 下拉框 / 复选框 / 单选框 / 菜单 / 对话框 /
进度条 / 滑块 / 表格 / 标签页）的渲染效果。

用法：
    python tools/theme_preview.py                 # 打开窗口
    python tools/theme_preview.py --offscreen     # 无界面自检（CI 用）
    python tools/theme_preview.py --screenshot out.png   # 截图保存

设计说明：
* 只依赖 qt-material 的公开 API（``apply_stylesheet`` / ``list_themes``）；
* 资源目录走 :func:`litebrowser.theming.material.resource_dir`，
  不会污染用户主目录；
* 任何主题应用失败都不会让窗口崩溃，只在状态栏显示原因。
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen" if "--offscreen" in sys.argv else "")

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QAction  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenuBar,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QSlider,
    QSpinBox,
    QTableWidget,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from litebrowser.theming import material  # noqa: E402


def build_window() -> QWidget:
    win = QWidget()
    win.setWindowTitle("qt-material 主题预览 / lite browser v1.7.8")
    win.resize(880, 720)

    root = QVBoxLayout(win)

    title = QLabel("qt-material 主题与控件预览")
    title.setStyleSheet("font-size: 16px; font-weight: bold;")
    root.addWidget(title)

    # 主题切换
    row = QHBoxLayout()
    row.addWidget(QLabel("主题："))
    combo = QComboBox()
    combo.addItems(material.PREVIEW_THEMES)
    row.addWidget(combo)
    status = QLabel("")
    row.addWidget(status, 1)
    root.addLayout(row)

    # 控件组
    box = QGroupBox("基础控件")
    inner = QVBoxLayout(box)
    inner.addWidget(QPushButton("普通按钮"))
    disabled = QPushButton("禁用按钮")
    disabled.setEnabled(False)
    inner.addWidget(disabled)
    inner.addWidget(QLineEdit("单行输入框"))
    inner.addWidget(QTextEdit("多行输入框\n第二行"))
    row2 = QHBoxLayout()
    row2.addWidget(QComboBox())
    row2.addWidget(QSpinBox())
    inner.addLayout(row2)
    inner.addWidget(QCheckBox("复选框（已勾选）"))
    inner.addWidget(QRadioButton("单选框"))
    bar = QProgressBar()
    bar.setValue(62)
    inner.addWidget(bar)
    slider = QSlider(Qt.Horizontal)
    slider.setValue(40)
    inner.addWidget(slider)
    root.addWidget(box)

    tabs = QTabWidget()
    page1 = QWidget()
    p1 = QVBoxLayout(page1)
    p1.addWidget(QLabel("标签页 1 —— 普通内容"))
    p1.addWidget(QPushButton("页内按钮"))
    p1.addStretch(1)
    tabs.addTab(page1, "标签页 1")
    table = QTableWidget(3, 3)
    for r in range(3):
        for c in range(3):
            from PySide6.QtWidgets import QTableWidgetItem

            table.setItem(r, c, QTableWidgetItem(f"R{r}C{c}"))
    tabs.addTab(table, "表格")
    root.addWidget(tabs, 1)

    # 菜单栏（放在窗口里以便截图）
    menubar = QMenuBar()
    file_menu = menubar.addMenu("文件")
    act = QAction("打开...", win)
    file_menu.addAction(act)
    file_menu.addAction("退出")
    menubar.addMenu("编辑")
    menubar.addMenu("帮助")
    root.addWidget(menubar)

    # 对话框按钮
    buttons = QHBoxLayout()
    dlg_btn = QPushButton("打开对话框")
    msg_btn = QPushButton("消息框")

    def show_dialog() -> None:
        dlg = QDialog(win)
        dlg.setWindowTitle("示例对话框")
        lay = QVBoxLayout(dlg)
        lay.addWidget(QLabel("这是一个 QT 对话框"))
        lay.addWidget(QLineEdit("对话框里的输入框"))
        ok = QPushButton("确定")
        ok.clicked.connect(dlg.accept)
        lay.addWidget(ok)
        dlg.resize(360, 180)
        dlg.exec()

    def show_message() -> None:
        QMessageBox.information(win, "消息框", "这是一条消息")

    dlg_btn.clicked.connect(show_dialog)
    msg_btn.clicked.connect(show_message)
    buttons.addWidget(dlg_btn)
    buttons.addWidget(msg_btn)
    buttons.addStretch(1)
    root.addLayout(buttons)

    def apply(name: str) -> None:
        ok = material.apply_builtin(QApplication.instance(), name)
        status.setText("已应用" if ok else "应用失败（见日志）")

    combo.currentTextChanged.connect(apply)
    win._status_label = status  # noqa: SLF001 - 截图脚本要用
    apply(combo.currentText())
    return win


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="qt-material 主题预览")
    parser.add_argument("--offscreen", action="store_true", help="无界面自检")
    parser.add_argument("--screenshot", default="", help="把窗口保存为 PNG")
    parser.add_argument("--theme", default="", help="初始主题（默认取第一个）")
    args = parser.parse_args(argv)

    if args.offscreen:
        os.environ["QT_QPA_PLATFORM"] = "offscreen"

    app = QApplication.instance() or QApplication(sys.argv[:1])

    if not material.load():
        print("qt-material 不可用：", material.reason())
        return 2

    print("可用主题数:", len(material.PREVIEW_THEMES))
    ok_count = 0
    for name in material.PREVIEW_THEMES:
        if material.apply_builtin(app, name):
            ok_count += 1
            print(f"  {name:16} QSS={len(app.styleSheet()):6} OK")
        else:
            print(f"  {name:16} FAIL")
    print(f"四种主题应用成功: {ok_count}/{len(material.PREVIEW_THEMES)}")

    if args.offscreen and not args.screenshot:
        return 0 if ok_count == len(material.PREVIEW_THEMES) else 1

    win = build_window()
    if args.theme:
        material.apply_builtin(app, args.theme)
        win._status_label.setText("已应用")  # noqa: SLF001
    win.show()
    app.processEvents()

    if args.screenshot:
        out = Path(args.screenshot)
        out.parent.mkdir(parents=True, exist_ok=True)
        pix = win.grab()
        pix.save(str(out), "PNG")
        print("截图已保存:", out, f"{pix.width()}x{pix.height()}")
        return 0

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
