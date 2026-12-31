"""Authenticode 签名验证（v1.7.9）。

用于"下载并运行外部安装器"（如 WebView2 引导安装器）之前的把关：只认
Windows 信任链验证通过、且签发者名称符合预期的文件。

实现方式：调用系统自带的 Windows PowerShell ``Get-AuthenticodeSignature``
（它在内部使用 WinVerifyTrust，同时覆盖嵌入签名与目录（catalog）签名）。
目标路径通过环境变量传入，**不做字符串拼接**，避免命令注入。
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from .i18n import tr, trf

_CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def powershell_path() -> str:
    """优先使用系统目录里的 powershell.exe，不走 PATH 搜索。"""
    root = os.environ.get("SystemRoot") or os.environ.get("WINDIR") or r"C:\Windows"
    candidate = Path(root) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    return str(candidate) if candidate.exists() else "powershell"


def verify_authenticode(
    path: str | Path,
    *,
    publisher_contains: str = "",
    timeout: float = 30.0,
) -> tuple[bool, str]:
    """验证文件的 Authenticode 签名。

    :param publisher_contains: 非空时要求签名者主题里包含该名称（不区分大小写）。
    :return: ``(是否可信, 说明)；说明在成功时是签名者主题，失败时是原因。
    """
    if sys.platform != "win32":
        return False, tr("签名验证仅支持 Windows")
    target = Path(path)
    if not target.is_file():
        return False, tr("文件不存在")

    script = (
        "$s = Get-AuthenticodeSignature -LiteralPath $env:LITE_VERIFY_PATH;"
        "Write-Output ('STATUS=' + [string]$s.Status);"
        "if ($s.SignerCertificate) {"
        " Write-Output ('SUBJECT=' + [string]$s.SignerCertificate.Subject) }"
    )
    env = dict(os.environ)
    env["LITE_VERIFY_PATH"] = str(target)
    try:
        completed = subprocess.run(
            [
                powershell_path(),
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                script,
            ],
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
            creationflags=_CREATE_NO_WINDOW,
        )
    except subprocess.TimeoutExpired:
        return False, tr("签名验证超时")
    except Exception as exc:  # noqa: BLE001
        return False, trf("签名验证失败：{0}", exc)

    status = ""
    subject = ""
    for line in (completed.stdout or "").splitlines():
        if line.startswith("STATUS="):
            status = line.split("=", 1)[1].strip()
        elif line.startswith("SUBJECT="):
            subject = line.split("=", 1)[1].strip()
    if status != "Valid":
        return False, trf("签名无效（{0}）", status or tr("未知"))
    if publisher_contains and publisher_contains.lower() not in subject.lower():
        return False, trf("签发者不匹配：{0}", subject)
    return True, subject


__all__ = ["powershell_path", "verify_authenticode"]
