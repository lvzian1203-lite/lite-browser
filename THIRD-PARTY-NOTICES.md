# 第三方组件声明 / Third-Party Notices

lite browser 自身以 **MIT** 许可发布（见 `LICENSE`）。本文件登记程序内置的
第三方组件、其版本、许可证与原始版权声明出处。

lite browser itself is released under the **MIT** licence (see `LICENSE`).
This file lists the third-party components bundled with the program, their
versions, licences, and where the original copyright notices can be found.

> 修订日期 / Last updated：2026-12-12（v1.7.8）

---

## 1. qt-material

| 项目 / Item | 值 / Value |
| --- | --- |
| 名称 | qt-material |
| 官方仓库 | <https://github.com/dunderlab/qt-material> |
| 文档 | <https://qt-material.readthedocs.io/en/latest/> |
| 版本 | **2.17** |
| 许可证 | **BSD-2-Clause** |
| 用途 | HarmonyOS / 哈基米两套现代主题的基础控件样式（按钮、输入框、下拉框、标签页等） |
| 修改情况 | **未修改源码**。仅通过公开常量 `RESOURCES_PATH` 把资源生成目录重定向到程序数据目录，并在其样式表之后追加项目自己的覆盖层 |
| PyPI | <https://pypi.org/project/qt-material/> |

### BSD-2-Clause 许可证原文

```
Copyright (c) 2018-2024, Yeison Cardona
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

> 打包后完整许可证随程序位于 `_internal/qt_material/`（PyInstaller hook 会收集
> `themes/`、`fonts/`、`resources/`、`material.qss.template`）。

---

## 2. Ruffle（内置 Flash 运行时）

| 项目 / Item | 值 / Value |
| --- | --- |
| 名称 | Ruffle |
| 官方仓库 | <https://github.com/ruffle-rs/ruffle> |
| 版本 | **0.6.0**（`lib/ruffle/`，裁剪为 14.1 MB，只保留运行需要的 core 与 wasm） |
| 许可证 | **MIT / Apache-2.0 双许可** |
| 用途 | 在 WebView2 内核里运行 Flash 内容（WebAssembly 实现，无需插件、无广告） |
| 修改情况 | **未修改源码**。只做了体积裁剪（删除未使用的语言包与多余 core 变体） |
| 许可证文件 | `lib/ruffle/LICENSE_MIT`、`lib/ruffle/LICENSE_APACHE`（随程序一同分发） |

### 兼容性说明（重要）

Ruffle 只提供**一定程度**的 Flash 内容兼容能力。**Flash 游戏仅有极小概率能够
正常运行**；本功能不保证 Flash 游戏可用，不能视为完整的 Flash 游戏支持方案。
详见 README「Flash 内容兼容」一节。

---

## 3. psutil

| 项目 / Item | 值 / Value |
| --- | --- |
| 名称 | psutil（python-psutil） |
| 官方仓库 | <https://github.com/giampaolo/psutil> |
| 版本 | **7.2.2** |
| 许可证 | **BSD-3-Clause** |
| 用途 | 内存基准测试（`tests/performance/memory_benchmark.py`）统计进程组内存 |
| 修改情况 | 未修改 |
| 是否随程序分发 | **否**，仅测试期依赖 |

---

## 4. PySide6 / Qt

| 项目 / Item | 值 / Value |
| --- | --- |
| 名称 | PySide6（Qt for Python）与 Qt 6 |
| 官方仓库 | <https://code.qt.io/cgit/pyside/pyside-setup.git/> · <https://www.qt.io/> |
| 版本 | **PySide6 6.12.1 / Qt 6.12.1** |
| 许可证 | **LGPL-3.0**（PySide6 与 Qt 动态链接使用） |
| 用途 | 整个界面框架、QtWebEngine 渲染内核 |
| 修改情况 | 未修改；以动态链接方式使用，符合 LGPL-3.0 要求 |
| 许可证文件 | 随 PySide6 安装包提供（`PySide6/LICENSE*`） |

---

## 5. pythonnet / clr-loader

| 项目 / Item | 值 / Value |
| --- | --- |
| 名称 | pythonnet、clr-loader |
| 官方仓库 | <https://github.com/pythonnet/pythonnet> · <https://github.com/pythonnet/clr-loader> |
| 版本 | pythonnet **3.2.1** |
| 许可证 | **MIT** |
| 用途 | 在 Python 里调用 .NET 的 WebView2 程序集 |
| 修改情况 | 未修改 |

---

## 6. Microsoft Edge WebView2

| 项目 / Item | 值 / Value |
| --- | --- |
| 名称 | Microsoft Edge WebView2（运行时 + `Microsoft.Web.WebView2.Core.dll`） |
| 官方地址 | <https://developer.microsoft.com/microsoft-edge/webview2/> |
| 版本 | 运行时由**用户系统**提供（本机实测 158.0.4370.61）；加载器 `Microsoft.Web.WebView2.Core.dll` / `WebView2Loader.dll` 随程序分发 |
| 许可证 | Microsoft 软件许可条款（随运行时安装） |
| 用途 | 主渲染内核（完整 Chromium，含 H.264/AAC） |
| 修改情况 | 未修改 |

---

## 7. cryptography

| 项目 / Item | 值 / Value |
| --- | --- |
| 名称 | cryptography |
| 官方仓库 | <https://github.com/pyca/cryptography> |
| 版本 | **≥ 45**（打包时实测 51.0.1） |
| 许可证 | **Apache-2.0 / BSD-3-Clause**（双许可） |
| 用途 | 书签 / 历史 / 下载记录 / 油猴脚本数据的 AES-256-GCM 加密 |
| 修改情况 | 未修改 |

---

## 8. PyInstaller

| 项目 / Item | 值 / Value |
| --- | --- |
| 名称 | PyInstaller |
| 官方仓库 | <https://github.com/pyinstaller/pyinstaller> |
| 版本 | **6.22.3** |
| 许可证 | **GPL-2.0-with-exception**（对打包产物的分发无附加限制，见其 `COPYING.txt`） |
| 用途 | 仅构建期使用，把程序打成 exe |
| 是否随程序分发 | 否 |

---

## 9. 其它仅测试期依赖

| 组件 | 许可证 | 用途 |
| --- | --- | --- |
| pytest | MIT | 测试框架 |
| ruff | MIT | 代码检查 |

---

## 兼容性检查

| 检查项 | 结论 |
| --- | --- |
| 新增依赖是否改变本项目许可证 | **否**，lite browser 仍为 MIT |
| qt-material（BSD-2-Clause）是否要求公开源码 | 不要求，只需保留版权声明与免责声明（已在本文件与打包产物中保留） |
| PySide6（LGPL-3.0）是否要求开源本项目 | 不要求，动态链接即可（本项目正是动态链接） |
| Ruffle 双许可是否可任选其一 | 可以，本项目按 MIT 与 Apache-2.0 两份文件一并分发 |
| 是否有 GPL 组件被静态链接进程序 | **无**（PyInstaller 仅构建期使用） |

---

## 如何复核

```powershell
python -m pip show qt-material psutil cryptography PySide6 pythonnet
Get-ChildItem lib\ruffle\LICENSE*
python -c "from litebrowser.theming import material; print(material.PREVIEW_THEMES)"
```
