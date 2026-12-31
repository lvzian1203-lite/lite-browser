#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Release 校验清单签名工具（Ed25519）。

用法::

    python tools/sign_release.py gen    --key release-signing-key.pem
    python tools/sign_release.py sign   --key release-signing-key.pem --body 发布说明.md
    python tools/sign_release.py verify --body 发布说明.md
    python tools/sign_release.py pubkey --key release-signing-key.pem

``sign`` 会从发布说明里解析出 ``SHA256(文件名) = 哈希`` 行，按文件名排序后拼成
规范化文本 ``name=digest``（每行一条），用私钥签名，把签名块打印到标准输出：

    -----BEGIN LITE BROWSER SIGNATURE-----
    <base64>
    -----END LITE BROWSER SIGNATURE-----

把这段贴进 GitHub Release 正文即可。客户端（``litebrowser/updater.py``）用内置
公钥验证：验签不通过或没有签名块，一律拒绝下载。

**私钥只保存在发布者手里，不要提交进仓库。** 公钥以 base64 形式内嵌在
``litebrowser/updater.py`` 的 ``UPDATE_SIGNING_PUBLIC_KEY`` 常量里。
"""

from __future__ import annotations

import argparse
import base64
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from litebrowser.updater import (  # noqa: E402
    UPDATE_SIGNING_PUBLIC_KEY,
    canonical_checksum_text,
    parse_checksums,
    parse_signature,
)

SIGNATURE_BEGIN = "-----BEGIN LITE BROWSER SIGNATURE-----"
SIGNATURE_END = "-----END LITE BROWSER SIGNATURE-----"


def _load_private_key(path: Path):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    data = path.read_bytes()
    key = serialization.load_pem_private_key(data, password=None)
    if not isinstance(key, Ed25519PrivateKey):
        raise SystemExit("私钥不是 Ed25519")
    return key


def _public_b64(key) -> str:
    from cryptography.hazmat.primitives import serialization

    raw = key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return base64.b64encode(raw).decode("ascii")


def cmd_gen(args: argparse.Namespace) -> int:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    key_path = Path(args.key)
    if key_path.exists() and not args.force:
        raise SystemExit(f"私钥已存在：{key_path}（要覆盖请加 --force）")
    key = Ed25519PrivateKey.generate()
    pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    key_path.write_bytes(pem)
    try:
        import os

        os.chmod(key_path, 0o600)
    except OSError:
        pass
    print(f"私钥已写入：{key_path}（请妥善保管，不要提交进仓库）")
    print(f"公钥（base64，用于 updater.UPDATE_SIGNING_PUBLIC_KEY）：\n{_public_b64(key)}")
    return 0


def cmd_pubkey(args: argparse.Namespace) -> int:
    key = _load_private_key(Path(args.key))
    print(_public_b64(key))
    return 0


def cmd_sign(args: argparse.Namespace) -> int:
    body = Path(args.body).read_text(encoding="utf-8")
    checks = parse_checksums(body)
    if not checks:
        raise SystemExit("发布说明里没有找到 SHA256(文件名) = 哈希 行，无法签名")
    key = _load_private_key(Path(args.key))
    canonical = canonical_checksum_text(checks).encode("utf-8")
    signature = key.sign(canonical)
    print(f"已解析校验清单（{len(checks)} 项）：")
    for name in sorted(checks):
        print(f"  {name} = {checks[name]}")
    print()
    print(SIGNATURE_BEGIN)
    print(base64.b64encode(signature).decode("ascii"))
    print(SIGNATURE_END)
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    body = Path(args.body).read_text(encoding="utf-8")
    checks = parse_checksums(body)
    sig = parse_signature(body)
    pub = args.pubkey or UPDATE_SIGNING_PUBLIC_KEY
    if not checks:
        print("失败：发布说明里没有校验清单")
        return 1
    if not sig:
        print("失败：发布说明里没有签名块")
        return 1
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    try:
        key = Ed25519PublicKey.from_public_bytes(base64.b64decode(pub))
        key.verify(base64.b64decode(sig), canonical_checksum_text(checks).encode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"失败：签名校验不通过（{exc}）")
        return 1
    print(f"通过：{len(checks)} 项校验清单签名有效")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="lite browser Release 校验清单签名工具")
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("gen", help="生成新的 Ed25519 密钥对")
    gen.add_argument("--key", required=True, help="私钥保存路径（PEM）")
    gen.add_argument("--force", action="store_true", help="覆盖已有私钥")
    gen.set_defaults(func=cmd_gen)

    pub = sub.add_parser("pubkey", help="从私钥导出公钥（base64）")
    pub.add_argument("--key", required=True)
    pub.set_defaults(func=cmd_pubkey)

    sign = sub.add_parser("sign", help="对发布说明里的校验清单签名")
    sign.add_argument("--key", required=True, help="私钥 PEM 路径")
    sign.add_argument("--body", required=True, help="发布说明 Markdown 文件")
    sign.set_defaults(func=cmd_sign)

    verify = sub.add_parser("verify", help="用内置公钥（或 --pubkey）验证发布说明")
    verify.add_argument("--body", required=True)
    verify.add_argument("--pubkey", default="", help="可选：覆盖内置公钥（base64）")
    verify.set_defaults(func=cmd_verify)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
