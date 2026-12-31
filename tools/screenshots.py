"""主题截图生成器（v1.7.8 / 第七批）。

真实启动 lite browser，按四套主题逐窗口抓图，输出到 ``docs/themes/<id>/``：

    main.png       浏览器主窗口（含地址栏、标签页、工具栏、页面内容）
    settings.png   设置窗口（外观页）
    downloads.png  下载管理窗口
    controls.png   控件展示（按钮 / 输入框 / 下拉 / 复选 / 进度条 / 滑块）

截图全部来自 ``QWidget.grab()``，即程序真实渲染结果，不使用任何合成图。

用法：
    python tools/screenshots.py                # 全部四套主题
    python tools/screenshots.py --themes xp    # 只抓一套
    python tools/screenshots.py --scale 1.25   # 高 DPI 抓图
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PySide6.QtWidgets import QWidget

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT_ROOT = ROOT / "docs" / "themes"
TEST_PAGE = ROOT / "tests" / "performance" / "test_pages" / "medium.html"

WINDOW_SIZE = (1280, 800)
DIALOG_SIZE = (820, 700)
PANEL_SIZE = (760, 620)


def _pump(app, seconds: float) -> None:
    from PySide6.QtCore import QCoreApplication, QEvent

    deadline = time.perf_counter() + seconds
    while time.perf_counter() < deadline:
        app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
        time.sleep(0.02)


def _fit_on_screen(widget) -> None:
    """把窗口挪到屏幕可用区里并限制尺寸，避免截到任务栏或屏幕外。

    ``frameGeometry()`` 用的是**包含边框**的矩形；如果窗口贴着屏幕边缘，
    它可能压到 Windows 任务栏上，全屏截图再裁剪就会把任务栏一起拍进去。
    这里统一：先按 ``availableGeometry()``（已排除任务栏）收缩尺寸，
    再移到可用区左上角偏移一点的位置。
    """
    screen = widget.screen() or widget.window().screen()
    if screen is None:
        return
    avail = screen.availableGeometry()
    margin = 8
    max_w = max(640, avail.width() - margin * 2)
    max_h = max(400, avail.height() - margin * 2)
    current = widget.size()
    widget.resize(min(current.width(), max_w), min(current.height(), max_h))
    widget.move(avail.x() + margin, avail.y() + margin)


def _save(widget, path: Path, *, native: bool = False) -> None:
    """保存控件截图。

    WebView2 是**独立原生子窗口**，``QWidget.grab()`` 抓不到它渲染的页面内容
    （只会得到一块空白）；而 ``QScreen.grabWindow(winId())`` 在 DWM 合成下
    又经常返回全黑。稳妥做法是**抓整个屏幕再按窗口几何裁剪**——
    屏幕截图走的是合成结果，网页内容一定在里面。

    代价：窗口必须真的在屏幕最前面，不能被别的窗口挡住，也不能压在任务栏上
    （后者由 :func:`_fit_on_screen` 保证）。
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    if native:
        from PySide6.QtWidgets import QApplication as _App

        widget.raise_()
        widget.activateWindow()
        for _ in range(12):
            _App.processEvents()
            time.sleep(0.03)

        screen = widget.screen() or widget.window().screen()
        avail = screen.availableGeometry()
        full = screen.grabWindow(0)

        # 物理像素 / 逻辑像素 的比例（高 DPI 时 ≠ 1）
        ratio_x = full.width() / max(1, screen.geometry().width())
        ratio_y = full.height() / max(1, screen.geometry().height())

        # 关键：与**可用区**取交集，任务栏区域直接被排除
        frame = widget.window().frameGeometry().intersected(avail)
        x = max(0, int((frame.x() - screen.geometry().x()) * ratio_x))
        y = max(0, int((frame.y() - screen.geometry().y()) * ratio_y))
        w = min(full.width() - x, int(frame.width() * ratio_x))
        h = min(full.height() - y, int(frame.height() * ratio_y))
        pix = full.copy(x, y, w, h)
    else:
        pix = widget.grab()
    if pix.isNull() or not pix.save(str(path), "PNG"):
        raise SystemExit(f"保存失败：{path}")
    print(f"  {path.relative_to(ROOT)}  {pix.width()}x{pix.height()}"
          f"{'  (screen-crop)' if native else ''}")


def build_control_panel() -> "QWidget":
    """用当前主题渲染的一组控件，供各主题对照。"""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import (
        QCheckBox,
        QComboBox,
        QGroupBox,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QProgressBar,
        QPushButton,
        QRadioButton,
        QSlider,
        QSpinBox,
        QVBoxLayout,
        QWidget,
    )

    panel = QWidget()
    panel.setObjectName("xpClient")
    layout = QVBoxLayout(panel)

    title = QLabel("控件展示 · 当前主题")
    title.setStyleSheet("font-size: 15px; font-weight: bold;")
    layout.addWidget(title)

    box = QGroupBox("基础控件")
    inner = QVBoxLayout(box)
    inner.addWidget(QPushButton("普通按钮"))
    disabled = QPushButton("禁用按钮")
    disabled.setEnabled(False)
    inner.addWidget(disabled)
    inner.addWidget(QLineEdit("单行输入框"))
    row = QHBoxLayout()
    combo = QComboBox()
    combo.addItems(["下拉选项一", "下拉选项二"])
    row.addWidget(combo)
    row.addWidget(QSpinBox())
    inner.addLayout(row)
    check = QCheckBox("复选框（已勾选）")
    check.setChecked(True)
    inner.addWidget(check)
    inner.addWidget(QRadioButton("单选框"))
    bar = QProgressBar()
    bar.setValue(62)
    inner.addWidget(bar)
    slider = QSlider(Qt.Horizontal)
    slider.setValue(45)
    inner.addWidget(slider)
    layout.addWidget(box)
    layout.addStretch(1)
    return panel


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="生成四套主题的展示截图")
    parser.add_argument("--themes", default="xp,win2000,harmony,cat")
    parser.add_argument("--scale", type=float, default=1.0,
                        help="抓图缩放（>1 用于高 DPI 展示）")
    parser.add_argument("--out", default=str(OUT_ROOT))
    args = parser.parse_args(argv)

    os.environ.pop("QT_QPA_PLATFORM", None)  # 必须真实渲染，不能用 offscreen

    from PySide6.QtWidgets import QApplication

    from litebrowser import theme as theme_mod
    from litebrowser.theming import ThemeManager

    sys.path.insert(0, str(ROOT / "tests" / "performance"))
    from memory_benchmark import build_window

    from PySide6.QtWidgets import QApplication as _QA

    app = QApplication.instance() or QApplication(sys.argv[:1])
    themes = [item.strip() for item in args.themes.split(",") if item.strip()]
    out_root = Path(args.out)
    page_url = TEST_PAGE.as_uri()

    print("测试页面:", page_url)
    for theme_id in themes:
        if theme_id not in theme_mod.THEMES:
            print(f"跳过未知主题：{theme_id}")
            continue
        print(f"\n=== {theme_id} ===")
        target = out_root / theme_id

        # 每套主题都新建窗口：确保 QSS 从零应用，不受上一轮残留影响
        data_root = ROOT / "tools" / "_shot_data" / theme_id
        window = build_window("webview2", data_root)
        window.config.set("ui_theme", theme_id, save=False)
        window.theme_manager.apply(app, theme_id=theme_id)

        # 主窗口：打开测试页
        engine = window.current_engine()
        if engine is not None:
            engine.load(page_url)
        window.resize(*WINDOW_SIZE)
        _fit_on_screen(window)
        window.show()
        window.raise_()
        window.activateWindow()
        _pump(app, 5.0)
        _save(window, target / "main.png", native=True)

        # 设置窗口（外观页）
        from litebrowser.dialogs import SettingsDialog

        dialog = SettingsDialog(
            window.config, window,
            current_url=page_url,
            initial_tab=0,
            engine_id=window.engine_id,
            vault=window.vault,
            history=window.history,
            downloads=window.downloads,
        )
        dialog.resize(*DIALOG_SIZE)
        _fit_on_screen(dialog)
        dialog.show()
        _pump(app, 1.2)
        _save(dialog, target / "settings.png")
        dialog.close()
        _pump(app, 0.4)

        # 下载管理窗口
        from litebrowser.managers import DownloadManagerDialog

        dm = DownloadManagerDialog(window.downloads, window,
                                   folder_asker=window._ask_folder)
        dm.resize(760, 520)
        _fit_on_screen(dm)
        dm.show()
        _pump(app, 1.0)
        _save(dm, target / "downloads.png")
        dm.close()
        _pump(app, 0.4)

        # 控件展示
        panel = build_control_panel()
        panel.resize(*PANEL_SIZE)
        _fit_on_screen(panel)
        panel.show()
        _pump(app, 0.8)
        _save(panel, target / "controls.png")
        panel.close()

        window.close()
        _pump(app, 1.0)

    return 0


if __name__ == "__main__":
    sys.exit(main())
