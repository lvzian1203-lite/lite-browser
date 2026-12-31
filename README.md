# lite browser

**语言 / Language**：[中文](#lite-browser) ｜ [English](#english)

> 英文说明见下方 [English](#english) 一节。 English documentation is in the [English](#english) section below.

一款使用 **Python** 编写的轻量浏览器，界面完整仿照 **Windows XP (Luna)** 风格，
并内置 **Windows XP / Windows 2000 / HarmonyOS / 哈基米** 四套可切换主题、深色模式与自定义边框颜色。
界面支持 **中文（简体）/ English 双语切换**。

渲染引擎支持两种 Chromium 内核，可自动选择：

* **Edge WebView2**（推荐）—— 使用系统自带的 Microsoft Edge 运行时，Chromium 154，
  含 **H.264 / AAC 等完整编解码器**，哔哩哔哩等站点的 HTML5 视频可以正常播放；
* **QtWebEngine** —— Qt 自带内核，跨平台回退方案（官方二进制包只有开源编解码器）。

还内置了 **Ruffle**（开源 Flash 运行时，无广告），为部分 Flash 内容提供**有限**兼容（实测 Flash 游戏仅有极小概率能正常运行，不保证可用）；
以及**手动标记屏蔽网页广告**与**自动拦截弹窗**。

> 作者：**lvzian**　版本：**1.7.9**　许可证：**MIT**　界面语言：**中文（简体）/ English**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-blue.svg)](#五使用方式)
[![Python](https://img.shields.io/badge/Python-3.13-3776AB.svg)](requirements.txt)

![主界面](docs/screenshot-main.png)

### Flash 内容兼容与广告屏蔽

| 内置 Ruffle 尝试运行 Flash 内容（无需插件、无广告；**兼容性有限**） | 手动标记并屏蔽广告元素（Ctrl+Shift+A） |
| --- | --- |
| ![Flash](docs/screenshot-flash.png) | ![广告屏蔽](docs/screenshot-adblock.png) |

### 界面风格

每套主题的**导航按钮布局与图标都按对应系统重做**：XP / Windows 2000 为图标+文字，
HarmonyOS 用圆形悬停底 + 粗描边圆头图标；
哈基米走**可爱猫猫风**：樱花粉配色、圆胖粗描边图标，猫爪点缀在每个按钮上
（后退/前进的猫爪在箭头开口处、停止是叉号里镂空的猫爪、主页是猫耳朵小屋）。

v1.7.8 起只保留**四套主题**（Windows 7 / 8.1 / 10 已移除）。以下截图全部来自
v1.7.8 实际运行，窗口尺寸统一 1280×800、125% DPI、测试页面统一。

**Windows XP (Luna)** —— 亮蓝渐变标题栏、圆角、立体按钮

| 主窗口 | 设置窗口 |
| --- | --- |
| ![Windows XP 主窗口](docs/themes/xp/main.png) | ![Windows XP 设置](docs/themes/xp/settings.png) |

**Windows 2000** —— 灰色 3D 控件、深蓝渐变标题栏、方正边框（与 XP 明显区分）

| 主窗口 | 设置窗口 |
| --- | --- |
| ![Windows 2000 主窗口](docs/themes/win2000/main.png) | ![Windows 2000 设置](docs/themes/win2000/settings.png) |

**HarmonyOS（鸿蒙）** —— 鸿蒙蓝、圆角胶囊、柔和层次，控件由 qt-material 渲染

| 主窗口 | 设置窗口 |
| --- | --- |
| ![HarmonyOS 主窗口](docs/themes/harmony/main.png) | ![HarmonyOS 设置](docs/themes/harmony/settings.png) |

**哈基米（可爱猫猫风）** —— 奶油白 / 樱花粉 / 暖黄，猫爪与猫耳点缀

| 主窗口 | 设置窗口 |
| --- | --- |
| ![哈基米 主窗口](docs/themes/cat/main.png) | ![哈基米 设置](docs/themes/cat/settings.png) |

**四套主题的同一组控件对照**（同样的按钮、输入框、下拉框、复选框、进度条、滑块）：

| Windows XP | Windows 2000 |
| --- | --- |
| ![XP 控件](docs/themes/xp/controls.png) | ![2000 控件](docs/themes/win2000/controls.png) |

| HarmonyOS | 哈基米 |
| --- | --- |
| ![鸿蒙控件](docs/themes/harmony/controls.png) | ![哈基米控件](docs/themes/cat/controls.png) |

| 深色模式（任意主题可叠加） |
| --- |
| ![深色](docs/screenshot-theme-dark.png) |

### 油猴脚本（用户脚本）

| 脚本管理（含直达油猴官网的入口） | 安装前的确认框（默认不装） |
| --- | --- |
| ![油猴脚本管理](docs/screenshot-userscripts.png) | ![安装确认](docs/screenshot-userscript-install.png) |

### 中英双语界面

| 英文主界面 | 英文设置 · 外观（含语言切换） |
| --- | --- |
| ![English UI](docs/screenshot-en-main.png) | ![English settings](docs/screenshot-en-appearance.png) |

### 主要面板与工具

| 设置 · 内核与环境（自检 + 一键修复） | 设置 · 网络（Flash 兼容） |
| --- | --- |
| ![内核与环境](docs/screenshot-engine.png) | ![网络](docs/screenshot-network.png) |

| 设置 · 常规 | 设置 · 外观（四套主题 + 语言切换） |
| --- | --- |
| ![设置常规](docs/screenshot-settings.png) | ![外观](docs/screenshot-appearance.png) |

| 设置 · 性能（挂起与内存统计） | 设置 · 隐私与安全（广告与弹窗拦截） |
| --- | --- |
| ![性能](docs/screenshot-performance.png) | ![隐私与安全](docs/screenshot-privacy.png) |

| 历史记录（搜索关键字高亮） | 下载完成气泡提示 |
| --- | --- |
| ![历史](docs/screenshot-history.png) | ![气泡](docs/screenshot-toast.png) |

| 自定义错误页（猫追鼠标） | 恶意网址警告 |
| --- | --- |
| ![错误页](docs/screenshot-error-cat.png) | ![警告页](docs/screenshot-warning.png) |

| 视频播放自检 | 使用帮助（F1） |
| --- | --- |
| ![视频自检](docs/screenshot-video-check.png) | ![帮助](docs/screenshot-help.png) |

| 下载管理 | 关于 |
| --- | --- |
| ![下载](docs/screenshot-downloads.png) | ![关于](docs/screenshot-about.png) |

| 启动画面 | 安装向导 |
| --- | --- |
| ![启动画面](docs/screenshot-splash.png) | ![安装向导](docs/screenshot-setup.png) |

---

## ⚠️ Development Note / 开发说明

**English**

> The skeleton code, calculation module, debug and file management parts of this project are
> assisted by DeepSeek Harness. The overall conception, UI design, function planning,
> code integration and manual modification are completed independently by the author.

**中文**

> 开发说明：本项目代码骨架、数值计算、调试与文件管理模块由 DeepSeek Harness 辅助生成；
> 项目整体构思、设计、功能规划、代码整合与人工修改均由作者独立完成。

---

## 一、功能特性

| 功能 | 说明 |
| --- | --- |
| Chromium 内核 | 双引擎：Edge WebView2（Chromium 154）/ QtWebEngine（Chromium 140），启动时自动选择，可在设置中切换 |
| 视频播放 | WebView2 引擎下支持 H.264 / AAC / MP3，哔哩哔哩等站点可正常播放 HTML5 视频 |
| **内置下载模块** | `Ctrl+J` 打开下载管理：进度、速度、大小、状态、打开文件 / 所在文件夹、取消、删除；**首次下载时由用户设定保存目录**，之后默认使用该目录，可随时在下载窗口或设置中修改 |
| **历史记录** | `Ctrl+H` 查看，**按日期分组并标注每个页面打开的日期与时间**，支持**关键字搜索（命中内容荧光笔高亮）**、双击打开、删除、按时间范围清除、清空全部 |
| **下载完成气泡提示** | 下载完成后右下角弹出气泡：「一只路过的哈基米 🐱 帮你将『文件名』放在了：路径，喵喵。」可点 ✕ 关闭，鼠标停留时不消失，无人操作 5 秒自动关闭；点气泡可直接打开所在文件夹 |
| **WebView2 环境自检与修复** | 「设置 → 内核与环境」：自动检测系统与位数、WebView2 运行时（读注册表）、组件文件、pythonnet 互操作组件、.NET 运行时、数据目录可写性，逐项给出「正常 / 注意 / 异常」与建议；缺运行时**一键从微软官方下载并安装**，还可复制 / 保存诊断报告；网页完全打不开时可用命令行 `lite browser.exe --env-report` 直接生成报告 |
| **状态栏版本号** | 底边栏右侧常显当前版本（点击打开「关于」） |
| **无痕浏览模式** | 设置 → 隐私与安全，或工具栏 / `Ctrl+Shift+N` 一键切换；开启后不写入历史记录，Cookie 与缓存仅存内存（WebView2 使用 InPrivate，QtWebEngine 使用内存 profile），状态栏显示红色“无痕浏览”标识 |
| **数据加密** | 书签 / 历史记录 / 下载记录全部使用 **AES-256-GCM** 加密保存，主密钥由 Windows DPAPI 保护，也可设置口令（scrypt 派生）；附带 **明文导出工具**（菜单「工具 → 导出明文数据」或 `tools/decrypt_data.py`） |
| **四套主题** | 无边框窗口 + 代码绘制的完整皮肤：**Windows XP (Luna) / Windows 2000 / HarmonyOS（鸿蒙） / 哈基米（猫猫）**，其中 HarmonyOS 与哈基米由 **qt-material**（BSD-2-Clause）渲染基础控件、再叠加项目自己的覆盖层；支持**深色 / 浅色**模式（选择会被记住），并可**自定义边框颜色**（同时作用于标题栏与窗口边框）；切换立即生效，无需重启。**每套主题的后退/前进/停止/刷新等导航按钮都按该系统重新排版与绘制图标**（XP / 2000 图标+文字、鸿蒙圆形悬停底、哈基米胶囊+猫爪）。旧主题配置（Win7 / 8.1 / 10 / 98）升级时自动迁移 |
| **统一主题管理** | 新增 `litebrowser/theming/`：主题解析、后端选择（经典自绘 / qt-material）、失败回退与偏好保存集中在一处；切换主题**不重建引擎、标签页、下载任务或信号槽** |
| **内存基准测试** | `tests/performance/` 提供真实测量脚本与三类测试页，实测 1 / 5 / 10 / 20 / 50 页的进程组内存，数据与口径写入「十三、内存基准测试」 |
| **油猴脚本（用户脚本）** | 按 Greasemonkey / Tampermonkey 元数据格式加载 `.user.js`：`@match/@include/@exclude/@run-at/@grant/@require` 全支持，内置 GM API 兼容层（GM_getValue/GM_setValue/GM_addStyle/GM_xmlhttpRequest 等），GM 数据与书签同一套加密存储；**安装前先问你**（默认按钮是取消），管理窗口 `Ctrl+Shift+U`，界面里直达油猴官网 <https://www.tampermonkey.net/>；程序不预装任何脚本 |
| **中英双语界面** | 「设置 → 外观 → 界面语言」可在**中文（简体）/ English** 之间切换，菜单、工具栏、对话框、提示、内置错误页与帮助正文均提供英文；翻译表以中文原文为键，未翻译的条目会安全回退为中文；切换后重启程序整体生效 |
| **Flash 内容兼容（Ruffle）** | 内置 GitHub 开源 **Ruffle 0.6.0**（Rust + WebAssembly 的 Flash 运行时）：无需插件、**没有广告**，并伪造 Flash 插件让老站点不再提示"请安装 Flash"；程序通过虚拟域名给网页供给 Ruffle，并把页面里的 .swf 地址改成由本程序**代取**（绕过站点不发跨域头导致的 CORS 失败）；把 .swf 地址粘到地址栏会用内置播放页尝试加载。**注意：Flash 游戏仅有极小概率能正常运行，本功能不保证 Flash 游戏可用，不能视为完整的 Flash 游戏支持方案。** |
| **广告与弹窗拦截** | **`Ctrl+Shift+A` 手动标记**：进入点选模式，红框实时高亮，点一下那个广告/浮层就记住规则，之后打开同一网站自动隐藏（动态插入的也会持续隐藏）；规则按网站保存于 `adblock.json`，可在「工具 → 广告屏蔽规则」查看/删除/清空；**自动拦截非用户点击弹出的窗口**，状态栏显示拦截数量 |
| **性能优化** | 后台标签页闲置后**自动挂起**（WebView2 `TrySuspendAsync` / QtWebEngine `Frozen` 生命周期），切回自动恢复；隐藏标签页停止渲染；可选的 DNS 预解析、平滑滚动、图片开关、磁盘缓存上限；设置中实时显示内存与缓存占用 |
| **Cookie 与缓存管理** | 「设置 → 隐私与安全」与「工具 → Cookie 与缓存管理」(`Ctrl+Shift+Del`)：列出全部 Cookie（域名 / 名称 / 路径 / 安全 / 过期时间）并支持搜索、删除所选、删除全部、删除会话 Cookie；清除缓存、清除站点数据、一键清理全部浏览数据 |
| **自定义错误页** | 网络错误与 HTTP 4xx/5xx 都会显示自绘错误页：**一只追着鼠标指针跑的猫**（走路时留下脚印，靠近时跳一下），显示状态码、说明、网址，并提供重新加载 / 返回上一页 / 回到主页 |
| **HTTPS 证书校验** | 证书异常时弹出详情对话框（访问的网站、问题、颁发给、颁发者、有效期），由用户决定是否继续；也可开启「严格模式」直接拒绝；地址栏左侧实时显示连接安全性（挂锁 / 警告） |
| **恶意网址警告** | 本地判定引擎：黑名单 / 白名单文件 + 启发式规则（IP 直连、非标准端口、punycode 同形异义、`@` 伪装、敏感词、高风险后缀、超长子域名、超长网址…），命中后显示红色警告页，可返回或「我了解风险，继续访问」 |
| **网页保存 / 打印** | 文件菜单：另存为（**MHTML 单文件** / 完整网页 / 仅 HTML，`Ctrl+S`）、**打印**（`Ctrl+P`，WebView2 直接调起系统打印；QtWebEngine 生成打印预览 PDF）、**导出 PDF** |
| **User-Agent 可修改** | 「设置 → 网络」：内置 Windows Chrome/Edge/Firefox、macOS Safari、Linux、Android、iPhone/iPad、微信等预设，也可完全自定义，实时预览生效值 |
| 仿 WinXP 界面 | 无边框窗口 + Luna 蓝色渐变标题栏、圆角、XP 风格工具栏 / 菜单 / 标签页 / 状态栏 / 滚动条，图标全部由代码绘制 |
| 书签 | 收藏菜单、书签栏、`Ctrl+D` 添加、整理收藏夹（编辑 / 删除 / 排序 / 打开），加密存储 |
| 全屏显示 | `F11` 或菜单「查看 → 全屏显示」，全屏时自动隐藏所有工具栏，`Esc` 退出，也支持网页内 HTML5 全屏 |
| 自定义首页 | 「设置 → 常规」中可自定义主页地址，支持“使用当前页 / 使用默认页 / 使用空白页” |
| 设置 - 关于 | 「设置 → 关于 lite browser」中显示名称、版本、**作者：lvzian**、当前渲染引擎与解码能力 |
| 多标签页 | 新建 / 关闭 / 拖动排序，`+` 按钮新建标签页，`target="_blank"` 自动开新标签页 |
| 地址栏搜索 | 输入关键字自动调用所选搜索引擎（必应 / 百度 / Google / 搜狗 / DuckDuckGo） |
| 其它 | 前进后退、停止刷新、主页、页面内查找(`Ctrl+F`)、缩放、开发者工具(`F12`)、另存为、查看源代码、上次会话恢复、窗口位置记忆 |
| 外部调用 | 支持命令行传入网址：`"lite browser.exe" https://www.example.com` |
| **帮助系统** | 「帮助 → 使用帮助」(`F1`)：21 个主题逐项解释功能的作用与用法；快捷键、UI 风格、渲染引擎、UA 预设等**从程序读取**，随功能更新自动同步；英文界面下帮助正文同样会翻译 |
| **深色模式记忆** | 「查看 → 深色模式」(`Ctrl+Shift+D`) 快速切换，选择写入配置，下次启动保持上次的模式 |
| **视频播放自检** | 「帮助 → 视频播放自检」：显示当前引擎、WebView2 版本、H.264/AAC/H.265/AV1 与 MSE 支持，并播放测试视频；播不了时直接给出切换内核的步骤 |
| **桌面快捷方式** | 「工具 → 创建桌面快捷方式 / 创建开始菜单快捷方式」，便携版也可一键生成 |
| **启动优化** | 约 0.19 秒显示启动画面、约 2.7 秒打开首页（打包版热启动）；.NET Framework 托管 WebView2、样式表延后统一应用、状态栏单容器、WebView2 环境预热并全标签页共享 |

---

## 二、渲染引擎说明

| | Edge WebView2 | QtWebEngine |
| --- | --- | --- |
| 内核版本 | Chromium 154（随 Edge 更新） | Chromium 140（随 Qt 更新） |
| H.264 / AAC | ✅ 支持 | ❌ 不支持 |
| 哔哩哔哩等视频站 | ✅ 可播放 | ❌ 提示“不支持 HTML5 播放器” |
| 运行依赖 | Windows 10/11 自带的 WebView2 运行时 | 无（随程序打包） |
| 数据目录 | `%APPDATA%\LiteBrowser\webview2` | `%APPDATA%\LiteBrowser\profile` |

程序启动时会自动检测：能用 WebView2 就用 WebView2，否则回退到 QtWebEngine。
也可以在「设置 → 外观 → 渲染引擎」中强制指定（切换后需重启程序）。

---

## 三、数据加密与解密工具

### 加密方式

| 项目 | 说明 |
| --- | --- |
| 算法 | AES-256-GCM（带认证，防篡改） |
| 加密文件 | `data\bookmarks.dat`、`data\history.dat`、`data\downloads.dat` |
| 文件格式 | 4 字节魔数 `LTB1` + 版本号 + 12 字节随机 nonce + 密文 |
| 主密钥 | `master.key`，32 字节随机密钥 |
| 默认保护 | **Windows DPAPI**（`CryptProtectData`），只有同一 Windows 账户能解开 |
| 可选保护 | **口令**（scrypt n=2^14, r=8, p=1 派生密钥），便于跨机携带；启动时提示输入 |

在「设置 → 隐私与安全 → 数据加密」中可以设置 / 取消口令，并查看当前加密状态。

### 解密工具

**方式一（图形界面）**：菜单「工具 → 导出明文数据...」，选择输出目录即可。

**方式二（命令行）**：

```bat
rem 查看数据目录与加密状态
python tools\decrypt_data.py --list

rem 解密到 .\decrypted（DPAPI 保护的密钥需要同一 Windows 账户）
python tools\decrypt_data.py --out D:\备份

rem 设置过口令时
python tools\decrypt_data.py --password 你的口令 --out D:\备份

rem 指定数据目录（例如绿色便携模式）
python tools\decrypt_data.py --data-dir D:\litebrowser\data --out D:\备份
```

导出结果：`bookmarks.json`、`history.json`、`downloads.json`（格式化后的明文 JSON）。

> 注意：DPAPI 模式下密钥与 Windows 账户绑定，换机器 / 换账户无法解密；
> 如需跨机备份，请先在设置中设置口令，再用口令解密。

---

## 四、目录结构

```
liulanqi/
├─ lite_browser.py          程序入口（源码方式启动）
├─ litebrowser/             程序主体包
│  ├─ main.py               应用初始化（引擎选择、保险库解锁、样式、DPI）
│  ├─ browser.py            浏览器主窗口（标签页、地址栏、书签栏、全屏、菜单）
│  ├─ engine.py             渲染引擎抽象层与工厂
│  ├─ wv2engine.py          Edge WebView2 引擎后端（H.264/AAC、Ruffle 资源供给）
│  ├─ qtengine.py           QtWebEngine 引擎后端（回退方案）
│  ├─ ruffle.py             内置无广告 Flash 运行时（Ruffle）的供给与 .swf 代取
│  ├─ safefetch.py          带 SSRF 防护的受限 HTTP 抓取（逐跳校验 + IP 钉住）
│  ├─ logging_setup.py      统一日志（默认不输出，LITE_BROWSER_LOG=1 写文件）
│  ├─ adblock.py            用户手动标记的广告屏蔽（规则存储 + 点选脚本）
│  ├─ webview2doctor.py     运行环境自检与一键修复
│  ├─ videocheck.py         视频播放自检页
│  ├─ errors.py             自定义错误页（猫追鼠标）与可疑网址提示页
│  ├─ netsec.py             证书校验与可疑网址启发式判定
│  ├─ crypto.py             数据加密：AES-256-GCM + DPAPI / 口令
│  ├─ bookmarks.py          书签存储（加密）
│  ├─ history.py            历史记录（加密，按日期分组）
│  ├─ downloads.py          下载管理（目录规则、进度、记录）
│  ├─ managers.py           下载管理器窗口、历史记录窗口（搜索高亮）
│  ├─ datamanage.py         Cookie 与缓存管理窗口
│  ├─ performance.py        后台挂起、内存与缓存统计
│  ├─ useragent.py          User-Agent 预设
│  ├─ shelllink.py          创建桌面 / 开始菜单快捷方式
│  ├─ help.py               帮助系统（内容随功能自动同步）
│  ├─ widgets.py            仿 XP 窗口框架：标题栏、无边框窗口、气泡提示
│  ├─ dialogs.py            设置（8 页）/ 书签 / 广告规则对话框
│  ├─ config.py             配置与路径管理
│  ├─ theme.py              四套主题配色、全局 QSS 与调色板
│  ├─ theming/              统一主题管理
│  │  ├─ manager.py         ThemeManager：解析 / 应用 / 回退 / 信号
│  │  ├─ backend.py         经典自绘 / qt-material 两种后端
│  │  ├─ material.py        qt-material 加载、资源重定向、主色映射
│  │  └─ overlay.py         追加在 material 之后的项目覆盖层
│  └─ icons.py              全部图标的代码绘制（无需图片资源）
├─ lib/webview2/            WebView2 程序集（随程序分发）
├─ lib/ruffle/              内置 Ruffle（含 MIT / Apache-2.0 许可文件）
├─ tools/
│  ├─ make_icon.py          生成 assets/lite_browser.ico
│  ├─ decrypt_data.py       【解密工具】导出明文 JSON
│  ├─ build_installer.py    构建 Windows 安装包与便携版
│  ├─ installer/            安装程序 / 卸载程序的 C# 源码
│  ├─ slim_dist.py          打包后按依赖关系精简体积
│  ├─ screenshots.py        【主题截图】四主题 × 四窗口真实抓图
│  ├─ theme_preview.py      qt-material 独立测试窗口
│  └─ version_info.txt      exe 版本信息（公司名 lvzian）
├─ assets/  docs/           图标资源 / 截图与解码自检页
├─ tests/                   单元测试（623 个用例 / 420 个子测试）
│  └─ performance/          内存基准测试（脚本 / 测试页 / 原始数据）
├─ .github/workflows/       GitHub Actions：windows 上跑 pytest + ruff
├─ dist/lite browser/       【已打包好的 exe】双击 lite browser.exe 即可运行
├─ run.bat                  源码方式启动
├─ build_exe.bat            一键打包 exe
├─ CHANGELOG.md             完整更新日志（v1.1.0086 起）
├─ ruff.toml                代码检查配置（只查语法错误 / 未定义名等硬问题）
├─ requirements.txt         依赖：PySide6、pythonnet、cryptography、qt-material
├─ requirements-dev.txt     测试期依赖：pytest、ruff、psutil
└─ THIRD-PARTY-NOTICES.md   第三方组件许可证登记
```

---

## 五、使用方式

### 1. 使用安装包安装（推荐，适合分发）

从 Releases 页面下载：

```
lite browser-<版本>-安装程序.exe     （安装包）
lite browser-<版本>-便携版.zip       （免安装，解压即用）
```

双击安装包运行向导即可安装：

* 纯当前用户安装（默认 `%LOCALAPPDATA%\Programs\lite browser`），**不需要管理员权限**
* 可选创建桌面 / 开始菜单快捷方式，可选安装后运行
* 自动注册到 Windows「已安装的应用 / 程序和功能」，可在其中或开始菜单里卸载
* 卸载时可选择是否一并删除个人数据（默认保留）

![安装向导](docs/screenshot-setup.png)

静默安装（批量部署）：

```bat
"lite browser-<版本>-安装程序.exe" /S /DIR="D:\Program Files\lite browser"
rem 可选：/NODESKTOP /NOSTARTMENU /NORUN
```

便携版解压后双击 `lite browser.exe` 即可使用，
也可以用菜单「工具 → 创建桌面快捷方式」生成桌面图标。

### 2. 直接运行打包好的程序

```
dist\lite browser\lite browser.exe
```

### 3. 从源码运行

```bat
pip install -r requirements.txt
python lite_browser.py
```

### 4. 自己重新打包

```bat
build_exe.bat                                  rem 打包程序到 dist\lite browser
python tools\build_installer.py --portable     rem 生成安装包与便携版（默认输出到当前目录）
```

`tools\build_installer.py` 会用系统自带的 C# 编译器（.NET Framework 4.x 的 `csc.exe`）
把 `tools\installer\installer.cs` / `uninstaller.cs` 编译成原生安装程序与卸载程序，
再把程序目录压缩后附加到安装程序 exe 末尾（附加 12 字节尾部标记，供安装程序自读）。

### 5. 运行测试

测试只依赖 Python 标准库 `unittest`（`pytest` 可选），无需安装额外依赖：

```bat
python -m unittest discover -s tests -t .      rem 运行全部单元测试
python -m unittest tests.test_safefetch -v     rem 只跑某一个模块
```

共 **623 个用例 / 420 个子测试**，覆盖 SSRF 防护（地址类别、scheme、跳转链与次数上限、
体积与类型限制）、Ruffle 会话 token、可疑网址判定的误报/漏报统计、广告屏蔽规则与注入脚本、
AES-256-GCM 加解密与失败路径、历史记录 / 下载管理 / 配置 / 地址栏输入归一化、
**origin 规范化、用户脚本 @grant / @connect 权限、DataVault 降级、
更新版本比较与下载校验、双引擎集成、下载中断 / 崩溃 / 标签恢复**。

仓库还带有 GitHub Actions 工作流（`.github/workflows/tests.yml`）：
在 **windows-latest + Python 3.13** 上执行 `ruff check litebrowser tests` 与
`python -m pytest tests -v`，在 Pull Request 与 main 分支推送时自动运行。

> 排查问题时设置环境变量 `LITE_BROWSER_LOG=1`，日志会写入数据目录的
> `litebrowser.log`（默认不输出日志）；`LITE_BROWSER_TIMING=1` 另外记录启动耗时。

---

## 六、快捷键

| 快捷键 | 功能 |
| --- | --- |
| `Ctrl+T` / `Ctrl+W` | 新建 / 关闭标签页 |
| `Ctrl+J` | 下载管理 |
| `Ctrl+H` | 历史记录 |
| `Ctrl+Shift+N` | 切换无痕浏览模式 |
| `Ctrl+D` / `Ctrl+Shift+O` | 添加到收藏夹 / 整理收藏夹 |
| `Ctrl+L` / `Ctrl+F` | 定位地址栏 / 页面内查找 |
| `Ctrl+S` / `Ctrl+P` | 页面另存为 / 打印 |
| `Ctrl+Shift+Del` | Cookie 与缓存管理 |
| `F1` | 使用帮助 |
| `Ctrl+U` / `F12` | 查看源代码 / 开发者工具 |
| `F5` / `Ctrl+R` | 刷新 |
| `F11` | 全屏显示 / 退出全屏 |
| `Esc` | 退出全屏、关闭查找栏 |
| `Ctrl+ +` / `Ctrl+ -` / `Ctrl+0` | 放大 / 缩小 / 实际大小 |
| `Alt+←` / `Alt+→` | 后退 / 前进 |
| `Ctrl+Tab` / `Ctrl+Shift+Tab` | 切换标签页 |
| `Alt+F4` | 退出 |

---

## 七、数据文件位置

| 内容 | 路径 |
| --- | --- |
| 设置 | `%APPDATA%\LiteBrowser\settings.json` |
| 书签（加密） | `%APPDATA%\LiteBrowser\data\bookmarks.dat` |
| 历史记录（加密） | `%APPDATA%\LiteBrowser\data\history.dat` |
| 下载记录（加密） | `%APPDATA%\LiteBrowser\data\downloads.dat` |
| 主密钥 | `%APPDATA%\LiteBrowser\master.key` |
| 内核缓存 / Cookies | `%APPDATA%\LiteBrowser\profile`、`webview2` |

> 绿色便携模式：在 `lite browser.exe` 同级目录放入一个空的 `portable.txt`，
> 数据就会改为保存在程序目录的 `data` 子文件夹中。
> 旧版本的明文 `bookmarks.json` 会在首次启动时自动加密迁移。

---

## 八、常见问题

**Q：哔哩哔哩提示“您当前的浏览器不支持 HTML5 播放器”？**
说明当前用的是 QtWebEngine 引擎（不含 H.264/AAC）。到「设置 → 外观 → 渲染引擎」
选择“Edge WebView2”后重启。也可用本程序打开 `docs/codec-test.html` 自检解码能力。

**Q：下载目录在哪里修改？**
三个入口：① 首次下载时会弹出目录选择；② 下载窗口（`Ctrl+J`）里的“更改...”；
③ 设置 → 常规 → 下载 → 浏览。勾选“每次下载都询问保存位置”可恢复逐个询问。

**Q：无痕模式真的不记录吗？**
开启后不写历史记录，`master.key` 与 `.dat` 文件不会新增浏览痕迹；
Cookie / 缓存位于内存（WebView2 的 InPrivate / QtWebEngine 的内存 profile），
退出程序即消失。注意：下载记录仍会保留（文件已落盘），可在下载窗口中删除。

**Q：忘记加密口令了怎么办？**
口令无法找回。可以删除 `master.key` 与 `data` 目录重新开始（原有加密数据将无法恢复），
或改用其他账户的 DPAPI 密钥。建议设置口令后自行备份 `master.key`。

**Q：网页显示空白 / 花屏？**
QtWebEngine 引擎下可用软件渲染启动：`"lite browser.exe" --disable-gpu`

**Q：想恢复默认设置？**
删除 `%APPDATA%\LiteBrowser` 文件夹后重新启动。

---

## 九、关于

- 名称：**lite browser**
- 版本：**1.7.9**
- 作者：**lvzian**
- 界面风格：Windows XP (Luna) / 98 / 7 / 8.1 / 10（可切换，支持深色模式与自定义边框色）
- 版权：Copyright (C) 2026 lvzian

程序内「设置 → 关于 lite browser」中同样可以看到以上信息。

![关于](docs/screenshot-about.png)

---

### 系统要求

**Windows 10 或 Windows 11（64 位）。** 更早的 Windows 不支持。

安装程序会在解包前检查系统版本，不满足时直接说明原因并退出，不会让你装完才发现打不开；`lite browser.exe --env-report` 生成的诊断报告里也有一行「系统支持」。

## 十、检查更新

从 **v1.7.7** 起内置更新检测。它只做三件事——**查询、比较、下载校验**，
**不会**自动安装，也**不会**请求管理员权限。

### 更新源

固定为 <https://github.com/lvzian1203-lite/lite-browser/releases>，通过 GitHub
Releases API 读取。**不接受任何外部注入的更新地址**，也不跟随白名单外的重定向。

### 怎么用

* 「帮助 → 检查更新」手动检查；
* 「设置 → 更新」可开启「启动时自动检查更新」，并选择频率
  （每次启动 / 每天一次 / 每周一次 / 仅手动检查）；
* 勾选「同时检查预发布版本」后，beta / rc 也会参与比较。

### 版本比较

按 SemVer：`1.7.9 < 1.7.10`，`1.7.7-beta.2 < 1.7.7-rc.1 < 1.7.7`。

### 下载与校验

1. 按资产名筛选（`*-setup.exe` 优先，其次 `*-portable.zip`）；
2. 只允许 HTTPS，且只允许 GitHub 的发布域名；
3. 下载到系统临时目录 `lite-browser-update`，**边写边算 SHA-256**；
4. 与**发布说明里写的 SHA-256** 比对：

| 情形 | 处理 |
| --- | --- |
| 一致 | 保留文件，界面显示「校验通过」 |
| 不一致 | **立即删除文件**并报错 |
| 发布说明没写 | 文件保留，但明确标记「无法验证」，不会假装通过 |

最后一步是「打开所在文件夹」——剩下的交给用户自己，程序不代劳。

### 隐私

自动检查会在启动约 2.5 秒后访问一次 GitHub API（约 2 KB 的 JSON），
请求头只带产品名和版本号，**不发送任何本机数据**。
不想联网可以在「设置 → 更新」里改成「仅手动检查」。

---

## 十一、用户脚本权限

从 **v1.7.7** 起，`@grant` 才真正决定脚本能拿到什么。

### 权限模型

| `@grant` 声明 | 脚本能拿到的 GM API |
| --- | --- |
| 未声明 / `@grant none` | **只有 `GM_info`**（只读元信息） |
| `@grant GM_setValue` | `GM_info` + `GM_setValue` |
| `@grant unsafeWindow` | `GM_info` + `unsafeWindow` |

未授权的 API **不会出现在脚本作用域里**——调用它得到的是 `ReferenceError`，
不是静默失败，也不是弹个提示。

宿主侧还会**再判一次**：即使页面绕过注入层直接构造消息，没有对应 grant 的请求
同样会被丢弃。

### 跨域白名单 `@connect`

`GM_xmlhttpRequest` 除了要 `@grant GM_xmlhttpRequest`，目标还必须命中 `@connect`：

| `@connect` 声明 | 允许访问 |
| --- | --- |
| 未声明 | **只允许脚本运行页面自身所在的网站** |
| `*` | 任意域名 |
| `self` | 当前页面域名 |
| `*.example.com` | `example.com` 及其子域 |
| `api.github.com` | 精确匹配 |

**每一次重定向都会重新检查**：首跳在白名单内、第二跳跳到别处，一样会被中止。
`@connect` 与 safefetch 的 SSRF 校验是**并联**的，任一不过都拒绝。

### 运行范围

没有 `@match` / `@include` 的脚本**不会运行**。旧版本会把它兜底成「全站运行」，
v1.7.7 起按 Tampermonkey 的语义处理：没有范围就是没有范围。

### 从旧版本迁移

如果之前装的脚本没写 `@grant`，升级后它会**失去全部 GM 能力**（页面操作照旧）。
补上需要的那几行即可：

```javascript
// ==UserScript==
// @name         我的脚本
// @match        https://example.com/*
// @grant        GM_setValue
// @grant        GM_xmlhttpRequest
// @connect      api.example.com
// ==/UserScript==
```

安装确认框会显示**实际生效**的权限列表和可访问域名，
`@grant none` 的脚本会明确写着「拿不到任何 GM 权限」。

---

## 十二、安全模型

本程序是本地桌面浏览器，安全边界按「能接触到什么」划分。

### 信任边界

| 组件 | 信任级别 | 说明 |
| --- | --- | --- |
| 网页内容 | **不可信** | 你访问的站点、它的 iframe、页面里的第三方脚本 |
| 用户脚本 | **受限信任** | 只在 `@match` 范围内运行，能力由 `@grant` 决定 |
| 程序自身 | 可信 | 安装目录内的可执行文件与资源 |
| 更新包 | **先验证后信任** | 必须命中带 Ed25519 签名的 SHA-256 清单才算完整 |

### 已实现的防护

* **渲染隔离**：页面在 Chromium 沙箱内运行，宿主不向页面暴露文件系统 API；
* **消息桥来源校验**：`chrome.webview.postMessage` 按 scheme + host + **生效端口**
  比对当前文档 origin，跨源（含跨源 iframe、`about:`/`data:`/`blob:`）一律丢弃；
* **导航期间 fail-closed**：导航一开始旧 origin 立即作废，新文档加载完成前拒绝所有消息；
* **跨域请求双层防护**：`@connect` 白名单 + safefetch 的 SSRF 校验
  （拒绝 `file:`、内网地址、云元数据、非公网解析结果；TCP 钉住已校验 IP，防 DNS 重绑定）；
* **数据落地加密**：书签 / 历史 / 下载记录 / GM 数据用 AES-256-GCM，
  主密钥由 DPAPI 保护；DPAPI 不可用时**不会静默写明文**，而是询问用户；
* **读不出来的数据不会被覆盖**：解密失败的文件会被标记，后续保存直接拒绝；
* **更新包校验**：SHA-256 比对失败即删除，不执行、不提权；
* **更新清单签名**（v1.7.9）：Release 正文里的 SHA-256 清单由离线 Ed25519 私钥签名，
  程序用内置公钥验签；未签名或验签失败**禁止下载**；
* **用户脚本 GM 令牌**（v1.7.9）：每个引擎随机签发令牌并只放进注入脚本闭包，
  GM 消息必须携带令牌；页面无法伪造 GM 调用，也截获不到脚本发出的消息；
* **网页权限默认拒绝**（v1.7.9）：摄像头 / 麦克风 / 地理位置 / 通知 / 剪贴板等请求一律拒绝；
* **证书例外一次性**（v1.7.9）：证书错误点「继续访问」只对本次连接生效；
* **可疑网址放行一次性**（v1.7.9）：警告页点「继续访问」后该地址立即从放行表移除。

### 已知限制（诚实说明）

1. **没有进程级隔离**：程序以你的用户身份运行，能读你账户能读的文件。
   它不会主动去读，但如果程序本身被替换，这些防护都无从谈起；
2. **用户脚本能力很强**：`@grant` 是「按声明授权」，不是「能力沙箱」。
   装了来源不明的脚本，等于把页面控制权交给它；
3. **`unsafeWindow` 是真实逃逸**：授权后脚本能直接操作页面全局对象；
4. **不防御同账户的恶意程序**：`master.key` 由 DPAPI 保护，
   但同账户进程仍可调用 DPAPI 解密；
5. **发布包没有 Authenticode 签名**：v1.7.9 起校验清单由离线 Ed25519 私钥签名
   （公钥内置在程序里），但安装包本身未做 Windows 代码签名，SmartScreen 可能仍会提示；
   离线私钥若泄露，更新通道即可被冒充。

### 报告问题

安全问题请开 issue：<https://github.com/lvzian1203-lite/lite-browser/issues>

---

## 十三、内存基准测试

> 本节所有数字都来自**真实运行**的程序（`tests/performance/memory_benchmark.py`），
> 不是理论估算，也没有做任何"取最好看的一次"。原始逐次采样保存在
> `tests/performance/results/*.json`，汇总表生成于 `tests/performance/SUMMARY.md`。

### 13.1 测试环境

| 项目 | 值 |
| --- | --- |
| 操作系统 | Windows 11（10.0.26300）64 位 |
| CPU | Intel64 Family 6 Model 141 Stepping 1 |
| 物理内存 | 31.8 GB |
| Python | 3.12.14 |
| PySide6 / Qt | 6.8.3 / 6.8.3 |
| WebView2 Runtime | 158.0.4370.61 |
| lite browser | 1.7.8（测量时程序内版本号仍为 1.7.7，主题改动不参与测量：基准固定用 `xp` 主题走经典后端） |
| 测试日期 | 2026-12-12 |

### 13.2 测试方法

1. 启动 lite browser（真实窗口，非无头模式），等待初始化完成；
2. 记录**空闲基线**（一个未加载测试页的空白标签）；
3. 逐个打开测试页面，**每打开一个就切到前台**，确保它真的渲染过一次
   （只开在后台的话 Chromium 会节流不可见标签，测出来的数字几乎不随页数变化）；
4. 达到 1 / 5 / 10 / 20 / 50 页后，等待 12 秒稳定，再连续采样 3 次取中位数；
5. 关闭全部标签页，等待 5 秒，记录回收后的内存；
6. 以上流程每个档位**重复 3 轮**，表里给的是 3 轮的中位数，同时列出最小/最大值。

测试页面统一用 `tests/performance/test_pages/medium.html`（B 类：常规网页布局、
内联 SVG 图形、16 条列表、周期任务），三类页面都随仓库提供。

### 13.3 统计口径

用 `psutil` 从**主进程出发递归收集全部后代进程**，分三类统计：

| 指标 | 含义 |
| --- | --- |
| 主进程 Working Set | Python 主进程的 RSS |
| 引擎子进程 | 名字含 `msedgewebview2` 或 `QtWebEngineProcess` 的进程 RSS 之和 |
| 进程组总计 | 主进程 + 引擎子进程 + 其它子进程 的 RSS 之和 |

**必须说明的局限**：

* RSS 是**驻留集**，多个进程共享的页面（例如同版本的 Chromium DLL）会被**重复计入**，
  因此进程组总计会**高于**任务管理器里看到的"实际占用"；
* 没有统计显存、句柄、页文件提交量；
* 不同引擎、不同 WebView2 版本的绝对值**不能直接比较**，只适合看趋势与本机复用。

**测量过程中踩到并修掉的三个坑**（都写进了脚本注释，供后续复测参考）：

1. **后台标签页不渲染**：只开在后台时 Chromium 会节流，实测 1 页 731 MB、50 页 724 MB，
   几乎不增长；改为每开一个就切到前台，才得到 779 MB → 4234 MB 的真实曲线；
2. **`deleteLater` 不被处理**：`QApplication.processEvents()` 默认不处理 `DeferredDelete`，
   关闭的标签页从未真正销毁，一度被误判成引擎泄漏；需显式
   `sendPostedEvents(None, QEvent.DeferredDelete)`，修复后关闭即回落到 510 MB；
3. **DLL 的 MOTW**：源码目录里带的“来自网络”标记会让 .NET Framework 拒绝加载
   WebView2 程序集（`HRESULT 0x80131515`），此时需设置 `LITE_BROWSER_DOTNET=coreclr`
   才能跑通（该问题已在 v1.7.8 加入本地副本回退，见「更新记录」）。

### 13.4 WebView2 实测

引擎版本：158.0.4370.61　测试页面：medium（medium.html）

| 页面数 | 主进程 WS (MB) | 引擎子进程 (MB) | 进程组总计 (MB) | 最小 / 最大 | 引擎进程数 | 轮数 |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 172 | 606 | 779 | 741 / 797 | 6 | 3 |
| 5 | 177 | 874 | 1051 | 1012 / 1057 | 10 | 3 |
| 10 | 177 | 1220 | 1396 | 1369 / 1403 | 15 | 3 |
| 20 | 179 | 1914 | 2094 | 2070 / 2098 | 25 | 3 |
| 50 | 181 | 4049 | 4234 | 4208 / 4235 | 55 | 3 |

空闲基线（未开测试页）：**625 MB**（主进程 149 / 引擎 476）

关闭全部标签页后（等待 5 秒）：**798 MB**（780 / 798 / 808）

### 13.5 QtWebEngine 实测

引擎版本：6.8.3（QtWebEngineProcess）　测试页面：medium（medium.html）

| 页面数 | 主进程 WS (MB) | 引擎子进程 (MB) | 进程组总计 (MB) | 最小 / 最大 | 引擎进程数 | 轮数 |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 297 | 204 | 519 | 501 / 525 | 1 | 3 |
| 5 | 314 | 460 | 783 | 755 / 787 | 5 | 3 |
| 10 | 321 | 802 | 1128 | 1099 / 1141 | 10 | 3 |
| 20 | 331 | 1474 | 1797 | 1796 / 1839 | 20 | 3 |
| 50 | 365 | 3503 | 3865 | 3862 / 3876 | 50 | 3 |

空闲基线（未开测试页）：**455 MB**（主进程 284 / 引擎 171）

关闭全部标签页后（等待 5 秒）：**510 MB**（524 / 498 / 510）

### 13.6 结论

* **单页成本约 70 MB**：WebView2 从 1 页到 50 页净增约 3.4 GB，QtWebEngine 净增约 3.3 GB，
  两者每多开一页的边际开销接近（约 68–70 MB）；
* **基础开销差异明显**：空闲时 QtWebEngine 约 455 MB，WebView2 约 625 MB
  ——WebView2 要多带一整套 Edge 的共享进程（GPU/网络/存储/崩溃上报等），
  换来了 H.264/AAC 硬解与更完整的站点兼容性；
* **50 页是可用的**：两种引擎在本机 32 GB 内存下都能稳定跑完 50 页，
  WebView2 全程无渲染进程崩溃，QtWebEngine 同样没有失败档位；
* **关闭后能回收**：WebView2 从 4.2 GB 回落到约 0.8 GB，QtWebEngine 从 3.9 GB 回落到约 0.5 GB；
  残留部分是引擎的常驻池，不会继续增长；
* **主进程很稳定**：50 页时 Python 主进程只从 ~170 MB 涨到 ~182 MB（WebView2）
  或从 ~305 MB 涨到 ~365 MB（QtWebEngine），内存主要花在渲染进程上。

---

## 十四、更新记录

完整的分版本更新日志（含每一项功能与修复的说明）见 **[CHANGELOG.md](CHANGELOG.md)**。
下面是近期版本的摘要：

### 1.7.9

**安全加固版**：修掉上一轮安全审计列出的全部 15 项，并把 PySide6 从 6.8.3 升到 6.12.1
（QtWebEngine 内核 Chromium 122 → 140）。

**依赖升级**
* `PySide6==6.12.1`（Qt 6.12.1；QtWebEngine Chromium 140），`cryptography` 与
  `pythonnet` 加上限；新增 Dependabot 与每周一次的 `pip-audit` 工作流。

**更新通道**
* 校验清单用离线 Ed25519 私钥签名（`tools/sign_release.py`），客户端内置公钥验证；
  没有签名 / 验签失败 / 没有哈希 → 禁止下载（不再"下载后标未验证"）；
* 更新对话框只打开本仓库的 https 页面（`html_url` 做前缀校验）。

**油猴脚本**
* 每个引擎随机签发 GM 令牌（只存在于注入脚本闭包），宿主用 `hmac.compare_digest` 校验；
* 引导脚本在页面脚本之前绑定原生 `postMessage`（页面覆盖也截获不到消息），
  GM 请求号改用 `crypto.getRandomValues` 随机化（`__lbGmResult` 猜不到在途 id）；
* `@require` 只接受 HTTPS，支持 `#sha256=<hex>` 校验，缓存与引导注入都会核对哈希；
* `</` 在嵌入脚本的 JSON 中转义为 `<\/`。

**其它安全修复**
* WebView2 引导安装器：私有临时目录（`mkdtemp`）、改走 safefetch、执行前用
  Authenticode 验证签发者必须是 Microsoft；
* 证书错误放行改为一次性 `Allow`（不再 `AlwaysAllow`）；
* 可疑网址「本次放行」命中即从 `_allow_once` 移除（WebView2 / QtWebEngine 两个引擎）；
* `shelllink` 的 PowerShell 单引号改为成对转义（`''`），路径带 `'` 不再报错或注入；
* `safefetch` 拒绝带 userinfo 的 URL，Host 头只由 hostname + 非默认端口组成；
* `origin.parse_origin` 把 `file:` 当 opaque origin（本地页面不能通过来源校验）；
* WebView2 `PermissionRequested` 与 Qt 的 `featurePermissionRequested` 默认拒绝；
* `tools/decrypt_data.py` 省略 `--password` 时交互式（不回显）输入口令。

**测试**：新增 `tests/test_security_179.py`（29 个用例）与 updater 签名测试；
本地 **623 个用例 / 420 个子测试**全部通过，`ruff` 无告警。

### 1.7.8

**1. 主题系统重构**

* 引入开源 **qt-material**（BSD-2-Clause）建立统一主题管理（新增 `litebrowser/theming/`：
  `ThemeManager` + 经典/Material 双后端 + 覆盖层），HarmonyOS 与哈基米由它渲染基础控件，
  再叠加项目自己的覆盖层；
* 主题从七套精简为**四套**：删除 Windows 7 / 8.1 / 10；原 `win98` 升级为 **Windows 2000**
  （深蓝横向渐变标题栏、直角、凹陷输入框）；
* 旧配置自动迁移（`win7/8.1/10 → harmony`、`win98 → win2000`），只改 `ui_theme` 一个键，
  其余设置原样保留，迁移后写回磁盘；
* 切换主题只重刷样式表与调色板，**不重建引擎、标签页、下载任务或信号槽**；
* qt-material 的资源从 `~/.qt_material` 重定向到 `%APPDATA%\LiteBrowser\qt_material`，
  并在导入失败 / 应用失败时逐级回退到经典自绘。

**2. 新增：内存基准测试**

* `tests/performance/` 提供真实测量脚本（`memory_benchmark.py`）、三类测试页与原始数据；
* 实测（3 轮中位数，**进程组 RSS 之和**）：1 页 779 MB → 50 页 **4234 MB**（WebView2）；
  QtWebEngine 为 519 MB → **3865 MB**；每多一页约 **68–70 MB**；
* 空闲基线 WebView2 625 MB / QtWebEngine 455 MB；关闭全部标签后回落到 798 / 510 MB；
* 测试环境、方法、统计口径与局限全部写入「十三、内存基准测试」。

**3. 修订：Flash 兼容性说明**

* 统一改为「提供一定程度兼容，**Flash 游戏仅有极小概率能正常运行**，不保证可用，
  不能视为完整的 Flash 游戏支持方案」；
* 设置页、帮助页、菜单与 README（中英）四处表述一致；Ruffle 的 MIT / Apache-2.0
  许可声明完整保留。

**4. 修复**

* WebView2 程序集被 .NET Framework 判定为「来自网络位置」时（`HRESULT 0x80131515`），
  自动复制到数据目录并用**本地副本**重试，不再导致「渲染引擎启动失败」；
* `_strip_motw()` 改为原样重写文件，比只删 `:Zone.Identifier` 清除得更彻底。

**5. 截图与文档**

* 四套主题各重截主窗口 / 设置 / 下载管理 / 控件展示，共 **16 张**（`docs/themes/`）；
* 删除 6 张过时主题截图（win7 / win8.1 / win10 / win98 / harmony / cat）；
* 新增 `THIRD-PARTY-NOTICES.md`，登记 qt-material、Ruffle、psutil、PySide6 等依赖的
  版本、许可证与原文出处；
* 测试累计 **583 个用例 / 420 个子测试**，`ruff` 无告警。

### 1.7.7

**1. 新增 GitHub Releases 更新检测**

* 「帮助 → 检查更新」「设置 → 更新」；更新源固定为官方仓库，SemVer 比较，
  可选是否纳入预发布版本；
* 下载后按**发布说明里的 SHA-256** 校验，不一致立即删除；
  **不自动安装、不请求管理员权限**；
* 启动自动检查默认开启（每天一次），可在设置里改成「仅手动」；
* 详细说明见上面「十、检查更新」。

**2. 安全修复：WebMessage 来源校验（高危）**

* 改为**规范化 origin 比较**：scheme + host + **生效端口**，跨端口 / 跨协议伪装失效；
* `about:` / `data:` / `blob:` 等 opaque origin 一律拒绝；
* 基准从「实时 URL」改为「文档加载时锁定的 origin」，导航期间 fail-closed。

**3. 安全修复：用户脚本权限（高危）**

* `@grant` 真正裁剪注入参数，未授权 API 调用得到 `ReferenceError`；
* 新增 `@connect` 白名单，**每次重定向都重新检查**；
* 没有 `@match` / `@include` 的脚本不再默认全站运行；
* 宿主侧按 grant 二次鉴权（纵深防御）；
* 详细说明见上面「十一、用户脚本权限」。

**4. 安全修复：DataVault 明文降级（高危）**

* DPAPI 失败不再静默把主密钥明文写盘，改为询问用户（默认按钮是「不保存」）；
* `write_text()` 返回是否成功，不再静默失败；
* **解密失败的数据文件禁止被覆盖**，避免「读空 → 存空」造成的数据丢失。

**5. 测试**

新增 161 个用例（v1.7.7 后累计 503 个），覆盖 origin 规范化、
GM 权限与 `@connect`、DataVault 降级、更新版本比较与下载校验、双引擎集成、
下载中断 / 渲染进程崩溃 / 标签恢复。

### 1.7.6

**1. 安全修复：WebView2 网页消息桥（高危）**

`chrome.webview.postMessage` 对**任何被加载的文档**都可用（包括你正在浏览的任意网站
和页面里的跨源 iframe），来源校验完全由宿主负责。旧版 `_on_web_message` 没有检查
`args.Source`，等于把 GM API（含跨域请求）开放给全互联网；同时回包入口
`window.__lbGmResult` 是普通全局函数，页面可以替换它来截获其他脚本的响应。

* 新增 `_message_source_ok()`：按 `args.Source` 的 scheme + host 与当前文档逐项比对，
  跨源消息（含跨源 iframe、`about:blank`）一律丢弃并记日志；
* `__lbGmResult` / `__lbGmMenu` 改用 `Object.defineProperty(..., writable: false,
  configurable: false)` 固定，页面无法再覆盖回包入口。

**2. 安全修复：`GM_xmlhttpRequest` 改走 `safefetch`（高危）**

旧版 `_perform_request` 使用裸 `urllib.request.urlopen`：`file://` 会走 `FileHandler`
**直接读取本机任意文件**并把内容回传给页面；`http://127.0.0.1/`、`http://192.168.x.x/`、
`http://169.254.169.254/` 也会被当作内网探针。现在统一走本版新增的
`safefetch.request()`，与 Ruffle 代理共用同一套 SSRF 防护：

* 只允许 `http / https`；解析出的**全部**地址必须是公网（拒绝 loopback / private /
  link-local / multicast / 云元数据地址）；
* TCP 连接钉住在已校验 IP 上（防 DNS 重绑定）、逐跳重新校验、响应体积上限、
  301/302/303 降级 GET 并丢弃请求体；
* 方法与请求头白名单：禁止覆盖 `Host / Content-Length / Transfer-Encoding /
  Accept-Encoding / Connection` 等关键头，拒绝含 CRLF 的头名与头值（防头注入）。

**3. 安全修复：`lite:` 内部命令不再能被网页滥用**

* `lite:allow?url=` 只允许放行**当前被拦下的那个地址**（与 `_blocked_url` 精确比对），
  恶意站点无法再给自己发一张"本次放行"通行证、绕开可疑网址警告页；
* `lite:adpick` 校验 `host` 与当前页面一致，跨站写广告规则被忽略；
* `GM_setValue / GM_deleteValue / GM_registerMenuCommand` 要求 `id` 必须是
  **已安装的脚本**，否则直接忽略。

**4. 加固：用户脚本安装与 `@require` 依赖下载**

`parse_url()` 与 `@require` 下载同样改走 `safefetch.request()`——拖一个链接进来
不能再让本程序去访问内网或本地文件。

**5. 测试**

新增 `tests/test_security_hardening.py`（33 用例）：scheme 与内网地址拦截、
危险请求头过滤、`file://` 读取回归、GM 各分支权限、`lite:allow` 精确匹配、
跨源 web message 拦截。原有 270+ 用例保持不变。

### 1.7.5

**1. 新增油猴脚本（用户脚本）支持**

* 兼容 Greasemonkey / Tampermonkey 元数据：`@match / @include / @exclude /
  @run-at / @grant / @require`；内置 GM API 兼容层（GM_getValue / GM_setValue /
  GM_addStyle / GM_xmlhttpRequest 等 13 个接口）；
* GM 数据与书签同一套 **AES-256-GCM** 加密存储；`GM_xmlhttpRequest` 由宿主代发，绕过同源限制；
* **安装前先问你**：访问 `.user.js` 时先下载解析并弹确认框（列出名称/版本/说明/
  生效范围/申请权限），**默认按钮是「取消」**，取消则磁盘不留任何文件；
* 「工具 → 油猴脚本管理」(`Ctrl+Shift+U`)；界面里直达
  **油猴官网 <https://www.tampermonkey.net/>** 与 Greasy Fork，**程序不预装任何脚本**；
* 实测（真实 WebView2 + 真实页面）：标题改写、DOM 插入、GM_addStyle、
  GM_setValue 落库四条链路全部通过。

**2. 系统要求**

* 本程序要求 **Windows 10 或 Windows 11（64 位）**，更早的 Windows 不支持；
* 安装程序在解包前检查系统版本，不满足时直接说明原因并退出（退出码 3），不会装完才发现打不开；
* --env-report 诊断报告新增「系统支持」一行，便携版附带 检查系统版本.bat 可先自查。

**3. 测试**：新增 `tests/test_userscripts.py`（29 用例）与
`tests/test_oscompat.py`（16 用例），补 58 条英文译文；
本地 270 个用例 / 249 个子测试通过，ruff 无告警。

### 1.7.4

**1. 修复英文界面下工具栏按钮被挤出可视区**

* 现象：同一窗口宽度下，中文 XP 工具栏可见「后退 … 下载 历史 无痕 设置」，
  切到英文后只剩到「下载」——**历史 / 无痕 / 设置三个入口消失**
  （快捷键仍在、功能没坏，但入口不见了）。
* 原因：经典主题用「图标 + 文字」按钮，英文标签明显更长（主页 → Home page、
  收藏夹 → Favorites、无痕 → Incognito）。实测各按钮 sizeHint 之和：
  中文 XP **800px**、英文 XP **1030px（+29%）**、英文纯图标 **356px**。
  所有 action 都是无条件 addAction，放不下就被挤出可视区，且没有 `>>` 溢出提示。
* 修复：英文界面下经典主题自动降为纯图标（`if is_english(): show_text = False`）。
  只影响 XP / 2000，现代主题本来就是纯图标；**只改显示风格，没有删除或隐藏任何 action**
  （测试断言 13 个 action 在「中/英 × 六套主题」共 12 种组合下数量一致且都可见）。

**2. 修复打开浏览器主页黑屏**

* 现象：空白页（`about:blank`、「使用空白页」启动、首帧之前的加载空窗）
  表现为**一片纯黑**，实测页面区域 RGB ≈ (18,18,18)。
* 原因：WebView2 默认背景透明，空白文档没有内容可画，透出黑色合成面。
* 修复：显式设置 `DefaultBackgroundColor = White`
  （**必须先 `clr.AddReference("System.Drawing")`**，否则 import 抛异常被吞、设了没效果），
  并在引擎就绪与 DOM 加载后注入白色底（about:blank 不执行文档创建期的注入脚本）。
  实测 (18,18,18) → **(255,255,255)**。
  注入只在 html 与 body **都**没有背景时才动手、且只设 html——
  否则会顶掉网站自己的背景色（inline 优先级高于样式表），
  或让 body 背景不再铺满画布。复验：空白页 (255,255,255)、演示页 (247,249,252)。

**3. 修复「创建桌面快捷方式.bat」不能运行**

* 现象：执行时报 `'E' is not recognized as an internal or external command`、
  `Value does not fall within the expected range.`，快捷方式属性全是空。
* 原因：仓库里三个 `.bat` 都是 **LF 行尾**（0 个 CRLF），
  而 cmd.exe 需要 CRLF——LF 会拆碎 `if (...)` 块与变量展开，`%EXE%` 于是展开为空。
* 修复：三个 .bat 全部转 CRLF；重写创建快捷方式脚本，只把 ASCII 传给 PowerShell，
  路径改用 `$env:` 传参并增加失败分支。实测快捷方式目标 / 工作目录 / 图标 / 说明全部正确。

**4. 测试跨平台修复（Linux 上 4 个用例失败）**

`tests/test_engine_pages.py` 的 `_path_of()` 用 `lstrip("/")` 还原 file:// 路径，
只对 Windows 成立；改用 `urllib.request.url2pathname()`
（须传 `urlsplit(...).path`，传完整 URL 会把 `file:///` 留在结果里）。

**5. 文档**

* 重截 `screenshot-main.png`（中文，v1.7.4）与 `screenshot-en-main.png`（英文，按钮齐全）；
* `screenshot-flash.png` 改为**内置 Ruffle 实际运行 Flash 小游戏**的画面，
  不再与 `screenshot-video-check.png` 共用同一张图；
* 删除与 `screenshot-main.png` 完全相同的 `screenshot-theme-xp.png`，
  README 引用改指 `screenshot-main.png`；`docs/` 内已无重复图片。

**验收**：本地 225 个用例 / 236 个子测试通过；`ruff` 无告警；
用户数据格式未变；未改动 `safefetch.py`；未删除任何工具栏 action。

### 1.7.3

**1. 修复：打开浏览器后「主页」在部分入口打不开**

* 现象：地址栏里的地址看着是对的，页面却加载失败——尤其是首页写成
  `cn.bing.com` 这种**不带协议头**的写法时，启动能打开、点「主页」却打不开。
* 原因：程序里本来就有 `normalize_homepage()` 负责补全这类写法，但**只有启动路径调用了它**：
  工具栏「主页」按钮、错误页的「回到主页」、「＋ 新标签页」都是把原始配置直接交给内核的。
* 修复：新增唯一解析入口 `MainWindow.home_url()`——补全协议头
  （`cn.bing.com` → `https://cn.bing.com`、`localhost:8123` → `http://localhost:8123`）；
  补全后仍没有协议头说明填的是关键字，改由默认搜索引擎打开；首页为空则回退默认首页；
  **四个入口全部改走它**。
* 新增 `tests/test_home_url.py`（8 个用例 / 15 个子测试），并加了静态检查：
  除 `home_url()` 自身外，代码里不允许再直接读 `config.homepage`，防止以后新增入口时又绕过补全。

**2. 哈基米主题重绘为可爱风**

v1.7.2 的哈基米主题观感不及预期：暗棕橙配色偏"土"，猫爪与箭头两个元素硬叠在一起
（停图像"棉花糖 + 叉"、刷新环被箭头压断、小图标里的猫爪变成噪点）。本版整体重做：

* **配色**：柔和樱花粉——标题栏 `#FFE7F0 → #FFA8C8` 渐变、奶白面板 `#FFF8FB`、
  玫红描边 `#F2B9CE`、粉色强调 `#FF7BA9`；圆角由 12 放大到 14，导航胶囊半径 14、高度 34；
* **后退 / 前进**：圆胖的粗描边箭头，猫爪嵌在箭头**开口处的空白**里（不再互相遮挡），
  肉垫带内层高光；
* **停止**：圆胖实心叉号，中心**镂空**一枚猫爪——一个造型 + 一块负空间，干净不糊；
* **刷新**：粗圆环箭头，圆心留出空隙放猫爪；
* **主页**：**猫耳朵小屋**（屋顶两侧伸出两只实心小耳朵）+ 门里一枚猫爪，一眼就懂又最可爱；
* 其余工具栏图标的猫爪点缀同样改用粉色系；
* 新增 `_paw_hole()`：用 `CompositionMode_Clear` 在实心剪影上挖出猫爪，缩到 16px 也不糊；
  并修掉一处坐标 bug（比例被重复乘 `s`，导致箭头被画到画布外、只剩猫爪）；
* `tests/test_ui_themes.py` 新增 `CatCuteStyleTests`（6 个用例）把设计固化。

**3. 「关于」里的界面风格改为随当前 UI 变化**

* 现象：无论用哪套主题，「关于」都显示「界面风格：Windows XP (Luna)」。
* 原因：这段文案在 `AboutPanel` 里**写死**成字符串，从未读过当前主题；
  而且整段 info 是普通 f-string，没有接入翻译层，英文界面下这一段仍是中文。
* 修复：「界面风格」读取 `theme.current().name` 并过 `tr()`，主题名同样跟随界面语言
  （英文下显示 `Hakimi (Cat)` / `HarmonyOS`）；整段 info 改成带 5 个占位符的 `trf` 模板
  并补英文译文；面板内加 500ms 轻量定时器同步文本，已经打开的「关于」也会随主题切换立刻更新。
* 新增 `tests/test_about_style.py`（5 个用例 / 7 个子测试），含防止再次写死的静态检查。

**4. 其它**

* 重新截取受影响的截图：哈基米主题整窗、以及展示「界面风格：哈基米（猫猫）」的「关于」；
* 本地全量 211 个用例 / 206 个子测试通过，`ruff` 无告警；用户数据格式未改动。

### 1.7.2

**1. 各系统风格的导航按钮与图标重构，删除 win11 主题**

* 每套主题的**后退 / 前进 / 停止 / 刷新 / 主页**按钮按各自系统重新排版与绘制：
  XP/98 保持图标+文字的经典 IE 样式；**Win7** 用连体 Aero 按钮（后退/前进拼接、悬停高亮）；
  **Win8.1** 扁平无圆角、纯图标；**Win10** 细线 Fluent 箭头；**HarmonyOS** 圆形悬停底 + 强调色；
  **哈基米** 采用 Win11 风格的胶囊悬停底与连体布局。
* **哈基米主题的按钮图标在表意的同时都带猫爪元素**：后退/前进＝箭头接猫爪、
  停止＝猫爪托叉号、刷新＝环形箭头中心猫爪、主页＝屋顶上踩猫爪印；
  其余工具栏图标也改为暖橙色描边并点缀猫爪。
* 保留各主题原有的**边框风格**（标题栏渐变、圆角、边框配色），只重做控件与图标。
* **删除 win11 主题**（其 Mica 外观由哈基米主题承载，后者即 Win11 风格 + 猫爪）；
  旧配置里若写着 `win11` 会自动回退到哈基米主题，不会出现未知主题。
* 新增 `tests/test_ui_themes.py`（20 个用例 / 104 个子测试）：主题清单与回退、
  导航字段合法性、五种风格下全部图标均能正常绘制且互不相同、
  猫爪图标含暖色、图标缓存按风格区分、样式表包含导航规则。

**2. 新增中英双语界面**

* 新增 `litebrowser/i18n.py`：以**中文原文为键**的翻译层，提供
  `tr()`（单条）、`trf()`（带 `{0}` 占位符）、`tr_text()`（长文本逐行）、
  `tr_html()`（内置页面短语级）；中文环境下 `tr()` 原样返回、零开销。
* 新增 `litebrowser/catalog_en.py`（**947 条**英文译文，自动生成）与
  `catalog_extra.py`（手工条目：错误页文案、主题名、内核名、默认书签等）。
* 界面文字已全面接入：**717 处**、覆盖 13 个界面模块，由 AST 工具自动包装
  （f-string 重写为 `trf("模板 {0}", 表达式…)`）。
* 「设置 → 外观」新增**界面语言**下拉（中文（简体）/ English）；
  切换后写入配置，重启程序整体生效；英文环境下首次运行生成的默认书签标题也是英文。
* 内置错误页 / 可疑网址提示页 / 视频自检页 / 帮助正文 / 环境报告
  通过 `tr_html` / `tr_text` 做短语级翻译，未翻译到的部分保持中文，界面不会出错。
* 新增 `tests/test_i18n.py`（21 个用例）：语言清单与归一化、中文模式原样返回、
  英文模式命中译文、未知字符串回退、占位符一致性与坏模板容错、
  长文本替换与保留、**覆盖率**（621 条界面字面量逐一验证真能翻成英文）、
  以及**零中文残留**（子进程复现真实启动顺序，覆盖 21 个帮助主题与两个内置页）。

**3. 修复国际化过程中发现的 4 个真实缺陷**

* **打开设置会弹模态框并阻塞**：载入配置时 `setCurrentIndex` 触发语言下拉的
  `currentIndexChanged`，处理函数弹出"语言已切换"提示框；现用载入标志位屏蔽信号，
  并且值没变化就直接返回。
* **帮助里主题名/引擎名仍是中文**（"Windows 98 / 2000 经典、哈基米"）：
  插值处也走 `tr()`，并补上内核名译文。
* **短语替换把中文句子切碎**：实测 `直接使用 IP 地址访问` 被替换为
  `直接使用 IP Address访问`，还出现过 `On startupAutomatic` 这类拼接病句；
  现限制"只替换短短语、且短语必须独立出现（两侧不能紧邻其它中文）"，
  长文本改为只做整行匹配，宁可保留中文也不产生病句。
* **模块级 `tr()` 在导入期执行**：`main.py` 顶部导入界面模块发生在读取
  `ui_language` 之前，导致 61 处模块级 `tr()`（UA 预设名、诊断项名称等）
  被永久固定在中文；现把界面模块的导入移入 `main()`，**先定语言再导入**。

**4. 文档：README 改为中英双语，全部截图重新截取**

* README 顶部增加语言切换，正文同时提供**中文全篇**与 **English** 全篇。
* **全部 26 张截图重新截取**：7 套 UI 主题 + 深色模式 + 主界面 +
  6 个设置页 + 历史 / 下载 / 气泡 / 帮助 / 关于 / 错误页 / 警告页 / 视频自检 /
  广告屏蔽 / 启动画面 / 安装向导，并新增**英文主界面**与**英文设置页**两张。
* 截图改用**本地示例页**渲染（`http://localhost:8123/`），
  不含广告、登录框与第三方站点内容，可离线复现。

### 1.7.1

本版修一个多标签页正确性缺陷、一个用户直接反馈的地址栏问题、
一个会随使用时间变差的性能问题，并让数据解密工具摆脱 Qt 依赖；
**用户数据格式完全不变**。

1. **修复多标签页错误页互相覆盖**：内置错误页原先用实例级计数器命名
   （每个标签页都从 1 开始 → 同名文件），还会删光共享目录下所有
   `internal-*.html`；结果 A 标签页的错误页被 B 删除/覆盖，刷新后变成
   「文件不存在」。现改为随机 UUID 命名 + 只按时间回收超龄孤儿文件。
2. **修复地址栏回车"没反应"**：用户正在输入时，页面加载完成/重定向上报的
   URL 会把地址栏内容覆盖成旧网址，回车于是"导航到旧网址"；
   现在地址栏有焦点且内容被改动过时不再覆盖，提交后再显示规范化网址。
3. **历史记录改为合并写盘**：原先每次访问都在 UI 线程做
   「全量序列化 + AES 加密 + 同步写盘」，记录越多越慢；
   现由 2 秒定时器统一落盘，退出时 `flush_now()` 保证不丢数据
   （实测连续 20 次访问由 20 次写盘降为 1 次）。
4. **解密工具不再依赖 PySide6**：新增零依赖的 `litebrowser/version.py` +
   包级惰性导入，未安装 Qt 的环境也能用 `tools/decrypt_data.py` 抢救数据
   （数据恢复场景下要求先装 200MB+ 的 Qt 并不合理）。
5. 测试用例 104 → **149**，`ruff` 无告警；另修复非中文系统上命令行工具的中文输出崩溃。

### 1.7.0

本版是一次**安全与工程质量迭代**（按外部 Code Review 清单执行），
不改变产品定位、界面风格与用户数据格式。

1. **安全加固（P0）**
   * **修复 Ruffle 代理的 SSRF 风险**：改为手动逐跳处理跳转（最多 5 次），
     每一跳都重新校验——只允许 `http` / `https`，解析出的**全部** IP 必须是公网地址
     （拒绝 `127.0.0.1`、内网段、`::ffff:127.0.0.1` 等），
     **TCP 连接钉死在已校验的 IP 上**（Host 与 TLS SNI 仍用域名，防 DNS 重绑定），
     并限制响应体积、只接受真正的 SWF（拒绝防盗链 HTML 页面）；
   * **代理不再把 Referer 当唯一授权**：改为按播放会话发放随机 **token**
     （`secrets.token_urlsafe`，带过期与数量上限；随文档轮换、关闭标签页即失效，
     不写入历史记录）。
2. **语义与文案修正（P1）**：明确 netsec 是**本地启发式规则**而不是恶意网址库
   （页面与设置里加免责声明）；「恶意网址」→「**可疑网址**」，
   「安全连接（HTTPS，已加密）」→「**HTTPS 加密连接**」（HTTPS 只说明传输层加密，
   不代表网站可信）；QtWebEngine 弹窗判定改用**用户手势时间窗**；
   AdBlock 注入脚本改为**脏标记 + `requestAnimationFrame` 批处理**；
   101 处静默 `except: pass` 改为带说明的日志（`LITE_BROWSER_LOG=1` 可输出）；
   加密库缺失时**弹窗让用户选择**继续明文或退出，不再静默降级。
3. **架构改进（P2）**：新增 `EngineCapabilities` 能力描述（界面按能力判断，
   不再比较 `engine_id`）、`EngineState` 状态机、`TaskBridge`（统一 .NET Task 轮询）；
   DNS 预解析补充隐私说明（默认仍关闭）。`browser.py` 的拆分**留待后续版本**。
4. **测试与 CI（P4 / P5）**：新增 `tests/` 共 **104 个单元测试**
   （SSRF 防护、Ruffle token、netsec 误报漏报、AdBlock、加解密、历史/下载/配置/地址栏），
   以及 GitHub Actions 工作流（windows-latest 上跑 `pytest` + `ruff`）。
5. **顺带修复**：地址栏输入 `localhost:8000`、`lite:video-check` 不再变成搜索词；
   下载完成后进度显示 100%；解密失败统一抛 `VaultError`。

### 1.6.95

1. **移除 macOS 界面风格**（观感不佳）：界面风格现为 8 种
   （XP / 2000 / HarmonyOS / 哈基米）；
   旧配置若保存的是 macOS 会**自动回退到 XP**，不会出现空白界面。
   同时删掉了配套的红黄绿灯圆点绘制与左侧按钮布局代码。
2. **内置 Flash 内容兼容（Ruffle 0.6.0）**：
   > 勘误（v1.7.8）：当时的表述是「4399 等 Flash 小游戏可玩」，实测复核后确认过于乐观——Flash 游戏仅有极小概率能正常运行，不保证可用。
   * 官方 Flash（PPAPI 插件）自 Chromium 88 起被**彻底移除**，无法再集成；
     这里用的是 GitHub 开源项目 **Ruffle**（Rust 编写的 Flash 运行时，
     编译为 WebAssembly），无需插件、**无广告**，
     并以 `polyfills` 伪造 Flash 插件条目，让老站点不再提示"请安装 Flash"；
   * **本地资源供给**：WebView2 的 `WebResourceRequested` 拦截虚拟域名
     `https://ruffle.litebrowser.local/*`，把 `lib/ruffle` 里的文件按 MIME
     返回给网页（含 `application/wasm` 与 CORS 头）；
   * **.swf 代取代理**：自托管 Ruffle 只能抓取带 CORS 头的资源，
     而多数 Flash 站点（如 4399 的 `s7.4399.com`）并不发这些头，
     直接抓会报"被 CORS 策略阻止"。程序在文档创建时先注册一个
     MutationObserver，把 `<embed>/<object>/<param>` 的 swf 地址改写成
     `ruffle.litebrowser.local/proxy?url=...`，由 Python 代取后带回 CORS 头；
     代理只允许 http/https + 以 `.swf` 结尾 + 非内网主机，且仅服务本程序播放页；
   * **.swf 直接播放**：地址栏输入 .swf、命令行传入 .swf（含双击文件关联）
     都会打开内置播放页，而不是把文件下载下来；
   * 开关在「设置 → 网络 → Flash 兼容（Ruffle，无广告）」，默认开启；
   * 实测：4399 的真实 Flash 游戏（`/flash/34111.htm` → `29.swf`，349 KB）
     在**打包版**里正常渲染并可交互。
3. **用户手动标记广告弹窗并屏蔽**：`Ctrl+Shift+A` 进入点选模式
   （红框实时高亮 + 选择器提示），点一下即记录规则并立即隐藏；
   选择器优先取 id、其次取稳定的 class 组合，命中过多时自动收紧；
   规则按域名存于 `adblock.json`，注入 `display:none !important`
   并用 MutationObserver 持续补刀（对付"隐藏后又重新插入"的广告）。
4. **拦截网页自动弹窗**：WebView2 用 `NewWindowRequested.IsUserInitiated`、
   QtWebEngine 用页面焦点判断，非用户点击触发的弹窗直接丢弃，
   状态栏提示本次拦截数量。
5. **Ruffle 体积裁剪与诊断接入**：实测页面只加载
   `core.ruffle.c80159b….js` 与 `826bb093….wasm`，
   已删掉另一套（扩展用）core/wasm 与 sourcemap，从 28 MB 降到 **14.1 MB**；
   「设置 → 内核与环境」与 `--env-report` 现在会报告 Ruffle 版本与体积。
6. **修复命令行/双击打开 .swf 不走内置播放页**的问题（`new_tab` 也应用 .swf 重定向）。
7. 帮助系统更新到 21 个主题，新增「Flash 小游戏（无广告）」「广告与弹窗拦截」。
8. 版本号更新为 **1.6.95**。

### 1.6.91

1. **修复设置页在浅色环境下"黑底 + 深灰字"看不清的问题**（根因修复）：
   当 Windows 处于深色模式时，Qt 的默认调色板本身就是深色的，凡是样式表
   没有显式配色的控件（设置页的滚动区、分组框、提示框等）都会画成 `#1E1E1E` 黑底，
   浅色主题下就成了"黑底深灰字"。现在程序会用**当前主题的调色板**覆盖 Qt 默认调色板
   （`QPalette` 的 Window/Base/Text/Button/Highlight 等角色），
   所有未显式配色的控件底色都会跟随主题；同时把浅色主题的次要文字颜色加深，
   进一步提升对比度。
2. **新增 4 套 UI 风格，共 9 套**：
   * **Windows 11**：扁平标题栏 + 强调色底边、9px 圆角、Mica 风格的浅灰面板；
   * **macOS**：红黄绿三个圆点位于**标题栏左侧**、标题居中、10px 圆角（悬停圆点才显示符号）；
   * **HarmonyOS（鸿蒙）**：白色扁平标题栏 + `#007DFF` 强调线、8px 圆角、浅灰面板；
   * **哈基米（猫猫）**：暖奶油配色、12px 大圆角、标题栏带**猫爪印**图案。
   > 顺带修掉一个布局缺陷：`setFixedSize()` 不会把尺寸策略设为 Fixed，
   > 标题栏按钮会被布局撑开来（macOS 主题下三个圆点散落在标题上），现已修正。
3. **底边栏显示版本号**：状态栏最右侧常显 `v1.6.91`（点击打开「关于」）。
4. **WebView2 环境自动诊断与一键修复**：新增「设置 → 内核与环境」，
   自动检测操作系统与位数、WebView2 运行时（注册表，含用户级安装）、随程序分发的
   组件文件、pythonnet / clr_loader / cffi、.NET 运行时、数据目录可写性，
   逐项显示状态与处理建议；缺运行时可直接**从微软官方下载引导安装器并安装**
   （实测下载 1.76 MB，签名有效），也可复制或保存诊断报告。
5. **深色 / 浅色选择会被记住**：新增「查看 → 深色模式」(`Ctrl+Shift+D`) 快捷切换，
   立即写入配置，下次启动保持上次选择（设置里的切换同样保存）。
6. **命令行环境自检**：`lite browser.exe --env-report` 不打开界面，
   直接做一次环境诊断并把报告写到数据目录的 `env-report.txt`（窗口程序另弹提示框），
   适合网页完全打不开、进不了设置界面时使用。
6. **历史记录搜索高亮**：历史窗口按标题或网址搜索时，
   **命中的关键字以荧光笔底色高亮**，选中行也清晰可读；计数栏会提示已筛选。
7. **下载完成气泡提示**：下载完成后右下角弹出气泡，
   文案为「一只路过的哈基米 🐱 帮你将「文件名」放在了：路径，喵喵。」
   可点 ✕ 关闭；鼠标停在上面时不消失，移开后 2 秒关闭，无人操作则 5 秒自动关闭；
   点气泡本体直接打开所在文件夹（支持多个气泡堆叠）。
8. 帮助系统同步更新到 19 个主题（新增「内核与环境诊断」，并补充视频、下载、
   历史、主题等章节的新特性说明）。
9. 版本号更新为 **1.6.91**。

### 1.6.5

1. **修复后台标签页挂起会打断视频播放的问题**：1.6.0 引入的「后台标签页自动挂起」
   会把正在播放音频/视频的标签页一起挂起，导致切到别的标签页后视频/直播中断。
   现在挂起前会检查 WebView2 的 `IsDocumentPlayingAudio`
   （QtWebEngine 用 `recentlyAudible()`），**正在播放的标签页会自动跳过挂起**，
   手动点「立即挂起后台标签页」也会跳过。
2. **新增「帮助 → 视频播放自检」**：一键打开自检页，直接显示当前渲染引擎、
   WebView2 版本、User-Agent、H.264 / AAC / H.265 / AV1 支持情况、
   MediaSource 与加密媒体支持，并播放一段测试视频；
   若当前内核不支持 H.264（例如 QtWebEngine），页面会给出切换内核的具体步骤。
3. **帮助新增「视频播放（哔哩哔哩等）」章节**，说明常见原因：
   内核选择、番剧/高清需要登录、后台挂起、缓存问题等。
4. **减少不必要的干预**：关闭图片加速时才调用 DevTools 的 `Network.setBlockedURLs`，
   正常浏览时不再启用网络域，避免对视频分片等流式加载产生任何影响。
5. 版本号更新为 **1.6.5**。

### 1.6.1

1. **修复深色模式下设置页文字看不清的问题**：设置页里原先用硬编码灰色写的说明文字
   （例如「数据加密」的状态行、"开启后…"提示行）在深色背景上几乎不可见。
   现在改为由主题样式表驱动的**文字角色**（hint / info / dim / error / warning / heading / card），
   深色浅色自动切换对比度，所有对话框（含查找栏、Cookie 管理器、证书对话框）
   在切换主题时立即重绘，不再残留旧配色。
2. **帮助菜单加入完整功能说明**：新增「帮助 → 使用帮助(F1) / 快捷键一览 / 功能说明 / 常见问题」，
   共 17 个主题，逐项解释每个功能的作用与用法。其中
   **快捷键、UI 风格列表、渲染引擎、搜索引擎、UA 预设等内容直接从程序读取**，
   功能增删后帮助会自动同步，不会过期。
3. **启动速度优化**（实测数据）：
   * **修复首页打开慢/打不开的问题**：程序原先使用 .NET **CoreCLR** 托管 WebView2，
     在打包后的程序里每次启动都要花 **6.4 秒**初始化运行时；
     现已改用 Windows 自带的 **.NET Framework**（保留 CoreCLR 作为回退），
     实测 .NET 初始化 **6.4 秒 → 0.5 秒**，首页打开时间 **约 9 秒 → 约 2.7 秒**；
   * 样式表改为在窗口构造完成后再一次性应用（Qt 只需对控件树做一次 polish），
     主窗口构造耗时 **452 ms → 55 ms**；
   * 状态栏改为单个容器承载，避免 `QStatusBar.addWidget` 每次重新排版并 polish
     （5 次调用约 350 ms）；
   * 新增**启动画面**：进程启动约 **0.19 秒**即可看到界面（首次安装后约 0.2 秒、
     主窗口约 1.2 秒），并且**一直显示到渲染引擎就绪**，不会再出现"空白标签页"；
     状态栏同时显示"正在启动渲染引擎…"；
   * WebView2 环境改为**启动时预热 + 全标签页共享**，多标签共用同一个环境。

   实测启动耗时（打包版，热启动）：启动画面 0.15 s → 主窗口 1.16 s →
   引擎就绪 2.15 s → 首页加载完成 **2.66 s**。

4. **新增桌面快捷方式**：菜单「工具 → 创建桌面快捷方式 / 创建开始菜单快捷方式」，
   便携版用户也能一键生成图标（不依赖安装程序）。

5. **首页地址自动补全**：过去如果在设置里把首页填成 `cn.bing.com`（没有 `https://`），
   保存后下次启动会打不开；现在保存与启动时都会自动补全协议头。

6. **测试数据隔离**：新增 `LITE_BROWSER_DATA_DIR` 环境变量可指定数据目录，
   便于测试或把数据放到任意位置。

### 1.6.0

1. **性能优化**：后台标签页闲置后自动挂起（WebView2 `TrySuspendAsync` /
   QtWebEngine `Frozen` 生命周期），切回标签页自动恢复且不丢页面状态；
   隐藏标签页停止渲染；新增 DNS 预解析、平滑滚动、图片开关、磁盘缓存上限等选项
   （WebView2 通过命令行开关与 DevTools 协议生效）；
   「设置 → 性能」实时显示主进程内存、磁盘缓存、标签页数与挂起数量，并可一键挂起 / 清理缓存。
2. **Cookie 与基础缓存管理**：新增「Cookie 与缓存管理」窗口（`Ctrl+Shift+Del`，
   入口整合在「设置 → 隐私与安全」与「工具」菜单）：列出全部 Cookie
   （域名 / 名称 / 路径 / 安全标记 / 过期时间）并支持关键字筛选、删除所选、删除全部、
   删除会话 Cookie；同时提供清除缓存、清除站点数据（localStorage / IndexedDB）与
   一键清理全部浏览数据，并显示缓存与配置目录的实际占用。
3. **自定义错误页（猫追鼠标）**：网络错误与 HTTP 4xx/5xx 显示自绘错误页，
   页面里的**猫会追着鼠标指针跑**，走路留下脚印，靠近时跳一下；
   同时显示状态码、中文说明与网址，并提供重新加载 / 返回上一页 / 回到主页。
4. **HTTPS 证书校验与恶意网址警告**：证书异常弹出详情对话框由用户决定，
   可开启严格模式直接拒绝；地址栏左侧新增连接安全性指示（挂锁 / 警告）；
   新增恶意网址本地判定引擎（黑白名单 + 启发式规则），命中后显示红色警告页。
5. **网页保存与打印**：支持另存为 **MHTML 单文件** / 完整网页 / 仅 HTML，支持 **打印**
   （WebView2 调起系统打印，QtWebEngine 生成打印预览 PDF）与 **导出 PDF**。
6. **界面自定义**：新增 **Windows 98 / 7 / 8.1 / 10** 四套 UI 风格（与 XP 共五套），
   支持**深色 / 浅色**模式与**自定义边框颜色**，切换立即生效无需重启；
   设置页改为可滚动布局。
7. **User-Agent 可修改**：内置十余种预设（Windows Chrome/Edge/Firefox、macOS Safari、
   Linux、Android、iPhone/iPad、微信），也可完全自定义，实时预览生效值。

### 1.1.0086（分发版）

* 新增 Windows 安装包：单文件安装程序，带安装向导、快捷方式、
  控制面板卸载项与独立卸载程序；支持 `/S` 静默安装与 `/DIR=` 指定目录；
  同时提供免安装便携版压缩包。

### 1.1.0086

1. **新增内置下载模块**：统一下载目录与进度管理，首次下载由用户设定保存目录并记住，
   之后默认使用该目录，可在下载窗口或「设置 → 常规」随时修改，
   也可勾选“每次下载都询问”；支持进度 / 大小 / 状态显示、打开文件与所在文件夹、
   取消、删除、清除已完成，下载记录加密保存。
2. **新增历史记录模块**：按日期分组展示，**每条记录标注打开的日期（含星期）与时间**，
   同一地址自动合并并统计访问次数；支持搜索、双击打开、删除、按时间范围清除、清空全部；
   可在设置中关闭记录或设定保留天数。
3. **新增无痕浏览模式**：工具栏按钮 / `Ctrl+Shift+N` / 设置 → 隐私与安全 三处开关；
   开启后不写入历史，Cookie 与缓存仅存内存（WebView2 InPrivate / QtWebEngine 内存 profile），
   状态栏显示红色标识。
4. **新增数据加密保护**：书签、历史、下载记录改为 **AES-256-GCM** 加密存储，
   主密钥由 Windows DPAPI 保护，并支持设置口令（scrypt）；
   附带解密工具 `tools/decrypt_data.py` 与菜单「工具 → 导出明文数据」，
   旧版明文 JSON 自动迁移。
5. 设置新增「隐私与安全」页，常规页新增下载目录设置；新增「工具」菜单。

### 1.1.0

1. **新增 Edge WebView2 渲染引擎，解决 HTML5 视频无法播放的问题。**
   Qt 官方 QtWebEngine 二进制包不含 H.264/AAC 专有编解码器，
   导致哔哩哔哩等站点提示“不支持 HTML5 播放器”；
   现优先使用系统自带的 Edge WebView2 内核（含完整编解码器），QtWebEngine 作为回退。
2. 新增引擎抽象层（`engine.py` / `wv2engine.py` / `qtengine.py`）。
3. 「设置 → 外观」新增渲染引擎选择；「设置 → 关于」显示引擎与解码能力。
4. 新增 `F12` 开发者工具。

### 1.0.1

1. **修复：必应搜索结果点击后无法打开。**
   Qt6 的 `QWebEnginePage` 已移除 `view()` 方法，导致 `createWindow()` 抛
   `AttributeError` 并返回 `None`，而必应结果页链接恰好都是 `target="_blank"`。
   现改为保存所属视图引用，搜索结果、`window.open()`、右键新标签页均可正常打开。
2. 关于信息中的版权年份改为 **2026**。
3. 新增命令行网址参数。

---

## 十五、使用的开源项目

本项目建立在以下开源项目之上，感谢作者与社区的无私付出：

| 项目 | 用途 | 许可证 | 地址 |
| --- | --- | --- | --- |
| **Ruffle** | 内置的无广告 Flash 运行时（Rust → WebAssembly），让 Flash 内容在现代内核中运行 | MIT / Apache-2.0 | <https://github.com/ruffle-rs/ruffle> |
| **qt-material** | HarmonyOS / 哈基米两套现代主题的基础控件样式（按钮、输入框、下拉框、标签页等），BSD-2-Clause 全文见 THIRD-PARTY-NOTICES.md | BSD-2-Clause | <https://github.com/dunderlab/qt-material> |
| **psutil** | 内存基准测试统计进程组内存（仅测试期使用） | BSD-3-Clause | <https://github.com/giampaolo/psutil> |
| **Qt for Python (PySide6)** | 全部界面、窗口、控件与主题绘制 | LGPL-3.0 | <https://github.com/qtproject/pyside-pyside-setup> |
| **Qt WebEngine** | QtWebEngine 渲染内核（回退方案） | LGPL-3.0 | <https://github.com/qt/qtwebengine> |
| **pythonnet** | Python 与 .NET 互操作，用于驱动 Edge WebView2 | MIT | <https://github.com/pythonnet/pythonnet> |
| **clr_loader** | .NET 运行时加载（.NET Framework / .NET） | MIT | <https://github.com/pythonnet/clr-loader> |
| **cryptography** | AES-256-GCM 加密与 scrypt 口令派生 | Apache-2.0 / BSD-3-Clause | <https://github.com/pyca/cryptography> |
| **CFFI** | cryptography 的底层 C 接口 | MIT | <https://github.com/python-cffi/cffi> |
| **PyInstaller** | 打包为单文件可执行程序（开发期工具） | GPL-2.0-or-later（含打包例外） | <https://github.com/pyinstaller/pyinstaller> |
| **Microsoft Edge WebView2** | 系统级 Chromium 渲染运行时与 SDK | 微软软件许可条款 | <https://learn.microsoft.com/microsoft-edge/webview2/> |

补充说明：

* 内置的 Ruffle 以 **MIT / Apache-2.0 双许可**分发，
  其许可证原文随程序一同提供（见 `lib/ruffle/LICENSE_MIT` 与 `lib/ruffle/LICENSE_APACHE`）；
* Qt / PySide6 以 **LGPL-3.0** 分发，本项目以动态链接方式使用，未修改其源码；
* Edge WebView2 运行时是 Windows 10 / 11 的系统组件，
  程序通过其官方 SDK 调用，不随本项目重新分发运行时本体；
* 本项目自身采用 **MIT 许可证**发布（见 [LICENSE](LICENSE)），
  与上述依赖的许可证相互兼容。

## 十六、免责声明

* 本项目仅供学习与个人使用，请遵守当地法律法规与所访问网站的服务条款；
* 内置的广告屏蔽为**用户手动标记**机制，不提供在线规则订阅，也不针对特定网站；
* Flash 兼容依赖第三方开源模拟器 Ruffle，其兼容性由该项目决定，
  本项目不对具体 Flash 内容的可用性作任何保证。

## 十七、许可证

本项目采用 **MIT 许可证**发布：

```
MIT License

Copyright (c) 2026 lvzian

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

第三方组件的许可证见上一章「使用的开源项目」。

---

## English

**Language**：[中文](#lite-browser) ｜ **English**

A lightweight browser written in **Python**, whose interface faithfully recreates the
**Windows XP (Luna)** look, with **four switchable themes** —
**Windows XP / Windows 2000 / HarmonyOS / Hakimi** — plus dark mode and a custom
border colour. The interface itself can be switched between **Chinese (Simplified) and English**.

Rendering is handled by two Chromium engines, chosen automatically:

* **Edge WebView2** (recommended) — uses the Microsoft Edge runtime that comes with the system,
  Chromium 154, with **full H.264 / AAC codecs**, so HTML5 video plays normally on sites such as bilibili;
* **QtWebEngine** — the engine bundled with Qt, the cross-platform fallback (the official binary
  packages only include the open-source codecs).

A built-in **Ruffle** runtime (the open-source Flash player, with no ads) offers **limited** compatibility with some Flash content (in testing, Flash games only ran in a very small fraction of cases; availability is not guaranteed)
directly, and the browser also offers **manual marking of web ads** for blocking plus **automatic popup blocking**.

> Author: **lvzian**　Version: **1.7.9**　Licence: **MIT**　Interface language: **Chinese (Simplified) / English**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-blue.svg)](#五使用方式)
[![Python](https://img.shields.io/badge/Python-3.13-3776AB.svg)](requirements.txt)

![Main window](docs/screenshot-main.png)

### Flash content compatibility and ad blocking

| Trying Flash content with Ruffle (limited compatibility, no plugin, no ads) | Manually marking and hiding ad elements (Ctrl+Shift+A) |
| --- | --- |
| ![Flash](docs/screenshot-flash.png) | ![Ad blocking](docs/screenshot-adblock.png) |

### Interface styles

Every theme's **navigation buttons are laid out and drawn for the matching system**: XP/98 use the
classic icon + text style, Windows 7 uses joined Aero buttons, Windows 8.1 is flat with no rounded
corners, Windows 10 uses thin Fluent lines, HarmonyOS uses a round hover background, and Hakimi
(Windows 11 style) uses a pill-shaped hover background with paw prints in every button icon.

Since v1.7.8 there are exactly **four themes** (Windows 7 / 8.1 / 10 were removed).
Every screenshot below comes from the real v1.7.8 build, captured at a uniform 1280×800
window, 125% DPI and the same test page.

**Windows XP (Luna)** — bright blue gradient caption, rounded corners, 3D buttons

| Main window | Settings |
| --- | --- |
| ![Windows XP main](docs/themes/xp/main.png) | ![Windows XP settings](docs/themes/xp/settings.png) |

**Windows 2000** — grey 3D controls, deep-blue gradient caption, square borders

| Main window | Settings |
| --- | --- |
| ![Windows 2000 main](docs/themes/win2000/main.png) | ![Windows 2000 settings](docs/themes/win2000/settings.png) |

**HarmonyOS** — Harmony blue, pill-shaped corners, soft layering; controls rendered by qt-material

| Main window | Settings |
| --- | --- |
| ![HarmonyOS main](docs/themes/harmony/main.png) | ![HarmonyOS settings](docs/themes/harmony/settings.png) |

**Hakimi (cute cat style)** — cream / sakura pink / warm yellow with paw and ear motifs

| Main window | Settings |
| --- | --- |
| ![Hakimi main](docs/themes/cat/main.png) | ![Hakimi settings](docs/themes/cat/settings.png) |

**The same control set under all four themes** (button, input, combo, checkbox, progress bar, slider):

| Windows XP | Windows 2000 |
| --- | --- |
| ![XP controls](docs/themes/xp/controls.png) | ![2000 controls](docs/themes/win2000/controls.png) |

| HarmonyOS | Hakimi |
| --- | --- |
| ![HarmonyOS controls](docs/themes/harmony/controls.png) | ![Hakimi controls](docs/themes/cat/controls.png) |

| Dark mode (can be combined with any theme) |
| --- |
| ![Dark](docs/screenshot-theme-dark.png) |

### Bilingual UI

| English main window | English Settings · Appearance (with the language switch) |
| --- | --- |
| ![English UI](docs/screenshot-en-main.png) | ![English settings](docs/screenshot-en-appearance.png) |

### Main panels and tools

| Settings · Engine and environment (self-check + one-click repair) | Settings · Network (Flash compatibility) |
| --- | --- |
| ![Engine](docs/screenshot-engine.png) | ![Network](docs/screenshot-network.png) |

| Settings · General | Settings · Appearance (four themes + language switch) |
| --- | --- |
| ![Settings](docs/screenshot-settings.png) | ![Appearance](docs/screenshot-appearance.png) |

| Settings · Performance (suspension and memory statistics) | Settings · Privacy and security (ad and popup blocking) |
| --- | --- |
| ![Performance](docs/screenshot-performance.png) | ![Privacy](docs/screenshot-privacy.png) |

| History (search keyword highlighting) | Download-complete toast |
| --- | --- |
| ![History](docs/screenshot-history.png) | ![Toast](docs/screenshot-toast.png) |

| Custom error page (a cat chasing the mouse) | Malicious URL warning |
| --- | --- |
| ![Error page](docs/screenshot-error-cat.png) | ![Warning page](docs/screenshot-warning.png) |

| Video playback self-check | Help topics (F1) |
| --- | --- |
| ![Video check](docs/screenshot-video-check.png) | ![Help](docs/screenshot-help.png) |

| Download manager | About |
| --- | --- |
| ![Downloads](docs/screenshot-downloads.png) | ![About](docs/screenshot-about.png) |

| Splash screen | Setup wizard |
| --- | --- |
| ![Splash](docs/screenshot-splash.png) | ![Setup](docs/screenshot-setup.png) |

---

## 1. Feature list

| Feature | Description |
| --- | --- |
| Chromium engine | Dual engine: Edge WebView2 (Chromium 154) / QtWebEngine (Chromium 140), chosen automatically at startup and switchable in Settings |
| Video playback | Under the WebView2 engine H.264 / AAC / MP3 are supported, so HTML5 video plays normally on sites such as bilibili |
| **Built-in download module** | `Ctrl+J` opens the download manager: progress, speed, size, status, open file / open containing folder, cancel, delete; **the save directory is set by the user on the first download** and reused afterwards, and can be changed at any time from the downloads window or Settings |
| **History** | `Ctrl+H`; entries are **grouped by date and each page is annotated with the date and time it was opened**, with **keyword search (matches highlighted like a highlighter pen)**, double-click to open, delete, clear by time range and clear all |
| **Download-complete toast** | When a download finishes a toast pops up in the bottom-right corner: "A passing Hakimi 🐱 has put 『filename』 in: path, meow." Dismiss it with ✕; it stays while the pointer rests on it and closes itself after 5 seconds without interaction; clicking the toast opens the containing folder |
| **WebView2 environment self-check and repair** | "Settings → Engine and environment": automatically checks the operating system and architecture, the WebView2 runtime (read from the registry), the component files, the pythonnet interop assemblies, the .NET runtime and whether the data directory is writable, reporting "OK / Note / Error" item by item with advice; a missing runtime can be **downloaded and installed from Microsoft in one click**, and the diagnostic report can be copied or saved; when no page opens at all, `lite browser.exe --env-report` generates the report straight from the command line |
| **Version in the status bar** | The current version is always shown at the right-hand end of the bottom bar (click it to open "About") |
| **Incognito mode** | Settings → Privacy and security, the toolbar button or `Ctrl+Shift+N` toggles it; once on, nothing is written to history and cookies and cache live in memory only (InPrivate for WebView2, an in-memory profile for QtWebEngine), with a red "Incognito" badge in the status bar |
| **Data encryption** | Bookmarks / history / download records are all stored encrypted with **AES-256-GCM**; the master key is protected by Windows DPAPI, or by a passphrase (scrypt-derived); a **plaintext export tool** is included (the menu "Tools → Export plaintext data" or `tools/decrypt_data.py`) |
| **Four themes** | Frameless window plus complete skins drawn in code: **Windows XP (Luna) / Windows 2000 / HarmonyOS / Hakimi (the cat)**, where HarmonyOS and Hakimi use **qt-material** (BSD-2-Clause) for base widget styling with a project overlay on top; **dark / light** modes are supported (the choice is remembered) and a **custom border colour** can be set (applied to both the title bar and the window border); switching takes effect immediately with no restart. **Every theme re-lays-out and redraws its back / forward / stop / refresh navigation buttons for that system** (XP / 2000 icon + text, HarmonyOS round hover, Hakimi pills + paws). Old theme settings (Win7 / 8.1 / 10 / 98) migrate automatically on upgrade |
| **User scripts (Tampermonkey)** | Loads `.user.js` files using the Greasemonkey / Tampermonkey metadata format: `@match/@include/@exclude/@run-at/@grant/@require` all supported, with a built-in GM API layer (GM_getValue/GM_setValue/GM_addStyle/GM_xmlhttpRequest and more); GM data is stored with the same encryption as bookmarks; **you are asked before anything is installed** (the default button is Cancel), manager at `Ctrl+Shift+U`, with a direct link to <https://www.tampermonkey.net/>; nothing is preinstalled |
| **Bilingual UI** | "Settings → Appearance → Interface language" switches between **Chinese (Simplified) / English**; menus, the toolbar, dialogs, hints, the built-in error page and the help text all have English versions; the translation table is keyed by the original Chinese strings and untranslated entries fall back safely to Chinese; restarting the program applies the change everywhere |
| **Flash content compatibility (Ruffle)** | Bundles the open-source **Ruffle 0.6.0** from GitHub (a Flash runtime written in Rust + WebAssembly): no plugin needed, **completely ad-free**, and it fakes a Flash plugin so old sites stop asking you to "install Flash"; the program serves Ruffle to pages through a virtual domain and rewrites the .swf addresses in the page so that they are **fetched on the page's behalf by this program** (getting around the CORS failures caused by sites that send no cross-origin headers); pasting a .swf address into the address bar makes the built-in player page try to load it. **Note: Flash games only run successfully in a very small fraction of cases; this feature does not guarantee that Flash games work and must not be treated as full Flash game support.** |
| **Ad and popup blocking** | **`Ctrl+Shift+A` manual marking**: enter pick mode, the element under the pointer is highlighted with a red outline in real time, and one click on the ad or overlay records a rule so it is hidden automatically the next time you open that site (dynamically inserted elements stay hidden too); rules are stored per site in `adblock.json` and can be viewed / deleted / cleared in "Tools → Ad blocking rules"; **windows that pop up without a user click are blocked automatically**, and the status bar shows how many were blocked |
| **Performance optimisation** | Background tabs **are suspended automatically** once idle (WebView2 `TrySuspendAsync` / QtWebEngine `Frozen` lifecycle) and resume when you switch back; hidden tabs stop rendering; optional DNS prefetching, smooth scrolling, an image switch and a disk cache limit; Settings shows live memory and cache usage |
| **Cookie and cache management** | "Settings → Privacy and security" and "Tools → Cookie and cache manager" (`Ctrl+Shift+Del`): lists every cookie (domain / name / path / secure / expiry) with search, delete selected, delete all and delete session cookies; plus clear cache, clear site data and a one-click clean-up of all browsing data |
| **Custom error page** | Network errors and HTTP 4xx/5xx show a hand-drawn error page: **a cat that chases the mouse pointer** (leaving paw prints as it walks and jumping when you get close), showing the status code, an explanation and the URL, with reload / back / home buttons |
| **HTTPS certificate validation** | A certificate problem opens a details dialog (site being visited, problem, issued to, issuer, validity period) and the user decides whether to continue; a "strict mode" can also be enabled to refuse outright; the left-hand side of the address bar shows connection security (padlock / warning) in real time |
| **Malicious URL warning** | A local scoring engine: blocklist / allowlist files (`blocklist.txt`) plus heuristics (raw IP address, non-standard port, punycode homoglyphs, `@` disguise, sensitive words, high-risk suffixes, over-long sub-domains, over-long URLs…); on a hit a red warning page appears where you can go back or choose "I understand the risk, continue" |
| **Page saving / printing** | File menu: Save as (**MHTML single file** / complete web page / HTML only, `Ctrl+S`), **Print** (`Ctrl+P`; WebView2 brings up the system print dialog, QtWebEngine produces a print-preview PDF) and **Export PDF** |
| **Editable User-Agent** | "Settings → Network": presets for Windows Chrome/Edge/Firefox, macOS Safari, Linux, Android, iPhone/iPad, WeChat and more, or a fully custom string, with a live preview of the value in effect |
| XP-style interface | Frameless window with a Luna blue gradient title bar, rounded corners and an XP-style toolbar / menu / tabs / status bar / scrollbars, with every icon drawn in code |
| Bookmarks | Favourites menu, bookmarks bar, `Ctrl+D` to add and an organiser (edit / delete / sort / open), stored encrypted |
| Full screen | `F11` or the menu "View → Full screen"; all toolbars are hidden in full screen, `Esc` leaves it, and HTML5 full screen inside pages is supported as well |
| Custom home page | "Settings → General" lets you set the home page address and supports "use current page / use default page / use blank page" |
| Settings - About | "Settings → About lite browser" shows the name, version, **author: lvzian**, the current rendering engine and its decoding capabilities |
| Multiple tabs | New / close / drag to reorder, a `+` button for a new tab, and `target="_blank"` opens a new tab automatically |
| Address bar search | Typing a keyword invokes the selected search engine (Bing / Baidu / Google / Sogou / DuckDuckGo) |
| Other | Back and forward, stop and reload, home, find in page (`Ctrl+F`), zoom, developer tools (`F12`), save as, view source, restoring the previous session and remembering the window position |
| External invocation | URLs can be passed on the command line: `"lite browser.exe" https://www.example.com` |
| **Help system** | "Help → Help topics" (`F1`): 21 topics explain what each feature does and how to use it; shortcuts, UI styles, rendering engines and UA presets are **read from the program**, so the help stays in sync automatically as features are added; the help text is translated in the English UI too |
| **Dark mode remembered** | "View → Dark mode" (`Ctrl+Shift+D`) toggles it quickly and writes the choice to the configuration, so the next launch keeps the last mode |
| **Video playback self-check** | "Help → Video playback self-check": shows the current engine, the WebView2 version, H.264/AAC/H.265/AV1 and MSE support, and plays a test video; when playback fails it gives the steps for switching engines |
| **Desktop shortcut** | "Tools → Create desktop shortcut / Create Start menu shortcut"; portable builds can generate them in one click too |
| **Startup optimisation** | About 0.19 s to show the splash screen and about 2.7 s to open the home page (packaged build, warm start); .NET Framework hosts WebView2, stylesheets are applied once at the end, the status bar uses a single container, and the WebView2 environment is pre-warmed at startup and shared by all tabs |

---

## 2. Rendering engines

| | Edge WebView2 | QtWebEngine |
| --- | --- | --- |
| Chromium version | Chromium 154 (updated with Edge) | Chromium 140 (updated with Qt) |
| H.264 / AAC | ✅ Supported | ❌ Not supported |
| Video sites such as bilibili | ✅ Plays | ❌ Reports "HTML5 player not supported" |
| Runtime dependency | The WebView2 runtime included with Windows 10/11 | None (bundled with the program) |
| Data directory | `%APPDATA%\LiteBrowser\webview2` | `%APPDATA%\LiteBrowser\profile` |

At startup the program detects what is available: if WebView2 can be used it is used, otherwise it
falls back to QtWebEngine. You can also force a choice in
"Settings → Appearance → Rendering engine" (restarting the program is required after switching).

---

## 3. Data encryption and the decryption tool

### Encryption

| Item | Description |
| --- | --- |
| Algorithm | AES-256-GCM (authenticated, tamper-proof) |
| Encrypted files | `data\bookmarks.dat`, `data\history.dat`, `data\downloads.dat` |
| File format | 4-byte magic number `LTB1` + version number + 12-byte random nonce + ciphertext |
| Master key | `master.key`, a 32-byte random key |
| Default protection | **Windows DPAPI** (`CryptProtectData`); only the same Windows account can unlock it |
| Optional protection | **Passphrase** (key derived with scrypt n=2^14, r=8, p=1), convenient for carrying data between machines; prompted for at startup |

"Settings → Privacy and security → Data encryption" lets you set or remove a passphrase and shows the
current encryption status.

### Decryption tool

**Option 1 (graphical interface)**: the menu "Tools → Export plaintext data…", then choose an output directory.

**Option 2 (command line)**:

```bat
rem 查看数据目录与加密状态
python tools\decrypt_data.py --list

rem 解密到 .\decrypted（DPAPI 保护的密钥需要同一 Windows 账户）
python tools\decrypt_data.py --out D:\备份

rem 设置过口令时
python tools\decrypt_data.py --password 你的口令 --out D:\备份

rem 指定数据目录（例如绿色便携模式）
python tools\decrypt_data.py --data-dir D:\litebrowser\data --out D:\备份
```

Export results: `bookmarks.json`, `history.json`, `downloads.json` (formatted plaintext JSON).

> Note: in DPAPI mode the key is tied to the Windows account, so it cannot be decrypted on another
> machine or under another account; if you need to move data between machines, set a passphrase in
> Settings first and then decrypt with that passphrase.

---

## 4. Directory structure

```
liulanqi/
├─ lite_browser.py          Program entry point (starting from source)
├─ litebrowser/             Main application package
│  ├─ main.py               Application initialisation (engine choice, vault unlock, styles, DPI)
│  ├─ browser.py            Main browser window (tabs, address bar, bookmarks bar, full screen, menus)
│  ├─ engine.py             Rendering engine abstraction layer and factory
│  ├─ wv2engine.py          Edge WebView2 engine backend (H.264/AAC, Ruffle asset serving)
│  ├─ qtengine.py           QtWebEngine engine backend (the fallback)
│  ├─ ruffle.py             Serving the built-in ad-free Flash runtime (Ruffle) and fetching .swf files on the page's behalf
│  ├─ safefetch.py          Restricted HTTP fetching with SSRF protection (per-hop validation + IP pinning)
│  ├─ logging_setup.py      Unified logging (off by default; LITE_BROWSER_LOG=1 writes to a file)
│  ├─ adblock.py            User-marked ad blocking (rule storage + picker script)
│  ├─ webview2doctor.py     Runtime environment self-check and one-click repair
│  ├─ videocheck.py         Video playback self-check page
│  ├─ errors.py             Custom error page (the cat chasing the mouse) and suspicious-URL warning page
│  ├─ netsec.py             Certificate validation and suspicious-URL heuristics
│  ├─ crypto.py             Data encryption: AES-256-GCM + DPAPI / passphrase
│  ├─ bookmarks.py          Bookmark storage (encrypted)
│  ├─ history.py            History (encrypted, grouped by date)
│  ├─ downloads.py          Download management (directory rules, progress, records)
│  ├─ managers.py           Download manager window, history window (search highlighting)
│  ├─ datamanage.py         Cookie and cache manager window
│  ├─ performance.py        Background suspension, memory and cache statistics
│  ├─ useragent.py          User-Agent presets
│  ├─ shelllink.py          Creating desktop / Start menu shortcuts
│  ├─ help.py               Help system (content stays in sync with the features automatically)
│  ├─ widgets.py            XP-style window frame: title bar, frameless window, toast
│  ├─ dialogs.py            Settings (8 pages) / bookmarks / ad rule dialogs
│  ├─ config.py             Configuration and path management
│  ├─ theme.py              The seven theme palettes plus the global QSS / palette
│  └─ icons.py              All icons drawn in code (no image assets needed)
├─ lib/webview2/            WebView2 assemblies (shipped with the program)
├─ lib/ruffle/              Bundled Ruffle (with its MIT / Apache-2.0 licence files)
├─ tools/
│  ├─ make_icon.py          Generates assets/lite_browser.ico
│  ├─ decrypt_data.py       [Decryption tool] exports plaintext JSON
│  ├─ build_installer.py    Builds the Windows installer and the portable build
│  ├─ installer/            C# source of the installer / uninstaller
│  ├─ slim_dist.py          Trims the packaged build according to its dependencies
│  └─ version_info.txt      exe version info (company name lvzian)
├─ assets/  docs/           Icon assets / screenshots and the codec self-check page
├─ tests/                   Unit tests (149 cases, standard-library unittest only)
├─ .github/workflows/       GitHub Actions: runs pytest + ruff on windows
├─ dist/lite browser/       [Prebuilt exe] double-click lite browser.exe to run it
├─ run.bat                  Starts from source
├─ build_exe.bat            One-click exe packaging
├─ CHANGELOG.md             The full changelog (since v1.1.0086)
├─ ruff.toml                Lint configuration (hard problems only: syntax errors / undefined names)
└─ requirements.txt         Dependencies: PySide6, pythonnet, cryptography
```

---

## 5. Usage

### 1. Install with the installer package (recommended, ideal for distribution)

Download from the Releases page:

```
lite browser-<版本>-安装程序.exe     (installer)
lite browser-<版本>-便携版.zip       (no installation, unzip and run)
```

Double-click the installer and follow the wizard:

* Per-user installation only (default `%LOCALAPPDATA%\Programs\lite browser`), **no administrator rights required**
* Optionally creates desktop / Start menu shortcuts, and optionally launches the program after installation
* Registers itself in the Windows "Installed apps / Programs and Features" list, from which it can be
  uninstalled, as it can from the Start menu
* The uninstaller lets you choose whether to delete your personal data as well (kept by default)

![Setup wizard](docs/screenshot-setup.png)

Silent installation (bulk deployment):

```bat
"lite browser-<版本>-安装程序.exe" /S /DIR="D:\Program Files\lite browser"
rem Optional: /NODESKTOP /NOSTARTMENU /NORUN
```

Unzip the portable build and double-click `lite browser.exe` to use it; you can also create a desktop
icon with the menu "Tools → Create desktop shortcut".

### 2. Run the packaged program directly

```
dist\lite browser\lite browser.exe
```

### 3. Run from source

```bat
pip install -r requirements.txt
python lite_browser.py
```

### 4. Repackage it yourself

```bat
build_exe.bat                                  rem 打包程序到 dist\lite browser
python tools\build_installer.py --portable     rem 生成安装包与便携版（默认输出到当前目录）
```

`tools\build_installer.py` uses the C# compiler that ships with Windows (`csc.exe` from
.NET Framework 4.x) to compile `tools\installer\installer.cs` / `uninstaller.cs` into native
installer and uninstaller programs, then compresses the program directory and appends it to the end
of the installer exe (with a 12-byte trailer so the installer can read it back).

### 5. Run the tests

The tests only need the Python standard library `unittest` (`pytest` is optional) and no extra dependencies:

```bat
python -m unittest discover -s tests -t .      rem 运行全部单元测试
python -m unittest tests.test_safefetch -v     rem 只跑某一个模块
```

**149 cases** in total, covering SSRF protection (address classes, schemes, redirect chains and hop
limits, size and type limits), Ruffle session tokens, false-positive/negative statistics for the
suspicious-URL scoring, ad blocking rules and their injection script, AES-256-GCM encryption and
decryption with its failure paths, and history / download management / configuration / address-bar
input normalisation.

The repository also ships a GitHub Actions workflow (`.github/workflows/tests.yml`) that runs
`ruff check litebrowser tests` and `python -m pytest tests -v` on **windows-latest + Python 3.13**,
triggered on pull requests and pushes to the main branch.

> When troubleshooting, set the `LITE_BROWSER_LOG=1` environment variable and the log is written to
> `litebrowser.log` in the data directory (no logging is produced by default); `LITE_BROWSER_TIMING=1`
> additionally records startup timings.

---

## 6. Keyboard shortcuts

| Shortcut | Function |
| --- | --- |
| `Ctrl+T` / `Ctrl+W` | New / close tab |
| `Ctrl+J` | Download manager |
| `Ctrl+H` | History |
| `Ctrl+Shift+N` | Toggle incognito mode |
| `Ctrl+D` / `Ctrl+Shift+O` | Add to favourites / organise favourites |
| `Ctrl+L` / `Ctrl+F` | Focus the address bar / find in page |
| `Ctrl+S` / `Ctrl+P` | Save page as / print |
| `Ctrl+Shift+Del` | Cookie and cache manager |
| `F1` | Help topics |
| `Ctrl+U` / `F12` | View source / developer tools |
| `F5` / `Ctrl+R` | Reload |
| `F11` | Full screen / leave full screen |
| `Esc` | Leave full screen, close the find bar |
| `Ctrl+ +` / `Ctrl+ -` / `Ctrl+0` | Zoom in / zoom out / actual size |
| `Alt+←` / `Alt+→` | Back / forward |
| `Ctrl+Tab` / `Ctrl+Shift+Tab` | Switch tabs |
| `Alt+F4` | Quit |

---

## 7. Data file locations

| Content | Path |
| --- | --- |
| Settings | `%APPDATA%\LiteBrowser\settings.json` |
| Bookmarks (encrypted) | `%APPDATA%\LiteBrowser\data\bookmarks.dat` |
| History (encrypted) | `%APPDATA%\LiteBrowser\data\history.dat` |
| Download records (encrypted) | `%APPDATA%\LiteBrowser\data\downloads.dat` |
| Master key | `%APPDATA%\LiteBrowser\master.key` |
| Engine cache / Cookies | `%APPDATA%\LiteBrowser\profile`, `webview2` |

> Portable mode: put an empty `portable.txt` next to `lite browser.exe` and the data is stored in the
> `data` sub-folder of the program directory instead.
> The plaintext `bookmarks.json` of older versions is migrated and encrypted automatically on first launch.

---

## 8. FAQ

**Q: bilibili says "your current browser does not support the HTML5 player"?**
That means the QtWebEngine engine is in use (it has no H.264/AAC). Go to
"Settings → Appearance → Rendering engine", choose "Edge WebView2" and restart. You can also open
`docs/codec-test.html` in this program to check decoding support yourself.

**Q: Where do I change the download directory?**
Three places: ① a directory chooser appears on the first download; ② the "Change…" button in the
downloads window (`Ctrl+J`); ③ Settings → General → Downloads → Browse. Tick "Ask where to save each
file" to go back to being asked every time.

**Q: Does incognito mode really not record anything?**
Once it is on, nothing is written to history and `master.key` and the `.dat` files gain no browsing
traces; cookies and cache live in memory (InPrivate for WebView2 / an in-memory profile for
QtWebEngine) and disappear when the program exits. Note that download records are still kept (the
files did land on disk) and can be deleted in the downloads window.

**Q: What if I forget my encryption passphrase?**
A passphrase cannot be recovered. You can delete `master.key` and the `data` directory to start over
(the existing encrypted data will be unrecoverable), or use the DPAPI key of another account. It is
advisable to back up `master.key` yourself after setting a passphrase.

**Q: Pages are blank or show garbled output?**
Under the QtWebEngine engine you can start with software rendering:
`"lite browser.exe" --disable-gpu`

**Q: How do I restore the default settings?**
Delete the `%APPDATA%\LiteBrowser` folder and start the program again.

---

## 9. About

- Name: **lite browser**
- Version: **1.7.9**
- Author: **lvzian**
- Interface styles: Windows XP (Luna) / 98 / 7 / 8.1 / 10 (switchable, with dark mode and a custom border colour)
- Copyright: Copyright (C) 2026 lvzian

The same information is available inside the program under "Settings → About lite browser".

![About](docs/screenshot-about.png)

---

### User scripts (Tampermonkey)

| Script manager (with a link to the official site) | Install confirmation (nothing is installed unless you agree) |
| --- | --- |
| ![User scripts](docs/screenshot-userscripts.png) | ![Install confirmation](docs/screenshot-userscript-install.png) |

### System requirements

**Windows 10 or Windows 11 (64-bit).** Earlier versions of Windows are not supported.

The installer checks the OS version before extracting and explains the problem instead of leaving you with an install that cannot start; the `lite browser.exe --env-report` diagnostics also print a "System support" line.

## 10. Update checks

Since **v1.7.7** the browser can check for updates. It only does three things —
**query, compare, download-and-verify** — and it never installs anything on its own
or asks for administrator rights.

### Update source

Fixed to <https://github.com/lvzian1203-lite/lite-browser/releases> via the GitHub
Releases API. No externally injected update URL is accepted, and redirects leaving the
allow-listed GitHub hosts are refused.

### How to use

* Help → Check for updates (manual);
* Settings → Update: enable "check automatically at startup" and pick a frequency
  (every startup / daily / weekly / manual only);
* tick "also check pre-releases" to include beta / rc builds.

### Version comparison

SemVer ordering: `1.7.9 < 1.7.10`, `1.7.7-beta.2 < 1.7.7-rc.1 < 1.7.7`.

### Download and verification

1. Pick the asset by name (`*-setup.exe` first, then `*-portable.zip`);
2. HTTPS only, GitHub release hosts only;
3. Stream into `%TEMP%\lite-browser-update` while computing SHA-256 on the fly;
4. Compare against the **SHA-256 written in the release notes**:

| Case | Behaviour |
| --- | --- |
| Match | File kept, UI shows "verified" |
| Mismatch | **File deleted immediately** and an error is shown |
| Not listed | File kept but explicitly marked "unverified" — never treated as OK |

The last thing the program does is open the containing folder; running the installer
is up to you.

### Privacy

The automatic check performs one GitHub API request about 2.5 s after startup
(~2 KB of JSON). The request carries only the product name and version —
**no local data is sent**. Set the frequency to "manual only" to disable it.

---

## 11. User script permissions

Since **v1.7.7**, `@grant` actually decides what a script receives.

### Permission model

| `@grant` declared | GM APIs available |
| --- | --- |
| none / `@grant none` | **`GM_info` only** (read-only metadata) |
| `@grant GM_setValue` | `GM_info` + `GM_setValue` |
| `@grant unsafeWindow` | `GM_info` + `unsafeWindow` |

An unauthorised API **is not present in the script scope** — calling it throws
`ReferenceError`, it does not fail silently and it is not merely a warning.

The host validates a second time: even if a page bypasses the injection layer and
posts the message itself, requests without the matching grant are dropped.

### Cross-origin whitelist `@connect`

`GM_xmlhttpRequest` needs both `@grant GM_xmlhttpRequest` **and** a target that matches
`@connect`:

| `@connect` declared | Allowed |
| --- | --- |
| none | **only the site the script runs on** |
| `*` | any host |
| `self` | the current page host |
| `*.example.com` | `example.com` and its subdomains |
| `api.github.com` | exact host |

**Every redirect hop is re-checked**: a first hop inside the whitelist that redirects
elsewhere is still aborted. `@connect` and the safefetch SSRF checks are applied in
parallel — failing either one rejects the request.

### Run scope

Scripts without `@match` / `@include` **do not run**. Older versions defaulted them to
"all sites"; v1.7.7 follows the Tampermonkey semantics.

### Migrating from older versions

Scripts installed without `@grant` lose all GM capabilities after the upgrade
(page manipulation still works). Add the lines you need:

```javascript
// ==UserScript==
// @name         my script
// @match        https://example.com/*
// @grant        GM_setValue
// @grant        GM_xmlhttpRequest
// @connect      api.example.com
// ==/UserScript==
```

The install dialog now lists the **effective** permissions and accessible hosts;
`@grant none` scripts are labelled "no GM permissions at all".

---

## 12. Security model

lite browser is a local desktop browser; its boundary is drawn by what each part can
reach.

### Trust boundaries

| Component | Trust | Notes |
| --- | --- | --- |
| Web content | **untrusted** | sites you visit, their iframes, third-party scripts |
| User scripts | **limited trust** | run only inside `@match`, capabilities from `@grant` |
| The program itself | trusted | executables and resources in the install directory |
| Update packages | **verify first** | must match the Ed25519-signed SHA-256 manifest |

### Implemented defences

* **Render isolation** — pages run inside the Chromium sandbox; no filesystem API is
  exposed to them;
* **Web-message origin check** — `chrome.webview.postMessage` is compared against the
  current document by scheme + host + **effective port**; cross-origin senders
  (including cross-origin iframes and `about:`/`data:`/`blob:`) are dropped;
* **Fail-closed during navigation** — the old origin is invalidated the moment a
  navigation starts, and nothing is accepted until the new document is ready;
* **Two-layer cross-origin defence** — `@connect` whitelist + safefetch SSRF checks
  (rejects `file:`, private ranges, cloud metadata, non-public resolutions; pins the
  TCP connection to the validated IP to defeat DNS rebinding);
* **Encryption at rest** — bookmarks / history / downloads / GM data use AES-256-GCM
  with a DPAPI-protected master key; when DPAPI is unavailable the program asks the
  user instead of silently writing plaintext;
* **Unreadable data is never overwritten** — files that fail to decrypt are marked and
  later saves to them are refused;
* **Update verification** — SHA-256 mismatch deletes the file; nothing is executed and
  nothing is elevated;
* **Signed update manifest** (v1.7.9) — the SHA-256 manifest in the release body is signed
  with an offline Ed25519 key and verified against the public key built into the app;
  a missing or invalid signature blocks the download;
* **GM message token** (v1.7.9) — each engine issues a random token kept only in the
  injected script's closure; GM messages must carry it, so pages cannot forge GM calls
  or intercept messages from scripts;
* **Web permissions denied by default** (v1.7.9) — camera / microphone / geolocation /
  notifications / clipboard requests are refused;
* **One-shot certificate exception** (v1.7.9) — choosing to proceed past a certificate
  error applies to that connection only;
* **One-shot suspicious-URL allow** (v1.7.9) — the allowed URL is removed from the
  allow-once set the moment it is used.

### Known limitations

1. **No process-level isolation** — the program runs as you and can read whatever your
   account can read. It does not do so on its own, but a replaced binary defeats all of
   the above;
2. **User scripts are powerful** — `@grant` is "declare and be granted", not a capability
   sandbox. Installing an untrusted script hands over page control;
3. **`unsafeWindow` is a real escape hatch** — once granted, the script can touch the
   page's globals directly;
4. **Same-account malware is out of scope** — `master.key` is DPAPI-protected, but any
   process in your session can call DPAPI too;
5. **No Authenticode signing** — since v1.7.9 the manifest is signed with an offline
   Ed25519 key (the public key is built into the app), but the binaries themselves are not
   Windows code-signed, so SmartScreen may still warn; a leaked offline key would let an
   attacker forge updates.

### Reporting

Please open an issue: <https://github.com/lvzian1203-lite/lite-browser/issues>

---

## 13. Memory benchmark

> Every number below comes from the **real program** (`tests/performance/memory_benchmark.py`),
> not from estimation. Raw per-run samples live in `tests/performance/results/*.json`;
> the summary table is generated into `tests/performance/SUMMARY.md`.

### 13.1 Test environment

| Item | Value |
| --- | --- |
| OS | Windows 11 (10.0.26300) 64-bit |
| CPU | Intel64 Family 6 Model 141 Stepping 1 |
| Physical memory | 31.8 GB |
| Python | 3.12.14 |
| PySide6 / Qt | 6.8.3 / 6.8.3 |
| WebView2 Runtime | 158.0.4370.61 |
| lite browser | 1.7.8 (the in-app version string was still 1.7.7 during the run; the theme changes do not affect this measurement, which always uses the xp classic backend) |
| Test date | 2026-12-12 |

### 13.2 Method

1. Launch lite browser as a real window (not headless) and wait for initialisation;
2. Record the **idle baseline** (one blank tab, no test page);
3. Open test pages one by one, **switching to each tab as it opens** so it really renders
   (background-only tabs get throttled by Chromium and the numbers barely move);
4. At 1 / 5 / 10 / 20 / 50 tabs, wait 12 s to settle, then take 3 samples and keep the median;
5. Close every tab, wait 5 s, record the post-close footprint;
6. Repeat the whole sequence **3 times** per tier; the tables show the median of 3 runs
   together with the min/max range.

The page is `tests/performance/test_pages/medium.html` (class B: ordinary layout,
inline SVG, a 16-item list, a periodic timer). All three page classes ship with the repo.

### 13.3 Measurement scope

`psutil` walks **all descendants of the main process** and splits them into:

| Metric | Meaning |
| --- | --- |
| Main process Working Set | RSS of the Python process |
| Engine child processes | Sum of RSS for processes named `msedgewebview2` / `QtWebEngineProcess` |
| Process-group total | Main + engine children + other children, sum of RSS |

**Limitations that matter**:

* RSS double-counts shared pages (e.g. the same Chromium DLLs mapped in several processes),
  so the group total is **higher** than what Task Manager reports as private usage;
* GPU memory, handle counts and page-file commit are not measured;
* Absolute values from different engines or WebView2 versions **must not be compared**;
  use them for trend and local capacity planning only.

**Three pitfalls found and fixed while measuring** (each is documented in the script so the
next run does not repeat them):

1. **Background tabs are not rendered**: Chromium throttles hidden tabs, so the first run showed
   731 MB at 1 tab and 724 MB at 50 — essentially flat. Opening each tab in the foreground
   produced the real curve, 779 MB → 4234 MB;
2. **`deleteLater` was never processed**: `QApplication.processEvents()` does not handle
   `DeferredDelete` by default, so closed tabs were never destroyed and it looked like an engine
   leak. Sending `sendPostedEvents(None, QEvent.DeferredDelete)` fixed it — closing everything
   then drops back to 510 MB;
3. **The DLL carried a Mark-of-the-Web**: .NET Framework refuses such assemblies
   (`HRESULT 0x80131515`), so `LITE_BROWSER_DOTNET=coreclr` was needed for the run. v1.7.8 now
   retries from a local copy instead (see the changelog).

### 13.4 WebView2

Engine version: 158.0.4370.61 · test page: medium (medium.html)

| Tabs | Main process WS (MB) | Engine children (MB) | Process-group total (MB) | Min / Max | Engine processes | Runs |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 172 | 606 | 779 | 741 / 797 | 6 | 3 |
| 5 | 177 | 874 | 1051 | 1012 / 1057 | 10 | 3 |
| 10 | 177 | 1220 | 1396 | 1369 / 1403 | 15 | 3 |
| 20 | 179 | 1914 | 2094 | 2070 / 2098 | 25 | 3 |
| 50 | 181 | 4049 | 4234 | 4208 / 4235 | 55 | 3 |

Idle baseline (no test page loaded): **625 MB** (main 149 / engine 476)

After closing every tab (5 s wait): **798 MB** (780 / 798 / 808)

### 13.5 QtWebEngine

Engine version: 6.8.3 (QtWebEngineProcess) · test page: medium (medium.html)

| Tabs | Main process WS (MB) | Engine children (MB) | Process-group total (MB) | Min / Max | Engine processes | Runs |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 297 | 204 | 519 | 501 / 525 | 1 | 3 |
| 5 | 314 | 460 | 783 | 755 / 787 | 5 | 3 |
| 10 | 321 | 802 | 1128 | 1099 / 1141 | 10 | 3 |
| 20 | 331 | 1474 | 1797 | 1796 / 1839 | 20 | 3 |
| 50 | 365 | 3503 | 3865 | 3862 / 3876 | 50 | 3 |

Idle baseline (no test page loaded): **455 MB** (main 284 / engine 171)

After closing every tab (5 s wait): **510 MB** (524 / 498 / 510)

### 13.6 Findings

* **Roughly 70 MB per tab**: WebView2 grows ~3.4 GB from 1 to 50 tabs, QtWebEngine ~3.3 GB;
  the marginal cost per tab is nearly identical (68–70 MB);
* **Different fixed overhead**: idle QtWebEngine sits at ~455 MB vs ~625 MB for WebView2,
  because WebView2 carries the whole Edge shared-process set (GPU/network/storage/crashpad)
  in exchange for H.264/AAC hardware decoding and better site compatibility;
* **50 tabs is usable**: both engines completed the 50-tab tier on this 32 GB machine
  without a single renderer crash or aborted tier;
* **Memory is reclaimed after closing**: WebView2 drops from 4.2 GB back to ~0.8 GB,
  QtWebEngine from 3.9 GB back to ~0.5 GB — the remainder is a resident pool, not a leak;
* **The main process stays flat**: at 50 tabs it only moves from ~170 MB to ~182 MB (WebView2)
  or ~305 MB to ~365 MB (QtWebEngine); the memory goes to renderers.

---

## 14. Changelog

The complete version-by-version changelog (describing every feature and fix) is in
**[CHANGELOG.md](CHANGELOG.md)**. Recent versions are summarised below.

### 1.7.9

**Security hardening**: fixes all 15 items from the previous security audit and upgrades
PySide6 from 6.8.3 to 6.12.1 (QtWebEngine Chromium 122 → 140).

**Dependency upgrade**
* `PySide6==6.12.1` (Qt 6.12.1; QtWebEngine Chromium 140); upper bounds for
  `cryptography` and `pythonnet`; adds Dependabot and a weekly `pip-audit` workflow.

**Update channel**
* the checksum manifest is signed with an offline Ed25519 key (`tools/sign_release.py`)
  and verified with a built-in public key; missing signature, invalid signature or
  missing hash → download blocked (no more "download and mark unverified");
* the update dialog only opens https pages of this repository (prefix check on `html_url`).

**User scripts**
* each engine issues a random GM token (kept only in the injected script's closure) and
  the host verifies it with `hmac.compare_digest`;
* the bootstrap binds the native `postMessage` before page scripts run (so overriding it
  cannot intercept messages), and GM request ids come from `crypto.getRandomValues`;
* `@require` accepts HTTPS only, supports `#sha256=<hex>` verification, and both the cache
  and the bootstrap check the hash;
* `</` is escaped as `<\/` in JSON embedded into scripts.

**Other security fixes**
* WebView2 runtime bootstrapper: private temp dir (`mkdtemp`), fetched through safefetch,
  Authenticode signer must be Microsoft before it runs;
* certificate errors are allowed once with `Allow` (no more `AlwaysAllow`);
* the suspicious-URL allow-once entry is removed as soon as it is used (both engines);
* `shelllink` escapes single quotes in PowerShell literals (`''`) — paths with `'` work;
* `safefetch` rejects URLs with userinfo and builds the Host header from hostname + port;
* `origin.parse_origin` treats `file:` as an opaque origin;
* WebView2 `PermissionRequested` and Qt's `featurePermissionRequested` deny by default;
* `tools/decrypt_data.py` prompts for the password interactively (no echo) when
  `--password` is omitted.

**Tests**: new `tests/test_security_179.py` (29 cases) plus updater signature tests;
**623 tests / 420 subtests** pass locally, `ruff` is clean.

### 1.7.8

**1. Theme system rebuilt**

* Integrated the open-source **qt-material** (BSD-2-Clause) behind a unified theme layer
  (`litebrowser/theming/`: `ThemeManager` + classic/material backends + an overlay), used by
  HarmonyOS and Hakimi for base widget styling;
* Themes went from seven down to **four**: Windows 7 / 8.1 / 10 were removed and `win98`
  became **Windows 2000** (deep-blue horizontal caption gradient, square corners, sunken fields);
* Old settings migrate automatically (`win7/8.1/10 → harmony`, `win98 → win2000`); only
  `ui_theme` changes, everything else is preserved and written back;
* Switching themes only re-applies the stylesheet and palette — **no engine, tab, download
  or signal/slot is rebuilt**;
* qt-material's generated assets are redirected from `~/.qt_material` to
  `%APPDATA%\LiteBrowser\qt_material`, with a fallback chain down to the hand-drawn QSS.

**2. New: memory benchmark**

* `tests/performance/` ships the real measurement script, three test pages and raw data;
* Measured (median of 3 runs, **sum of process-group RSS**): 779 MB at 1 tab → **4234 MB**
  at 50 tabs for WebView2; 519 MB → **3865 MB** for QtWebEngine; roughly **68–70 MB per tab**;
* Idle baselines: 625 MB (WebView2) / 455 MB (QtWebEngine); after closing everything,
  798 MB / 510 MB;
* Environment, method, measurement scope and limitations are documented in
  "13. Memory benchmark".

**3. Flash disclosure corrected**

* Now states uniformly that the feature offers **limited** compatibility, that **Flash games
  only run in a very small fraction of cases**, and that it is not full Flash game support;
* Settings, help, menu and both README languages now say the same thing; Ruffle's
  MIT / Apache-2.0 notices are preserved in full.

**4. Fixes**

* When .NET Framework rejects the WebView2 assembly as "loaded from a network location"
  (`HRESULT 0x80131515`), the runtime is copied into the data directory and retried from the
  local copy instead of failing engine startup;
* `_strip_motw()` now rewrites each file, which clears the mark more thoroughly than
  deleting `:Zone.Identifier` alone.

**5. Screenshots and docs**

* All four themes re-captured (main window / settings / downloads / controls), **16 images**
  under `docs/themes/`;
* Six outdated theme screenshots removed;
* Added `THIRD-PARTY-NOTICES.md` listing every third-party dependency with its licence;
* **583 tests / 420 subtests** now pass and `ruff` is clean.

### 1.7.7

**1. GitHub Releases update checks**

* Help → Check for updates, and Settings → Update; fixed update source, SemVer
  comparison, optional pre-releases;
* Downloads are verified against the **SHA-256 published in the release notes**;
  a mismatch deletes the file. **Nothing is installed automatically and no elevation
  is requested**;
* Automatic startup check is on by default (daily) and can be set to "manual only";
* See "10. Update checks" above for details.

**2. Security fix: web-message origin check (high severity)**

* Now a **normalised origin comparison** — scheme + host + **effective port** —
  so cross-port and cross-scheme spoofing no longer works;
* opaque origins (`about:`, `data:`, `blob:`) are always rejected;
* the baseline is the origin locked at document load, not the live URL, and the
  window during navigation is fail-closed.

**3. Security fix: user script permissions (high severity)**

* `@grant` now trims the injected parameter list; unauthorised APIs throw `ReferenceError`;
* new `@connect` whitelist, re-checked on **every redirect hop**;
* scripts without `@match` / `@include` no longer run everywhere by default;
* the host validates again by grant (defence in depth);
* see "11. User script permissions" above.

**4. Security fix: DataVault plaintext fallback (high severity)**

* a failing DPAPI no longer silently writes the master key in plaintext; the user is
  asked instead (default button is "Do not save");
* `write_text()` reports success instead of returning silently;
* **files that fail to decrypt can no longer be overwritten**, which removes the
  "read empty → save empty" data-loss path.

**5. Tests**

161 new cases (503 cases / 289 subtests in total) covering origin normalisation,
GM permissions and `@connect`, DataVault degradation, update version comparison and
download verification, dual-engine integration, and download interruption / renderer
crash / tab restore.

### 1.7.6

**1. Security fix: WebView2 web-message bridge (high severity)**

`chrome.webview.postMessage` is available to **every loaded document** — including any
website you happen to visit and any cross-origin iframe inside it — and WebView2 leaves
source validation entirely to the host. v1.7.5's `_on_web_message` never looked at
`args.Source`, which exposed the whole GM API (cross-origin requests included) to the
open internet; on top of that, the reply entry point `window.__lbGmResult` was a plain
global function that any page could replace to harvest other scripts' responses.

* Added `_message_source_ok()`: compares `args.Source` scheme + host against the current
  document and drops anything cross-origin (cross-origin iframes, `about:blank`) with a log entry;
* `__lbGmResult` / `__lbGmMenu` are now pinned with `Object.defineProperty(..., writable: false,
  configurable: false)`, so pages can no longer replace the reply channel.

**2. Security fix: `GM_xmlhttpRequest` now goes through `safefetch` (high severity)**

The old `_perform_request` used bare `urllib.request.urlopen`: `file://` went through
`FileHandler` and **read arbitrary local files** straight back into the page, while
`http://127.0.0.1/`, `http://192.168.x.x/` and `http://169.254.169.254/` could be used as
intranet probes. Both now go through the new `safefetch.request()`, sharing the same SSRF
defences as the Ruffle proxy:

* only `http / https`; **every** resolved address must be public (loopback / private /
  link-local / multicast / cloud-metadata rejected);
* the TCP connection is pinned to the validated IP (defeats DNS rebinding), redirects are
  re-validated hop by hop, responses are size-capped, and 301/302/303 downgrade to GET
  with the body dropped;
* method and header allow-lists: `Host / Content-Length / Transfer-Encoding /
  Accept-Encoding / Connection` cannot be overridden, and CRLF in header names or values
  is rejected (header injection).

**3. Security fix: `lite:` internal commands can no longer be abused by web pages**

* `lite:allow?url=` only clears **the URL that was actually blocked** (exact match against
  `_blocked_url`), so a malicious site can no longer hand itself a one-time pass and skip
  the suspicious-site warning page;
* `lite:adpick` verifies that `host` matches the current page; cross-site rule writes are ignored;
* `GM_setValue / GM_deleteValue / GM_registerMenuCommand` require `id` to be an
  **installed script**, otherwise they are ignored.

**4. Hardening: user-script install and `@require` downloads**

`parse_url()` and `@require` fetching also use `safefetch.request()` now — dropping a link
into the browser can no longer make it talk to your intranet or local files.

**5. Tests**

New `tests/test_security_hardening.py` (33 cases): scheme and intranet blocking, dangerous
header filtering, `file://` read regression, per-branch GM permissions, exact `lite:allow`
matching, and cross-origin web-message rejection. All 270+ existing tests still pass.

### 1.7.5

**1. User script (Tampermonkey) support**

* Greasemonkey / Tampermonkey metadata: `@match / @include / @exclude / @run-at /
  @grant / @require`, plus a built-in GM API layer (GM_getValue / GM_setValue /
  GM_addStyle / GM_xmlhttpRequest and 13 functions in total);
* GM data is stored with the same **AES-256-GCM** encryption as bookmarks;
  `GM_xmlhttpRequest` is proxied by the host, so scripts can make cross-origin requests;
* **You are asked before anything is installed**: opening a `.user.js` downloads and parses it,
  then shows a confirmation with name / version / description / scope / permissions;
  **the default button is Cancel**, and cancelling leaves nothing on disk;
* Tools → User scripts (`Ctrl+Shift+U`); the window links to the
  **official Tampermonkey site <https://www.tampermonkey.net/>** and Greasy Fork,
  and **nothing is preinstalled**;
* Verified end-to-end in a real WebView2 page: title rewrite, DOM insertion,
  GM_addStyle and GM_setValue persistence all work.

**2. System requirements**

* This browser requires **Windows 10 or Windows 11 (64-bit)**; earlier versions are not supported;
* the installer checks the OS version before extracting and explains the problem with exit code 3, so you never end up with an install that cannot start;
* --env-report prints a System support line, and the portable package ships 检查系统版本.bat for a quick self-check.

**3. Tests**: new `tests/test_userscripts.py` (29 cases) and `tests/test_oscompat.py`
(16 cases); 58 new English translations; 270 tests / 249 subtests pass locally, ruff clean.

### 1.7.4

**1. English toolbars no longer push buttons out of view**

* Symptom: at the same window width, the Chinese XP toolbar showed
  `Back … Download | History | Incognito | Settings`, while the English one stopped at
  `Download` — **three entries disappeared** (the shortcuts still worked, but the buttons were gone).
* Cause: classic themes use icon + text buttons and English labels are much longer
  (主页 → Home page, 收藏夹 → Favorites, 无痕 → Incognito). Measured button sizeHint totals:
  中文 XP 800px, **English XP 1030px (+29 %)**, English XP with icons only **356px**.
  Every action is added unconditionally, so anything that does not fit is pushed out of view,
  and there is no `>>` overflow button to hint at it.
* Fix: in `apply_nav_style()`, classic themes fall back to icons only in English
  (`if is_english(): show_text = False`). Only XP and 98 are affected; modern themes were
  already icon-only. **No action is removed or hidden** — a test asserts all 13 actions stay
  present and visible across 12 language/theme combinations. `setExtensionEnabled` was not used:
  PySide6's QToolBar does not have that method.

**2. Opening the browser no longer shows a black page**

* Symptom: blank documents (`about:blank`, "use blank page" startup, the window before the first
  paint) rendered as a **solid black** page — measured RGB ≈ (18, 18, 18).
* Cause: WebView2's background is transparent by default, so a blank document leaves the black
  composition surface showing.
* Fix, in two layers: set `controller.DefaultBackgroundColor = Color.White` (which **requires**
  `clr.AddReference("System.Drawing")` first — without it the import raises ModuleNotFoundError,
  is swallowed by the except clause, and the setting silently does nothing), and inject a white
  background after the engine becomes ready and after DOM load, because `about:blank` never runs
  scripts injected at document creation. Measured: (18, 18, 18) → **(255, 255, 255)**.
* The injection is deliberately narrow: it only runs when **both** `html` and `body` have no
  background (inline styles outrank stylesheets, so a blanket rule would override real sites),
  and it only sets `html` (setting `html` stops the `body` background from propagating to the
  canvas, which would otherwise shrink it to the content height). Re-verified afterwards:
  blank page (255, 255, 255) and the sample page keeps its own (247, 249, 252).

**3. "创建桌面快捷方式.bat" (create desktop shortcut) works again**

* Symptom when actually run: `'E' is not recognized as an internal or external command`,
  `Value does not fall within the expected range.` and an empty `$s.TargetPath=''`.
* Cause: all three `.bat` files in the repository had **LF-only line endings** (zero CRLF).
  cmd.exe needs CRLF; with LF it shreds `if (...)` blocks and variable expansion, so `%EXE%`
  expanded to nothing and line fragments were executed as commands.
* Fix: convert all `.bat` files to CRLF, and rewrite the shortcut script to pass **ASCII only**
  to PowerShell (Chinese text through cmd → PowerShell gets mis-decoded), passing paths via
  `$env:` variables and adding failure branches. Verified: the shortcut is created with the correct
  target, working directory, icon and description, and the script exits 0.

**4. Cross-platform test fix (4 tests failed on Linux)**

`_path_of()` in `tests/test_engine_pages.py` restored `file://` paths with `lstrip("/")`, which only
holds on Windows: on POSIX the path of `file:///tmp/x.html` is already absolute, so stripping the
leading slash turns it relative. It now uses `urllib.request.url2pathname()` (passing
`urlsplit(...).path`, not the whole URL, or `file:///` leaks into the result).

**5. Documentation**

* `screenshot-main.png` (Chinese, v1.7.4) and `screenshot-en-main.png` (English, all buttons visible)
  were re-taken; `screenshot-flash.png` now shows Ruffle actually running a Flash game instead of
  duplicating the video self-check page;
* `screenshot-theme-xp.png` (byte-identical to `screenshot-main.png`) was deleted and the README
  references point at `screenshot-main.png`; `docs/` has no duplicate images left.

**Verification**: `pytest` 225 passed / 236 subtests passed; `ruff check litebrowser tests` clean;
user data formats unchanged; `safefetch.py` untouched; no toolbar action removed.

### 1.7.3

**1. The home page could fail to load from some entry points (fixed)**

* Symptom: after opening the browser, **Home** did not load — the address in the bar looked right
  but the page never opened.
* Cause: a home page is very often written without a scheme (`cn.bing.com`) or even as a keyword.
  `normalize_homepage()` existed to fix exactly that, but **only the startup path called it**:
  the toolbar **Home** button, the built-in error page's **Back to home** command and the
  **+ New tab** path passed the raw configuration value straight through.
* Fix: a single resolution point, `MainWindow.home_url()` — it adds the missing scheme
  (`cn.bing.com` → `https://cn.bing.com`, `localhost:8123` → `http://localhost:8123`),
  sends a keyword to the default search engine, falls back to the default home page when the value
  is empty, and **all four entry points now go through it**.
* New `tests/test_home_url.py` (8 tests / 15 subtests), including a static check that no code
  path reads `config.homepage` directly any more.

**2. The Hakimi (cat) theme was redrawn in a cuter style**

The 1.7.2 Hakimi theme did not land well: a muddy brown-orange palette, and a paw hard-stacked on
top of an arrow (stop looked like candy floss with a cross, the refresh ring was broken by its
arrowhead, and the paw inside small tool icons turned into noise). It is now:

* **Palette**: soft sakura pink — title bar `#FFE7F0 → #FFA8C8`, cream panels `#FFF8FB`,
  rose borders `#F2B9CE`, pink accent `#FF7BA9`; corner radius up from 12 to 14,
  nav pills radius 14 / height 34.
* **Back / forward**: chubby rounded arrows with the paw tucked into the arrow's natural opening
  instead of overlapping it; the pad has an inner highlight.
* **Stop**: a chubby solid cross with a paw **knocked out** of its centre — one silhouette plus
  negative space, clean instead of muddy.
* **Refresh**: a thick ring arrow with the paw centred inside it.
* **Home**: a **house with cat ears** plus a paw in the doorway — instantly readable and the cutest
  of the set.
* New `_paw_hole()` uses `CompositionMode_Clear` to punch paws out of solid silhouettes, which
  stays legible down to 16 px; a coordinate bug (a ratio multiplied by `s` twice, drawing the arrow
  off-canvas) was fixed along the way.
* `tests/test_ui_themes.py` gained `CatCuteStyleTests` (6 tests) locking in the pink palette,
  light caption, paw colours, soft radii, uniqueness against other styles, and non-blank icons.

**3. The About dialog's "UI style" line now follows the current UI**

* Symptom: the About dialog always said `界面风格：Windows XP (Luna)` regardless of the active theme.
* Cause: that line was **hard-coded** in `AboutPanel` and never read the current theme; the whole
  info block was a plain f-string that had never been routed through the translation layer, so it
  stayed Chinese in the English interface too.
* Fix: the line reads `theme.current().name` through `tr()` (so theme names follow the interface
  language: `Hakimi (Cat)`, `HarmonyOS`), the info block became a `trf` template with five
  placeholders plus an English translation, and a lightweight 500 ms timer keeps an already-open
  About dialog in sync when the theme is switched elsewhere.
* New `tests/test_about_style.py` (5 tests / 7 subtests): all seven themes show their own name,
  the hard-coded XP string is gone, the text updates after a theme switch, both languages render
  correctly, and a static check prevents the string from being hard-coded again.

**Verification**: `pytest` 211 passed / 206 subtests passed; `ruff check litebrowser tests` clean;
user data formats unchanged. The affected screenshots (the Hakimi window and the About dialog
showing `界面风格：哈基米（猫猫）`) were re-taken.

### 1.7.2

**1. Navigation buttons and icons rebuilt for every system style; the win11 theme removed**

* Each theme's **back / forward / stop / refresh / home** buttons are laid out and drawn for its own
  system: XP/98 keep the classic IE look with icon + text; **Windows 7** uses joined Aero buttons
  (back/forward fused together, highlighted on hover); **Windows 8.1** is flat and unrounded with
  icons only; **Windows 10** uses thin Fluent arrows; **HarmonyOS** uses a round hover background
  with the accent colour; **Hakimi** adopts a Windows 11-style pill hover background and joined layout.
* **Every Hakimi button icon carries a paw-print motif while still conveying its meaning**: back and
  forward are arrows ending in a paw, stop is a paw holding a cross, refresh is a ring arrow with a
  paw in the centre, home is a paw print on a roof; the other toolbar icons were changed to warm
  orange outlines accented with paws as well.
* Each theme keeps its original **border style** (title bar gradient, corner radius, border colours);
  only the controls and icons were redrawn.
* **The win11 theme was removed** (its Mica look is carried by the Hakimi theme, which is Windows 11
  style plus paws); a `win11` value in an old configuration falls back to the Hakimi theme
  automatically, so an unknown theme can never appear.
* Added `tests/test_ui_themes.py` (20 cases / 104 sub-tests): the theme list and the fallback,
  validity of the navigation fields, every icon drawing correctly and distinctly in the five styles,
  the paw icons containing warm colours, the icon cache being separated by style, and the stylesheet
  containing the navigation rules.

**2. New Chinese/English bilingual UI**

* Added `litebrowser/i18n.py`: a translation layer **keyed by the original Chinese strings**,
  providing `tr()` (a single string), `trf()` (with `{0}` placeholders), `tr_text()` (long text,
  line by line) and `tr_html()` (phrase level, for the built-in pages); in a Chinese environment
  `tr()` returns its input unchanged at zero cost.
* Added `litebrowser/catalog_en.py` (**947 English translations**, generated automatically) and
  `catalog_extra.py` (hand-written entries: error-page wording, theme names, engine names, default
  bookmarks and so on).
* UI strings are now fully wired in: **717 call sites**, covering 13 UI modules, wrapped
  automatically by an AST tool (f-strings rewritten as `trf("template {0}", expression…)`).
* "Settings → Appearance" gained an **Interface language** drop-down (Chinese (Simplified) / English);
  the choice is written to the configuration and applies everywhere after a restart; in an English
  environment the default bookmark titles created on first run are English too.
* The built-in error page / suspicious-URL warning page / video self-check page / help text /
  environment report use `tr_html` / `tr_text` for phrase-level translation; anything not translated
  simply stays in Chinese instead of breaking the UI.
* Added `tests/test_i18n.py` (21 cases): the language list and normalisation, pass-through in Chinese
  mode, translation hits in English mode, fallback for unknown strings, placeholder consistency and
  tolerance of bad templates, long-text substitution and preservation, **coverage** (621 UI literals
  verified one by one to actually translate into English) and **zero Chinese residue** (a subprocess
  reproduces the real startup order, covering 21 help topics and both built-in pages).

**3. Four real defects found during internationalisation, fixed**

* **Opening Settings raised a modal dialog and blocked**: while the configuration was loading,
  `setCurrentIndex` fired the language drop-down's `currentIndexChanged` and the handler showed a
  "language changed" message box; a loading flag now suppresses the signal, and the handler returns
  immediately when the value has not changed.
* **Theme and engine names in Help were still Chinese** ("Windows 98 / 2000 经典、哈基米"):
  interpolation points now go through `tr()` as well, and the missing engine-name translations were added.
* **Phrase substitution chopped Chinese sentences apart**: in testing `直接使用 IP 地址访问` became
  `直接使用 IP Address访问`, and concatenations such as `On startupAutomatic` also appeared;
  substitution is now restricted to short phrases that occur standalone (with no adjacent Chinese on
  either side), and long text is matched as whole lines only, preferring to keep Chinese rather than
  produce a broken sentence.
* **Module-level `tr()` ran during import**: importing the UI modules at the top of `main.py`
  happened before `ui_language` was read, permanently freezing 61 module-level `tr()` calls (UA preset
  names, diagnostic item names and so on) in Chinese; the UI module imports were moved into `main()`,
  so **the language is decided before the imports**.

**4. Documentation: the README is now bilingual and every screenshot was retaken**

* A language switch was added at the top of the README, and the body now provides both
  **the complete Chinese text** and **the complete English text**.
* **All 26 screenshots were retaken**: the 7 UI themes + dark mode + the main window + the 6 settings
  pages + history / downloads / toast / help / about / error page / warning page / video self-check /
  ad blocking / splash screen / setup wizard, plus two new ones, **the English main window** and
  **the English settings page**.
* Screenshots are now rendered from **a local sample page** (`http://localhost:8123/`) containing no
  ads, login boxes or third-party site content, so they can be reproduced offline.

### Earlier versions

The complete history for 1.7.1 down to 1.0.1 is in the Chinese section above and in
**[CHANGELOG.md](CHANGELOG.md)**; short summaries of the most recent three are given here.

* **1.7.1** — Fixed a multi-tab error-page overwrite bug, an address-bar problem reported directly by
  users and a performance problem that got worse the longer you browsed, and freed the data
  decryption tool from its Qt dependency; **the user data format is completely unchanged**
  (tests went from 104 to 149).
* **1.7.0** — A security and engineering-quality iteration carried out against an external code-review
  checklist: hardened the Ruffle proxy against SSRF (per-hop validation, all IPs pinned, size limits,
  real SWF only) and replaced Referer-based authorisation with random per-session tokens; corrected
  wording and semantics; added the `EngineCapabilities` / `EngineState` / `TaskBridge` abstractions;
  and added 104 unit tests plus a GitHub Actions workflow. The product positioning, UI styles and
  user data format are unchanged.
* **1.6.95** — Removed the macOS UI style and added the built-in ad-free Flash runtime
  (Ruffle 0.6.0) with local asset serving and a `.swf` fetching proxy, user-marked ad blocking
  (`Ctrl+Shift+A`) and automatic popup blocking; Ruffle was trimmed from 28 MB to 14.1 MB and the
  help system grew to 21 topics.

---

## 15. Open-source projects used

This project builds on the following open-source projects; thanks to their authors and communities
for their generosity:

| Project | Purpose | Licence | URL |
| --- | --- | --- | --- |
| **Ruffle** | The built-in ad-free Flash runtime (Rust → WebAssembly) that runs Flash content in a modern engine | MIT / Apache-2.0 | <https://github.com/ruffle-rs/ruffle> |
| **qt-material** | Base widget styling for the HarmonyOS and Hakimi themes (buttons, inputs, combos, tabs); the full BSD-2-Clause text is in THIRD-PARTY-NOTICES.md | BSD-2-Clause | <https://github.com/dunderlab/qt-material> |
| **psutil** | Process-group memory sampling in the benchmark (tests only) | BSD-3-Clause | <https://github.com/giampaolo/psutil> |
| **Qt for Python (PySide6)** | All interface, window, widget and theme drawing | LGPL-3.0 | <https://github.com/qtproject/pyside-pyside-setup> |
| **Qt WebEngine** | The QtWebEngine rendering engine (the fallback) | LGPL-3.0 | <https://github.com/qt/qtwebengine> |
| **pythonnet** | Python / .NET interop, used to drive Edge WebView2 | MIT | <https://github.com/pythonnet/pythonnet> |
| **clr_loader** | .NET runtime loading (.NET Framework / .NET) | MIT | <https://github.com/pythonnet/clr-loader> |
| **cryptography** | AES-256-GCM encryption and scrypt passphrase derivation | Apache-2.0 / BSD-3-Clause | <https://github.com/pyca/cryptography> |
| **CFFI** | The underlying C interface of cryptography | MIT | <https://github.com/python-cffi/cffi> |
| **PyInstaller** | Packaging into a single-file executable (a development-time tool) | GPL-2.0-or-later (with the packaging exception) | <https://github.com/pyinstaller/pyinstaller> |
| **Microsoft Edge WebView2** | The system-level Chromium rendering runtime and SDK | Microsoft software licence terms | <https://learn.microsoft.com/microsoft-edge/webview2/> |

Additional notes:

* The bundled Ruffle is distributed under its **MIT / Apache-2.0 dual licence**, and its licence texts
  ship with the program (see `lib/ruffle/LICENSE_MIT` and `lib/ruffle/LICENSE_APACHE`);
* Qt / PySide6 are distributed under **LGPL-3.0**; this project uses them through dynamic linking and
  has not modified their source code;
* The Edge WebView2 runtime is a system component of Windows 10 / 11; the program calls it through
  its official SDK and does not redistribute the runtime itself;
* This project is released under the **MIT licence** (see [LICENSE](LICENSE)), which is compatible
  with the licences of the dependencies listed above.

## 16. Disclaimer

* This project is for learning and personal use only; please comply with your local laws and
  regulations and with the terms of service of the sites you visit;
* The built-in ad blocking is a **manual, user-marked** mechanism: it does not subscribe to online
  rule lists and does not target any particular website;
* Flash compatibility depends on the third-party open-source emulator Ruffle, and its compatibility
  is determined by that project; this project makes no guarantee whatsoever about the availability of
  any specific piece of Flash content.

## 17. Licence

This project is released under the **MIT licence**:

```
MIT License

Copyright (c) 2026 lvzian

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Licences for third-party components are listed in the previous chapter, "Open-source projects used".
