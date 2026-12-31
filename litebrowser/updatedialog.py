"""更新对话框。

只做"展示 + 下载 + 校验"，**不执行、不提权、不安装**：

* 下载在后台线程进行，进度通过 Qt 信号回到界面，不阻塞 UI；
* 下载完成后按 Release 正文里的可信 SHA-256 校验，结果如实显示；
* 校验失败的文件在 :func:`download_asset` 里已经被删除；
* 用户能做的最后一件事是"打开所在文件夹"，剩下的交给用户自己。
"""

from __future__ import annotations

import logging
import tempfile
import threading
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QObject, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QFont
from PySide6.QtWidgets import (
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from .i18n import tr, trf
from .updater import (
    ASSET_PORTABLE,
    ASSET_SETUP,
    CheckResult,
    UpdateError,
    download_asset,
)
from .widgets import XPDialog

log = logging.getLogger(__name__)

UPDATE_DIR_NAME = "lite-browser-update"


def update_dir() -> Path:
    """下载落脚点：系统临时目录下的固定子目录。"""
    path = Path(tempfile.gettempdir()) / UPDATE_DIR_NAME
    path.mkdir(parents=True, exist_ok=True)
    return path


class _DownloadBridge(QObject):
    """把后台线程的进度/结果安全地送回主线程。"""

    progress = Signal(int, int)
    finished = Signal(bool, str, str)     # ok, message, path


class UpdateDialog(XPDialog):
    """显示一次检查的结果，并提供受控下载。"""

    def __init__(self, result: CheckResult, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent, title=tr("检查更新"), icon_name="globe")
        self.setMinimumWidth(620)
        self.result = result
        self._bridge = _DownloadBridge(self)
        self._bridge.progress.connect(self._on_progress)
        self._bridge.finished.connect(self._on_finished)
        self._downloaded: Optional[Path] = None
        self._downloading = False

        layout = QVBoxLayout(self.body)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        headline = tr("发现新版本 {0}") if result.update_available else tr("已是最新版本")
        title = QLabel(headline.format(str(result.latest.version)) if result.update_available
                       else trf("当前已是最新版本（{0}）", str(result.current)))
        title.setProperty("role", "heading")
        layout.addWidget(title)

        rows = [
            (tr("当前版本："), str(result.current)),
            (tr("最新版本："), str(result.latest.version)),
            (tr("发布时间："), result.latest.published_at or tr("未注明")),
        ]
        if result.asset is not None:
            kind = tr("安装程序") if result.asset.kind == ASSET_SETUP else (
                tr("便携版") if result.asset.kind == ASSET_PORTABLE else tr("其它文件")
            )
            size_mb = result.asset.size / (1024 * 1024) if result.asset.size else 0
            rows.append((tr("下载文件："), trf("{0}（{1}，{2:.1f} MB）", result.asset.name, kind, size_mb)))
        info = QLabel("\n".join(f"{name}{value}" for name, value in rows))
        info.setProperty("role", "info")
        info.setWordWrap(True)
        layout.addWidget(info)

        notes_label = QLabel(tr("更新日志："))
        layout.addWidget(notes_label)
        notes = QTextBrowser()
        notes.setPlainText(result.latest.body or tr("（本次发布没有填写说明）"))
        notes.setMinimumHeight(180)
        notes.setOpenExternalLinks(False)
        layout.addWidget(notes, 1)

        # 校验状态（v1.7.9：清单必须通过发布者 Ed25519 签名验证才允许下载）
        if result.verified_manifest:
            sha_text = trf("校验值：已通过发布者签名验证（{0}…）", result.expected_sha256[:16])
            sha_role = "info"
        elif result.expected_sha256:
            sha_text = tr("校验值：清单未通过发布者签名验证（可能被篡改），已禁止下载")
            sha_role = "error"
        else:
            sha_text = tr("校验值：发布说明里没有提供，已禁止下载")
            sha_role = "hint"
        self.lbl_sha = QLabel(sha_text)
        self.lbl_sha.setProperty("role", sha_role)
        self.lbl_sha.setWordWrap(True)
        layout.addWidget(self.lbl_sha)

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setVisible(False)
        layout.addWidget(self.bar)

        self.lbl_status = QLabel(tr("尚未开始下载"))
        self.lbl_status.setProperty("role", "hint")
        self.lbl_status.setWordWrap(True)
        layout.addWidget(self.lbl_status)

        buttons = QDialogButtonBox(self)
        self.btn_download = buttons.addButton(tr("下载并校验(&D)"), QDialogButtonBox.ActionRole)
        self.btn_folder = buttons.addButton(tr("打开所在文件夹(&O)"), QDialogButtonBox.ActionRole)
        self.btn_page = buttons.addButton(tr("打开发布页(&R)"), QDialogButtonBox.ActionRole)
        self.btn_close = buttons.addButton(tr("关闭"), QDialogButtonBox.RejectRole)
        self.btn_download.clicked.connect(self.start_download)
        self.btn_folder.clicked.connect(self.open_folder)
        self.btn_page.clicked.connect(self.open_release_page)
        self.btn_close.clicked.connect(self.reject)

        if result.asset is None:
            self.btn_download.setEnabled(False)
            self.lbl_status.setText(tr("该版本没有可用的安装包，请到发布页手动下载。"))
        if not result.update_available:
            self.btn_download.setEnabled(False)
        if not result.verified_manifest:
            self.btn_download.setEnabled(False)
            if result.asset is not None:
                self.lbl_status.setText(
                    tr("更新清单未通过发布者签名验证，已禁止下载；可打开发布页手动核对。")
                )
        self.btn_folder.setEnabled(False)
        layout.addWidget(buttons)

    # -- 动作 ------------------------------------------------------------- #
    def start_download(self) -> None:
        if self._downloading or self.result.asset is None:
            return
        asset = self.result.asset
        self._downloading = True
        self.btn_download.setEnabled(False)
        self.bar.setVisible(True)
        self.bar.setRange(0, 0)          # 未知总量时显示忙碌态
        self.lbl_status.setText(trf("正在下载 {0} …", asset.name))

        dest = update_dir() / asset.name
        expected = self.result.expected_sha256
        bridge = self._bridge

        def worker() -> None:
            try:
                path = download_asset(
                    asset.url,
                    dest,
                    expected,
                    signature_valid=bool(self.result.signature_valid),
                    progress=lambda done, total: bridge.progress.emit(done, total),
                )
            except UpdateError as exc:
                bridge.finished.emit(False, str(exc), "")
            except Exception as exc:  # noqa: BLE001 - 兜底，别让线程静默死掉
                log.exception("更新下载出现未预期错误")
                bridge.finished.emit(False, str(exc), "")
            else:
                bridge.finished.emit(True, "", str(path))

        threading.Thread(target=worker, name="update-download", daemon=True).start()

    def _on_progress(self, done: int, total: int) -> None:
        if total > 0:
            self.bar.setRange(0, 100)
            self.bar.setValue(min(100, int(done * 100 / total)))
            self.lbl_status.setText(
                trf("正在下载：{0:.1f} / {1:.1f} MB", done / 1048576, total / 1048576)
            )
        else:
            self.lbl_status.setText(trf("正在下载：{0:.1f} MB", done / 1048576))

    def _on_finished(self, ok: bool, message: str, path: str) -> None:
        self._downloading = False
        self.bar.setRange(0, 100)
        if ok:
            self.bar.setValue(100)
            self._downloaded = Path(path) if path else None
            if self.result.verified_manifest:
                self.lbl_status.setText(
                    tr("下载完成，SHA-256 校验通过。文件保存在：\n") + path
                )
            else:
                self.lbl_status.setText(
                    tr("下载完成，但发布说明没有提供校验值，无法验证完整性。文件保存在：\n") + path
                )
            self.btn_folder.setEnabled(True)
            self.btn_download.setEnabled(False)
        else:
            self.bar.setValue(0)
            self.lbl_status.setText(trf("下载失败：{0}", message))
            self.btn_download.setEnabled(self.result.update_available and self.result.asset is not None)

    def open_folder(self) -> None:
        target = self._downloaded or update_dir()
        folder = target if target.is_dir() else target.parent
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))

    def open_release_page(self) -> None:
        # 只打开本仓库的 https 页面：API 返回值不再原样交给系统壳
        url = str(self.result.latest.html_url or "")
        if not url.lower().startswith("https://github.com/lvzian1203-lite/lite-browser/"):
            url = "https://github.com/lvzian1203-lite/lite-browser/releases"
        QDesktopServices.openUrl(QUrl(url))


class UpdateAvailableDialog:
    """构造一个"有新版本"的轻量提示（不下载，只引导到详情对话框）。"""

    @staticmethod
    def summary(result: CheckResult) -> str:
        return trf(
            "当前版本 {0}，最新版本 {1}。",
            str(result.current),
            str(result.latest.version),
        )


__all__ = [
    "UPDATE_DIR_NAME",
    "UpdateAvailableDialog",
    "UpdateDialog",
    "update_dir",
]
