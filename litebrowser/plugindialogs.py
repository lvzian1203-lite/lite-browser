"""油猴（用户脚本）界面：脚本管理窗口 + 安装确认框。

设计要点：

* **安装前由用户决定**：确认框把脚本的名称 / 版本 / 命名空间 / 描述 /
  @match 范围 / @grant 权限全部列出来，默认按钮是「取消」；
* 管理窗口里给出**导向油猴官网（Tampermonkey）**与脚本站点（Greasy Fork）的入口，
  用户自己去找脚本，程序不预装任何脚本；
* 脚本目录可一键打开，方便手工放进 .user.js 文件。
"""

from __future__ import annotations

from typing import Callable, Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialogButtonBox,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from . import icons
from .i18n import tr, trf
from .userscripts import GREASYFORK_URL, TAMPERMONKEY_URL, UserScript, UserScriptStore
from .widgets import XPDialog


class UserScriptConfirmDialog(XPDialog):
    """询问用户是否安装某个用户脚本（默认不安装）。"""

    def __init__(self, script: UserScript, parent: QWidget | None = None) -> None:
        super().__init__(parent, title=tr("安装用户脚本？"), icon_name="info")
        self.setMinimumWidth(560)

        layout = QVBoxLayout(self.body)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        title = QLabel(trf("来自 {0} 的脚本希望安装到本浏览器：", script.display_name))
        title.setProperty("role", "heading")
        title.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        layout.addWidget(title)

        rows = [
            (tr("名称："), script.name or script.id),
            (tr("版本："), script.version or tr("未注明")),
            (tr("命名空间："), script.namespace or tr("未注明")),
            (tr("说明："), script.description or tr("未注明")),
            (tr("生效范围："), script.patterns_text),
            (tr("运行时机："), script.run_at),
            # v1.7.7：显示**实际生效**的权限，而不是原始 @grant 文本。
            # @grant none / 未声明 → 明确告诉用户"拿不到任何 GM 权限"。
            (tr("申请权限："),
             ", ".join(sorted(script.grants_effective))
             if script.grants_effective
             else tr("无（脚本拿不到任何 GM 权限，只能操作页面）")),
            (tr("可访问域名："),
             ", ".join(script.connects)
             if script.connects
             else tr("仅脚本运行页面所在的网站")),
            (tr("依赖脚本："), ", ".join(script.requires) if script.requires else tr("无")),
        ]
        info = QLabel("\n".join(f"{name}{value}" for name, value in rows))
        info.setProperty("role", "info")
        info.setWordWrap(True)
        info.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        layout.addWidget(info)

        warning = QLabel(tr(
            "提示：用户脚本可以读取和修改你打开的网页内容，也能代表你发起跨域请求。\n"
            "请只安装你信任来源的脚本；不确定的话可以先取消。"
        ))
        warning.setProperty("role", "hint")
        warning.setWordWrap(True)
        layout.addWidget(warning)

        layout.addStretch(1)
        buttons = QDialogButtonBox(self)
        self.btn_install = buttons.addButton(tr("安装此脚本(I)"), QDialogButtonBox.AcceptRole)
        self.btn_cancel = buttons.addButton(tr("取消"), QDialogButtonBox.RejectRole)
        # 默认选中「取消」：用户不确定时回车不会误装
        self.btn_cancel.setDefault(True)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def wants_install(self) -> bool:
        return self.exec() == QDialogButtonBox.AcceptRole or self.result() == 1


class UserScriptDialog(XPDialog):
    """油猴脚本管理窗口。"""

    def __init__(
        self,
        store: UserScriptStore,
        parent: QWidget | None = None,
        *,
        open_url: Optional[Callable[[str], None]] = None,
        on_changed: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(parent, title=tr("油猴脚本（用户脚本）"), icon_name="settings")
        self.setMinimumWidth(760)
        self.store = store
        self.open_url = open_url
        self.on_changed = on_changed

        layout = QVBoxLayout(self.body)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        intro = QLabel(tr(
            "用户脚本（userscript，俗称油猴脚本）是一小段 JS，可以在指定网站上自动做点什么，\n"
            "例如去掉广告位、给页面加装功能。本程序兼容 Greasemonkey / Tampermonkey 的元数据格式。\n"
            "程序不预装任何脚本，安不安装完全由你决定。"
        ))
        intro.setProperty("role", "hint")
        intro.setWordWrap(True)
        layout.addWidget(intro)

        self.tree = QTreeWidget(self.body)
        self.tree.setRootIsDecorated(False)
        self.tree.setAlternatingRowColors(True)
        self.tree.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tree.setHeaderLabels([tr("名称"), tr("版本"), tr("生效范围"), tr("状态")])
        header = self.tree.header()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Interactive)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.tree.setColumnWidth(2, 260)
        layout.addWidget(self.tree, 1)

        self.hint = QLabel("")
        self.hint.setProperty("role", "hint")
        self.hint.setWordWrap(True)
        layout.addWidget(self.hint)

        row = QHBoxLayout()
        row.setSpacing(6)
        self.btn_from_file = QPushButton(tr("从文件安装(I)..."))
        self.btn_from_url = QPushButton(tr("从网址安装(U)..."))
        self.btn_toggle = QPushButton(tr("启用/停用(A)"))
        self.btn_remove = QPushButton(tr("删除(D)"))
        self.btn_folder = QPushButton(tr("打开脚本目录(O)"))
        for button in (self.btn_from_file, self.btn_from_url, self.btn_toggle,
                       self.btn_remove, self.btn_folder):
            row.addWidget(button)
        row.addStretch(1)
        layout.addLayout(row)

        resource = QHBoxLayout()
        resource.setSpacing(6)
        self.btn_tampermonkey = QPushButton(tr("获取脚本：打开油猴官网"))
        self.btn_tampermonkey.setToolTip(TAMPERMONKEY_URL)
        self.btn_greasyfork = QPushButton(tr("浏览 Greasy Fork"))
        self.btn_greasyfork.setToolTip(GREASYFORK_URL)
        resource.addWidget(self.btn_tampermonkey)
        resource.addWidget(self.btn_greasyfork)
        resource.addStretch(1)
        close = QPushButton(tr("关闭"))
        close.clicked.connect(self.accept)
        resource.addWidget(close)
        layout.addLayout(resource)

        self.btn_from_file.clicked.connect(self._install_from_file)
        self.btn_from_url.clicked.connect(self._install_from_url)
        self.btn_toggle.clicked.connect(self._toggle)
        self.btn_remove.clicked.connect(self._remove)
        self.btn_folder.clicked.connect(self._open_folder)
        self.btn_tampermonkey.clicked.connect(lambda: self._open(TAMPERMONKEY_URL))
        self.btn_greasyfork.clicked.connect(lambda: self._open(GREASYFORK_URL))
        self.tree.itemDoubleClicked.connect(lambda *_: self._toggle())

        self.refresh()

    # -- 展示 ------------------------------------------------------------- #
    def refresh(self) -> None:
        self.tree.clear()
        scripts = self.store.all()
        for script in scripts:
            item = QTreeWidgetItem([
                script.display_name,
                script.version or "-",
                script.patterns_text,
                tr("已停用") if not script.enabled else (tr("出错") if script.error else tr("已启用")),
            ])
            item.setData(0, Qt.UserRole, script.id)
            if script.error:
                item.setToolTip(0, script.error)
            if not script.enabled:
                item.setForeground(3, Qt.gray)
            self.tree.addTopLevelItem(item)
        if scripts:
            self.hint.setText(trf("已安装 {0} 个脚本；双击可启用/停用。", len(scripts)))
        else:
            self.hint.setText(tr(
                "还没有安装任何脚本。可以点「获取脚本：打开油猴官网」去找，"
                "或用「从文件安装」导入本地的 .user.js。"
            ))
        self._update_tooltip()

    def _update_tooltip(self) -> None:
        script = self._selected()
        if script is None:
            return
        self.tree.setToolTip(
            trf("{0}\n版本：{1}\n命名空间：{2}\n说明：{3}\n生效范围：{4}",
                script.display_name, script.version or "-",
                script.namespace or "-", script.description or "-", script.patterns_text)
        )

    def _selected(self) -> Optional[UserScript]:
        item = self.tree.currentItem()
        if item is None:
            return None
        return self.store.at(str(item.data(0, Qt.UserRole) or ""))

    def _open(self, url: str) -> None:
        if self.open_url is not None:
            self.open_url(url)

    def _changed(self) -> None:
        self.refresh()
        if self.on_changed is not None:
            self.on_changed()

    # -- 操作 ------------------------------------------------------------- #
    def _install_from_file(self) -> None:
        path, _filter = QFileDialog.getOpenFileName(
            self, tr("选择用户脚本"), "",
            tr("用户脚本 (*.user.js);;JavaScript (*.js);;所有文件 (*)"),
        )
        if not path:
            return
        try:
            script = self.store.install_file(path)
        except Exception as exc:  # noqa: BLE001 - 解析失败要把原因告诉用户
            QMessageBox.warning(self, tr("安装失败"), str(exc))
            return
        self._changed()
        QMessageBox.information(
            self, tr("已安装"),
            trf("已安装并启用：{0}", script.display_name),
        )

    def _install_from_url(self) -> None:
        url, ok = QInputDialog.getText(
            self, tr("从网址安装"),
            tr("粘贴 .user.js 的地址（例如 Greasy Fork 上的安装链接）："),
        )
        if not ok or not url.strip():
            return
        try:
            script = self.store.install_url(url.strip())
        except Exception as exc:  # noqa: BLE001
            QMessageBox.warning(self, tr("安装失败"), str(exc))
            return
        self._changed()
        QMessageBox.information(
            self, tr("已安装"),
            trf("已安装并启用：{0}", script.display_name),
        )

    def _toggle(self) -> None:
        script = self._selected()
        if script is None:
            return
        self.store.set_enabled(script.id, not script.enabled)
        self._changed()

    def _remove(self) -> None:
        script = self._selected()
        if script is None:
            return
        answer = QMessageBox.question(
            self, tr("删除脚本"),
            trf("确定要删除「{0}」及其保存的数据吗？", script.display_name),
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        self.store.remove(script.id)
        self._changed()

    def _open_folder(self) -> None:
        folder = self.store.directory()
        folder.mkdir(parents=True, exist_ok=True)
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtCore import QUrl

        QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))


def ask_install(script: UserScript, parent: QWidget | None = None) -> bool:
    """弹出安装确认框并返回用户是否同意安装。"""
    dialog = UserScriptConfirmDialog(script, parent)
    return dialog.exec() == 1
