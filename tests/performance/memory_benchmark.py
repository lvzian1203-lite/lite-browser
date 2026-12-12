"""内存基准测试：真实运行 lite browser，测量多标签页下的进程组内存。

设计要点（对应任务单"任务五"）：

* **真实运行**：直接构造 ``MainWindow`` 并打开真实标签页，不做任何模拟；
* **进程组统计**：主进程 + 全部子进程（含 WebView2 / QtWebEngine 的渲染进程），
  分别给出 Working Set(RSS) 与 Private Bytes；
* **可重复**：固定测试页面、固定等待时间、每档采样多次取中位数；
* **原始数据留存**：结果写 JSON，便于后续复测对比；
* **失败如实记录**：某档崩溃/超时就记下实际完成数量与原因，不编造数字。

用法::

    python tests/performance/memory_benchmark.py --engine webview2
    python tests/performance/memory_benchmark.py --engine qtwebengine --tiers 1,5,10
    python tests/performance/memory_benchmark.py --smoke          # 1 页 1 轮，验证环境

产物::

    tests/performance/results/raw_<engine>_<timestamp>.json
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

HERE = Path(__file__).resolve().parent
PAGES = HERE / "test_pages"
RESULTS = HERE / "results"

#: 引擎子进程识别（小写子串匹配）
ENGINE_MARKERS = {
    "webview2": ("msedgewebview2",),
    "qtwebengine": ("qtwebengineprocess",),
}

PAGE_FILES = {
    "simple": "simple.html",
    "medium": "medium.html",
    "complex": "complex.html",
}


# --------------------------------------------------------------------------- #
# 进程组采样
# --------------------------------------------------------------------------- #
def _proc_rows(pid: int, marker: tuple[str, ...]) -> dict:
    """采样一个进程及其全部后代，按"主进程 / 引擎 / 其它"分类。"""
    import psutil

    try:
        root = psutil.Process(pid)
    except psutil.Error as exc:
        return {"error": f"无法访问主进程 {pid}: {exc}"}

    try:
        mi = root.memory_info()
        main_rss, main_private = mi.rss, getattr(mi, "private", 0)
    except psutil.Error:
        main_rss, main_private = 0, 0

    engine_rss = 0
    other_rss = 0
    engine_procs: list[dict] = []
    other_procs: list[dict] = []

    try:
        children = root.children(recursive=True)
    except psutil.Error:
        children = []

    for child in children:
        try:
            name = (child.name() or "")
            cmi = child.memory_info()
            is_engine = any(m in name.lower() for m in marker)
            row = {"pid": child.pid, "name": name, "rss": cmi.rss,
                   "private": getattr(cmi, "private", 0)}
            if is_engine:
                engine_rss += cmi.rss
                engine_procs.append(row)
            else:
                other_rss += cmi.rss
                other_procs.append(row)
        except (psutil.Error, OSError):
            continue

    return {
        "main_rss": main_rss,
        "main_private": main_private,
        "engine_rss": engine_rss,
        "engine_procs": sorted(engine_procs, key=lambda x: -x["rss"]),
        "other_rss": other_rss,
        "other_procs": sorted(other_procs, key=lambda x: -x["rss"]),
        "total_rss": main_rss + engine_rss + other_rss,
    }


def _median_sample(pid: int, marker: tuple[str, ...], times: int = 3,
                   gap: float = 0.6) -> dict:
    """连续采样若干次，返回中位数与原始序列。"""
    samples = []
    for _ in range(times):
        samples.append(_proc_rows(pid, marker))
        time.sleep(gap)
    valid = [s for s in samples if "error" not in s]
    if not valid:
        return {"error": "采样全部失败", "raw": samples}
    result = {
        "main_rss": int(statistics.median(s["main_rss"] for s in valid)),
        "main_private": int(statistics.median(s["main_private"] for s in valid)),
        "engine_rss": int(statistics.median(s["engine_rss"] for s in valid)),
        "other_rss": int(statistics.median(s["other_rss"] for s in valid)),
        "total_rss": int(statistics.median(s["total_rss"] for s in valid)),
        "engine_process_count": int(statistics.median(
            len(s["engine_procs"]) for s in valid)),
        "other_process_count": int(statistics.median(
            len(s["other_procs"]) for s in valid)),
        "raw": [
            {k: s[k] for k in ("main_rss", "engine_rss", "other_rss", "total_rss")}
            for s in valid
        ],
    }
    return result


# --------------------------------------------------------------------------- #
# 浏览器构建
# --------------------------------------------------------------------------- #
def build_window(engine_id: str, data_root: Path):
    """按 main.py 的方式构造一个真实主窗口。"""
    from litebrowser.bookmarks import BookmarkStore
    from litebrowser.browser import MainWindow
    from litebrowser.config import Config
    from litebrowser.crypto import DataVault
    from litebrowser.downloads import DownloadManager
    from litebrowser.history import HistoryStore
    from litebrowser.netsec import SecurityManager
    from litebrowser.performance import PerformanceManager
    from litebrowser.userscripts import UserScriptStore

    data_root.mkdir(parents=True, exist_ok=True)
    config = Config()
    # 关掉会引入额外网络/磁盘活动的开关，保证测量可重复
    for key, value in (
        ("engine", engine_id),
        ("restore_session", False),
        ("update_check_auto", False),
        ("history_enabled", False),
        ("block_malicious", False),
        ("preload_links", False),
        ("suspend_background_tabs", False),
        ("ask_download_dir", False),
        ("ui_theme", "xp"),
        ("ui_mode", "light"),
    ):
        config.set(key, value, save=False)

    vault = DataVault(data_root)
    vault.initialize(allow_plain=True)
    bookmarks = BookmarkStore(vault, data_root)
    history = HistoryStore(vault, data_root)
    downloads = DownloadManager(config, vault, data_root)
    security = SecurityManager(config, data_root)
    performance = PerformanceManager(config)
    userscripts = UserScriptStore(vault, config, data_root)

    window = MainWindow(
        config,
        bookmarks,
        engine_id=engine_id,
        vault=vault,
        history=history,
        downloads=downloads,
        security=security,
        performance=performance,
        userscripts=userscripts,
    )
    downloads.folder_asker = window._ask_folder  # noqa: SLF001
    return window


def _pump(app, seconds: float) -> None:
    """在等待期间持续处理 Qt 事件，避免界面假死导致渲染停滞。

    注意：``processEvents()`` 默认**不处理** ``DeferredDelete`` 事件，
    而 ``deleteLater()`` 正是靠它触发的。不显式发送的话，关闭的标签页
    不会被真正销毁，测出来的内存会只增不减——那是测量误差，不是产品缺陷。
    """
    from PySide6.QtCore import QCoreApplication, QEvent

    deadline = time.perf_counter() + seconds
    while time.perf_counter() < deadline:
        app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
        time.sleep(0.02)


# --------------------------------------------------------------------------- #
# 单轮测试
# --------------------------------------------------------------------------- #
def run_tier(app, window, url: str, target: int, *, stabilize: float,
             sample_times: int) -> dict:
    """把标签页数量开到 ``target``，等待稳定后采样。"""
    started = time.perf_counter()
    reached = window.tabs.count()
    try:
        while window.tabs.count() < target:
            # switch=True：每开一个标签就切到前台，确保页面真的渲染过一次。
            # 只用后台标签测出来的数字几乎不随页数增长（Chromium 会节流不可见标签），
            # 无法反映"用户逐个打开标签"的真实开销。
            window.new_tab(url, switch=True)
            _pump(app, 0.45)
            reached = window.tabs.count()
    except Exception as exc:  # noqa: BLE001 - 崩溃要如实记录
        return {
            "target": target,
            "reached": reached,
            "error": f"{type(exc).__name__}: {exc}",
        }

    _pump(app, stabilize)
    info = _median_sample(os.getpid(),
                          ENGINE_MARKERS[window.engine_id],
                          times=sample_times)
    info["target"] = target
    info["reached"] = reached
    info["elapsed_s"] = round(time.perf_counter() - started, 1)
    return info


def close_extra_tabs(app, window) -> None:
    """关闭除第一个之外的所有标签页。"""
    while window.tabs.count() > 1:
        window.close_tab(window.tabs.count() - 1)
        _pump(app, 0.15)


# --------------------------------------------------------------------------- #
# 环境信息
# --------------------------------------------------------------------------- #
def environment(engine_id: str) -> dict:
    import PySide6
    from PySide6 import QtCore

    info = {
        "os": platform.platform(),
        "python": sys.version.split()[0],
        "pyside6": PySide6.__version__,
        "qt": QtCore.qVersion(),
        "engine": engine_id,
        "app_version": _app_version(),
        "cpu": platform.processor() or "unknown",
        "physical_memory_gb": round(_total_memory() / (1024 ** 3), 1),
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }
    if engine_id == "webview2":
        info["webview2_runtime"] = _webview2_version()
    else:
        info["qtwebengine"] = QtCore.qVersion()
    return info


def _app_version() -> str:
    try:
        from litebrowser.version import APP_VERSION

        return APP_VERSION
    except Exception:  # noqa: BLE001
        return "?"


def _total_memory() -> int:
    try:
        import psutil

        return psutil.virtual_memory().total
    except Exception:  # noqa: BLE001
        return 0


def _webview2_version() -> str:
    try:
        from litebrowser.wv2engine import runtime_version

        return runtime_version()
    except Exception:  # noqa: BLE001
        return "unavailable"


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="lite browser 内存基准测试")
    parser.add_argument("--engine", default="webview2",
                        choices=["webview2", "qtwebengine"])
    parser.add_argument("--tiers", default="1,5,10,20,50")
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--page", default="medium", choices=list(PAGE_FILES))
    parser.add_argument("--stabilize", type=float, default=12.0)
    parser.add_argument("--sample-times", type=int, default=3)
    parser.add_argument("--out", default=str(RESULTS))
    parser.add_argument("--smoke", action="store_true", help="1 页 1 轮快速自检")
    args = parser.parse_args(argv)

    if args.smoke:
        args.tiers = "1"
        args.repeat = 1
        args.stabilize = 4.0

    tiers = [int(item) for item in args.tiers.split(",") if item.strip()]
    page_path = PAGES / PAGE_FILES[args.page]
    if not page_path.exists():
        print("测试页面不存在:", page_path)
        return 2
    url = page_path.as_uri()

    from PySide6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication(sys.argv[:1])

    data_root = HERE / f"_bench_data_{args.engine}"
    print(f"[env] 构建 {args.engine} 窗口（数据目录 {data_root}）")
    window = build_window(args.engine, data_root)
    window.show()
    _pump(app, 4.0)

    env = environment(args.engine)
    print("[env]", json.dumps(env, ensure_ascii=False))

    idle = _median_sample(os.getpid(), ENGINE_MARKERS[args.engine],
                          times=args.sample_times)
    print(f"[idle] total={idle['total_rss']/1048576:.1f} MB "
          f"main={idle['main_rss']/1048576:.1f} MB "
          f"engine={idle['engine_rss']/1048576:.1f} MB")

    runs: list[dict] = []
    closed: dict = {}
    aborted_at: int | None = None

    for round_index in range(1, args.repeat + 1):
        print(f"\n===== 第 {round_index}/{args.repeat} 轮 =====")
        close_extra_tabs(app, window)
        _pump(app, 3.0)

        for tier in tiers:
            if aborted_at is not None:
                break
            print(f"  -> 目标 {tier} 页 …", end="", flush=True)
            result = run_tier(app, window, url, tier,
                              stabilize=args.stabilize,
                              sample_times=args.sample_times)
            result["round"] = round_index
            runs.append(result)
            if "error" in result:
                print(f" 失败（已完成 {result.get('reached')}）：{result['error']}")
                aborted_at = result.get("reached") or 0
                break
            print(f" total={result['total_rss']/1048576:.1f} MB "
                  f"(main {result['main_rss']/1048576:.1f} / "
                  f"engine {result['engine_rss']/1048576:.1f}) "
                  f"进程数={result['engine_process_count']}")

        # 每轮结束记录"全关后"的回收情况
        close_extra_tabs(app, window)
        _pump(app, 5.0)
        closed[f"round{round_index}"] = _median_sample(
            os.getpid(), ENGINE_MARKERS[args.engine], times=args.sample_times)
        print(f"  [closed] total={closed[f'round{round_index}']['total_rss']/1048576:.1f} MB")

    payload = {
        "environment": env,
        "page": {"name": args.page, "file": str(page_path), "url": url},
        "idle": idle,
        "closed": closed,
        "tiers": tiers,
        "repeat": args.repeat,
        "stabilize_s": args.stabilize,
        "runs": runs,
        "aborted_at": aborted_at,
    }

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_file = out_dir / f"raw_{args.engine}_{stamp}.json"
    out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2),
                        encoding="utf-8")
    print("\n原始数据已保存:", out_file)

    _print_summary(payload)
    window.close()
    return 0


def _print_summary(payload: dict) -> None:
    print("\n" + "=" * 78)
    print("汇总（单位 MB，进程组 RSS 之和）")
    print("-" * 78)
    print(f"{'页面数':>6} {'主进程':>10} {'引擎子进程':>12} {'其它子进程':>12} {'进程组总计':>12} {'轮数':>5}")
    for tier in payload["tiers"]:
        rows = [r for r in payload["runs"]
                if r.get("target") == tier and "error" not in r]
        if not rows:
            print(f"{tier:>6} {'—':>10} {'—':>12} {'—':>12} {'失败/未完成':>12} {0:>5}")
            continue
        avg_main = statistics.mean(r["main_rss"] for r in rows) / 1048576
        avg_eng = statistics.mean(r["engine_rss"] for r in rows) / 1048576
        avg_oth = statistics.mean(r["other_rss"] for r in rows) / 1048576
        avg_tot = statistics.mean(r["total_rss"] for r in rows) / 1048576
        print(f"{tier:>6} {avg_main:>10.1f} {avg_eng:>12.1f} {avg_oth:>12.1f} {avg_tot:>12.1f} {len(rows):>5}")
    if payload.get("aborted_at"):
        print(f"\n注意：在 {payload['aborted_at']} 页之后中止（见 runs 里的 error）")


if __name__ == "__main__":
    sys.exit(main())
