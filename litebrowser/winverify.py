"""Authenticode 签名验证（v1.7.9）。

用于"下载并运行外部安装器"（如 WebView2 引导安装器）之前的把关：只认
Windows 信任链验证通过、且签发者名称符合预期的文件。

实现**全部走原生 API**（ctypes），不依赖 PowerShell / 子进程：

1. ``WinVerifyTrust``（``wintrust.dll``）验证签名与信任链（嵌入签名与目录签名都覆盖）；
2. ``CryptQueryObject`` + ``CryptMsgGetParam(CMSG_SIGNER_CERT_INFO_PARAM)`` +
   ``CertFindCertificateInStore`` 取出**真正签名的证书**；
3. ``CertGetNameString`` 读取该证书的显示名称，用于"签发者必须是 Microsoft"的判断。

只读已签名证书而不是"证书仓库里任意一张证书"，避免在 PKCS#7 里夹带一张
写着 Microsoft 的诱饵证书骗过名称检查。
"""

from __future__ import annotations

import ctypes
import sys
from ctypes import wintypes
from pathlib import Path

from .i18n import tr, trf

# ---- WinVerifyTrust 常量 -------------------------------------------------- #
_WTD_UI_NONE = 2
_WTD_REVOKE_NONE = 0
_WTD_CHOICE_FILE = 1
_WTD_STATEACTION_VERIFY = 1
_WTD_STATEACTION_CLOSE = 2

# ---- CryptQueryObject / CryptMsg 常量 ------------------------------------ #
_CERT_QUERY_OBJECT_FILE = 1
# 用 "任意内容类型" 让 CryptQueryObject 自己识别；实测（Win11 / Python 3.13）
# 只有 0x3FFF + 0x2 这组参数对嵌入签名的 exe 返回成功，返回的 content=10（PKCS7_SIGNED_EMBED）。
_CERT_QUERY_CONTENT_FLAG_ALL = 0x3FFF
_CERT_QUERY_FORMAT_FLAG_BINARY = 0x0002
_CMSG_SIGNER_CERT_INFO_PARAM = 7
_ENCODING = 0x00010001  # X509_ASN_ENCODING | PKCS_7_ASN_ENCODING
_CERT_FIND_SUBJECT_CERT = 0x000B0000
_CERT_NAME_SIMPLE_DISPLAY_TYPE = 4

#: 常见 HRESULT
_TRUST_E_NOSIGNATURE = 0x800B0100
_TRUST_E_SUBJECT_FORM_UNKNOWN = 0x800B0003
_TRUST_E_PROVIDER_UNKNOWN = 0x800B0001
_TRUST_E_SUBJECT_NOT_TRUSTED = 0x800B0004
_TRUST_E_EXPLICIT_DISTRUST = 0x800B0111
_CERT_E_UNTRUSTEDROOT = 0x800B0109
_CERT_E_CHAINING = 0xA000A010
_CERT_E_WRONG_USAGE = 0x800B0110

_HRESULT_TEXT = {
    _TRUST_E_NOSIGNATURE: "未签名",
    _TRUST_E_SUBJECT_FORM_UNKNOWN: "签名格式未知",
    _TRUST_E_PROVIDER_UNKNOWN: "信任提供程序未知",
    _TRUST_E_SUBJECT_NOT_TRUSTED: "签发者不受信任",
    _TRUST_E_EXPLICIT_DISTRUST: "签发者被显式不信任",
    _CERT_E_UNTRUSTEDROOT: "证书链根不受信任",
    _CERT_E_CHAINING: "证书链不完整",
    _CERT_E_WRONG_USAGE: "证书用途不符",
}


class _GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


class _WINTRUST_FILE_INFO(ctypes.Structure):
    _fields_ = [
        ("cbStruct", wintypes.DWORD),
        ("pcwszFilePath", wintypes.LPCWSTR),
        ("hFile", wintypes.HANDLE),
        ("pgKnownSubject", ctypes.c_void_p),
    ]


class _WINTRUST_DATA(ctypes.Structure):
    _fields_ = [
        ("cbStruct", wintypes.DWORD),
        ("pPolicyCallbackData", ctypes.c_void_p),
        ("pSIPClientData", ctypes.c_void_p),
        ("dwUIChoice", wintypes.DWORD),
        ("fdwRevocationChecks", wintypes.DWORD),
        ("dwUnionChoice", wintypes.DWORD),
        ("pFile", ctypes.POINTER(_WINTRUST_FILE_INFO)),
        ("dwStateAction", wintypes.DWORD),
        ("hWVTStateData", wintypes.HANDLE),
        ("pwszURLReference", wintypes.LPCWSTR),
        ("dwProvFlags", wintypes.DWORD),
        ("dwUIContext", wintypes.DWORD),
        ("pSignatureSettings", ctypes.c_void_p),
    ]


# {00AAC56B-CD44-11d0-8CC2-00C04FC295EE}
_ACTION_GENERIC_VERIFY_V2 = _GUID(
    0x00AAC56B, 0xCD44, 0x11D0,
    (ctypes.c_ubyte * 8)(0x8C, 0xC2, 0x00, 0xC0, 0x4F, 0xC2, 0x95, 0xEE),
)


def _wintrust_verify(path: Path) -> int:
    """返回 WinVerifyTrust 的 HRESULT；0 表示签名与信任链有效。"""
    wintrust = ctypes.WinDLL("wintrust", use_last_error=True)
    wintrust.WinVerifyTrust.argtypes = [
        wintypes.HWND,
        ctypes.POINTER(_GUID),
        ctypes.c_void_p,
    ]
    wintrust.WinVerifyTrust.restype = ctypes.c_long

    file_info = _WINTRUST_FILE_INFO()
    file_info.cbStruct = ctypes.sizeof(_WINTRUST_FILE_INFO)
    file_info.pcwszFilePath = str(path)
    file_info.hFile = None
    file_info.pgKnownSubject = None

    data = _WINTRUST_DATA()
    data.cbStruct = ctypes.sizeof(_WINTRUST_DATA)
    data.dwUIChoice = _WTD_UI_NONE
    data.fdwRevocationChecks = _WTD_REVOKE_NONE
    data.dwUnionChoice = _WTD_CHOICE_FILE
    data.pFile = ctypes.pointer(file_info)
    data.dwStateAction = _WTD_STATEACTION_VERIFY
    data.dwProvFlags = 0
    data.dwUIContext = 0

    result = int(wintrust.WinVerifyTrust(None, ctypes.byref(_ACTION_GENERIC_VERIFY_V2),
                                         ctypes.byref(data)))
    # 必须再调一次 CLOSE，否则 WinVerifyTrust 的状态数据会泄漏
    data.dwStateAction = _WTD_STATEACTION_CLOSE
    try:
        wintrust.WinVerifyTrust(None, ctypes.byref(_ACTION_GENERIC_VERIFY_V2),
                                ctypes.byref(data))
    except OSError:
        pass
    return result


def _signer_subject(path: Path) -> str:
    """读取**真正签名的证书**的显示名称；失败返回空串。"""
    crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
    crypt32.CryptQueryObject.argtypes = [
        wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.DWORD),
        ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.HANDLE),
        ctypes.POINTER(wintypes.HANDLE), ctypes.POINTER(ctypes.c_void_p),
    ]
    crypt32.CryptQueryObject.restype = wintypes.BOOL
    crypt32.CryptMsgGetParam.argtypes = [
        wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
        ctypes.POINTER(wintypes.DWORD),
    ]
    crypt32.CryptMsgGetParam.restype = wintypes.BOOL
    crypt32.CertFindCertificateInStore.argtypes = [
        wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD,
        ctypes.c_void_p, ctypes.c_void_p,
    ]
    crypt32.CertFindCertificateInStore.restype = ctypes.c_void_p
    crypt32.CertGetNameStringW.argtypes = [
        ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
        wintypes.LPWSTR, wintypes.DWORD,
    ]
    crypt32.CertGetNameStringW.restype = wintypes.DWORD
    crypt32.CertFreeCertificateContext.argtypes = [ctypes.c_void_p]
    crypt32.CertCloseStore.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    crypt32.CryptMsgClose.argtypes = [wintypes.HANDLE]

    h_store = wintypes.HANDLE()
    h_msg = wintypes.HANDLE()
    path_ptr = ctypes.cast(ctypes.c_wchar_p(str(path)), ctypes.c_void_p)
    ok = crypt32.CryptQueryObject(
        _CERT_QUERY_OBJECT_FILE,
        path_ptr,
        _CERT_QUERY_CONTENT_FLAG_ALL,
        _CERT_QUERY_FORMAT_FLAG_BINARY,
        0, None, None, None,
        ctypes.byref(h_store), ctypes.byref(h_msg), None,
    )
    if not ok:
        return ""
    cert_ctx = None
    try:
        size = wintypes.DWORD(0)
        if not crypt32.CryptMsgGetParam(
            h_msg, _CMSG_SIGNER_CERT_INFO_PARAM, 0, None, ctypes.byref(size)
        ) or size.value == 0:
            return ""
        cert_info = ctypes.create_string_buffer(size.value)
        if not crypt32.CryptMsgGetParam(
            h_msg, _CMSG_SIGNER_CERT_INFO_PARAM, 0, cert_info, ctypes.byref(size)
        ):
            return ""
        cert_ctx = crypt32.CertFindCertificateInStore(
            h_store, _ENCODING, 0, _CERT_FIND_SUBJECT_CERT, cert_info, None
        )
        if not cert_ctx:
            return ""
        length = crypt32.CertGetNameStringW(
            cert_ctx, _CERT_NAME_SIMPLE_DISPLAY_TYPE, 0, None, None, 0
        )
        if not length:
            return ""
        buffer = ctypes.create_unicode_buffer(length)
        crypt32.CertGetNameStringW(
            cert_ctx, _CERT_NAME_SIMPLE_DISPLAY_TYPE, 0, None, buffer, length
        )
        return buffer.value
    finally:
        if cert_ctx:
            try:
                crypt32.CertFreeCertificateContext(cert_ctx)
            except OSError:
                pass
        try:
            crypt32.CertCloseStore(h_store, 0)
        except OSError:
            pass
        try:
            crypt32.CryptMsgClose(h_msg)
        except OSError:
            pass


def verify_authenticode(
    path: str | Path,
    *,
    publisher_contains: str = "",
    timeout: float = 30.0,  # 保留参数，与旧实现兼容（本实现不启动子进程）
) -> tuple[bool, str]:
    """验证文件的 Authenticode 签名。

    :param publisher_contains: 非空时要求签名者显示名称里包含该名称（不区分大小写）。
    :return: ``(是否可信, 说明)``；成功时说明是签名者名称，失败时是原因。
    """
    del timeout
    if sys.platform != "win32":
        return False, tr("签名验证仅支持 Windows")
    target = Path(path)
    if not target.is_file():
        return False, tr("文件不存在")

    try:
        result = _wintrust_verify(target)
    except OSError as exc:
        return False, trf("签名验证失败：{0}", exc)
    if result != 0:
        reason = _HRESULT_TEXT.get(result & 0xFFFFFFFF, f"0x{result & 0xFFFFFFFF:08X}")
        return False, trf("签名无效（{0}）", reason)

    subject = ""
    try:
        subject = _signer_subject(target)
    except OSError:
        subject = ""
    if publisher_contains:
        if not subject:
            return False, trf("签名无效（{0}）", tr("无法读取签名者"))
        if publisher_contains.lower() not in subject.lower():
            return False, trf("签发者不匹配：{0}", subject)
    return True, subject


__all__ = ["verify_authenticode"]
