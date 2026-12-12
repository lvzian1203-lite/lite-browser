"""把 results/ 下的原始 JSON 汇总成 README 用的 Markdown 表格。

用法::

    python tests/performance/summarize.py            # 打印到标准输出
    python tests/performance/summarize.py --write    # 同时写入 SUMMARY.md

统计口径：
* 每个"页面数"档位取 **中位数** 作为代表值（对离群值不敏感）；
* 同时给出最小 / 最大，方便看出波动范围；
* 所有数值单位 MB，均为**进程组 RSS 之和**（主进程 + 所有后代进程）。
"""

from __future__ import annotations

import argparse
import json
import statistics
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"

MB = 1024 * 1024


def _latest(engine: str) -> dict | None:
    items = sorted(RESULTS.glob(f"raw_{engine}_*.json"))
    if not items:
        return None
    return json.loads(items[-1].read_text(encoding="utf-8"))


def _fmt(value: float) -> str:
    return f"{value:.0f}"


def table(payload: dict) -> str:
    env = payload["environment"]
    lines = []
    lines.append(f"### {env['engine']}")
    lines.append("")
    lines.append(
        f"引擎版本：{env.get('webview2_runtime') or env.get('qtwebengine', '—')}　"
        f"测试页面：{payload['page']['name']}（{payload['page']['file'].split(chr(92))[-1]}）"
    )
    lines.append("")
    lines.append("| 页面数 | 主进程 WS (MB) | 引擎子进程 (MB) | 进程组总计 (MB) | 最小 / 最大 | 引擎进程数 | 轮数 |")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|")
    for tier in payload["tiers"]:
        rows = [r for r in payload["runs"]
                if r.get("target") == tier and "error" not in r]
        if not rows:
            lines.append(f"| {tier} | — | — | 未完成 | — | — | 0 |")
            continue
        main_med = statistics.median(r["main_rss"] for r in rows) / MB
        eng_med = statistics.median(r["engine_rss"] for r in rows) / MB
        tot_med = statistics.median(r["total_rss"] for r in rows) / MB
        tot_min = min(r["total_rss"] for r in rows) / MB
        tot_max = max(r["total_rss"] for r in rows) / MB
        procs = statistics.median(r["engine_process_count"] for r in rows)
        lines.append(
            f"| {tier} | {_fmt(main_med)} | {_fmt(eng_med)} | {_fmt(tot_med)} | "
            f"{_fmt(tot_min)} / {_fmt(tot_max)} | {int(procs)} | {len(rows)} |"
        )

    idle = payload.get("idle") or {}
    if idle:
        lines.append("")
        lines.append(
            f"空闲基线（未开测试页）：**{_fmt(idle['total_rss'] / MB)} MB**"
            f"（主进程 {_fmt(idle['main_rss'] / MB)} / 引擎 {_fmt(idle['engine_rss'] / MB)}）"
        )
    closed = payload.get("closed") or {}
    if closed:
        vals = [v["total_rss"] / MB for v in closed.values()]
        lines.append("")
        lines.append(
            f"关闭全部标签页后（等待 5 秒）：**{_fmt(statistics.median(vals))} MB**"
            f"（{' / '.join(_fmt(v) for v in vals)}）"
        )
    if payload.get("aborted_at"):
        lines.append("")
        lines.append(f"> ⚠️ 在 {payload['aborted_at']} 页之后中止，原因见原始 JSON 的 `runs[].error`。")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--out", default=str(HERE / "SUMMARY.md"))
    args = parser.parse_args()

    out = []
    out.append("## 内存基准测试结果")
    out.append("")
    out.append(f"生成时间：{datetime.now().isoformat(timespec='seconds')}")
    out.append("")

    env_seen = None
    for engine in ("webview2", "qtwebengine"):
        payload = _latest(engine)
        if payload is None:
            out.append(f"### {engine}")
            out.append("")
            out.append("（还没有该引擎的测试数据）")
            out.append("")
            continue
        if env_seen is None:
            env_seen = payload["environment"]
            out.append("**测试环境**")
            out.append("")
            out.append(f"- 操作系统：{env_seen['os']}")
            out.append(f"- CPU：{env_seen['cpu']}")
            out.append(f"- 物理内存：{env_seen['physical_memory_gb']} GB")
            out.append(f"- Python：{env_seen['python']}　PySide6：{env_seen['pyside6']}　Qt：{env_seen['qt']}")
            out.append(f"- lite browser：{env_seen['app_version']}")
            out.append(f"- 测试时间：{env_seen['timestamp']}")
            out.append("")
        out.append(table(payload))
        out.append("")

    text = "\n".join(out)
    print(text)
    if args.write:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
        print(f"\n已写入 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
