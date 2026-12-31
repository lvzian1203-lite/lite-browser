# 更新日志

lite browser 从 **v1.1.0086** 到 **v1.7.9** 的完整更新记录（按版本倒序）。

> 版本号并非严格语义化版本：早期使用日期型编号（如 `1.1.0086`），
> 自 `1.6.0` 起改为「主版本.次版本.修订号」的形式。

## 版本速览

| 版本 | 日期 | 一句话概括 |
| --- | --- | --- |
| [1.7.9](#179) | 2026-12-31 | 安全加固：更新清单 Ed25519 签名、GM 消息令牌、默认拒绝网页权限、一次性证书/放行、引导安装器签名校验；PySide6 升到 6.12.1（QtWebEngine Chromium 140） |
| [1.7.8](#178) | 2026-12-12 | 引入 qt-material 与统一主题管理；主题精简为四套（XP / Windows 2000 / HarmonyOS / 哈基米）；新增真实内存基准测试并写入 README；修订 Flash 兼容性说明；修复 WebView2 程序集加载回退 |
| [1.7.7](#177) | 2026-12-12 | 新增 GitHub Releases 更新检测（SHA-256 校验、不自动安装）；修复 WebMessage origin 校验、用户脚本 `@grant`/`@connect` 权限、DataVault 明文降级 |
| [1.7.6](#176) | 2026-12-10 | 安全修复：WebView2 消息桥来源校验、GM 跨域请求改走 safefetch（堵住任意网页读取本地文件）、回包通道不可覆盖、lite: 内部命令收紧 |
| [1.7.5](#175) | 2026-10-11 | 新增油猴脚本（userscript）支持（用户决定是否安装、导向 tampermonkey.net）；补充系统要求说明与旧系统提示 |
| [1.7.4](#174) | 2026-10-11 | 修复英文界面工具栏按钮被挤出可视区、空白页黑屏、创建桌面快捷方式.bat 无法运行；测试跨平台修复 |
| [1.7.3](#173) | 2026-10-11 | 修复首页在部分入口无法加载、哈基米主题重绘为可爱风、「关于」的界面风格随当前主题变化 |
| [1.7.2](#172) | 2026-10-11 | 各系统风格导航按钮与图标重构并删除 win11 主题、新增中英双语界面、修复 4 个国际化缺陷、README 中英双语并重截全部截图 |
| [1.7.1](#171) | 2026-10-06 | 修复多标签页错误页互相覆盖、地址栏回车失效、历史记录写盘开销、解密工具依赖 Qt |
| [1.7.0](#170) | 2026-10-06 | 安全加固（Ruffle 代理 SSRF / 会话授权）、语义修正、测试体系与 CI |
| [1.6.95](#1695) | 2026-10-05 | 内置无广告 Flash（Ruffle）、手动标记屏蔽广告、拦截自动弹窗 |
| [1.6.91](#1691) | 2026-10-05 | 修复浅色模式「黑底看不清」、新增 4 套界面、环境自检与一键修复 |
| [1.6.5](#165) | 2026-10-05 | 修复挂起打断视频播放、新增视频播放自检 |
| [1.6.1](#161) | 2026-10-05 | 启动速度大幅优化、帮助系统、桌面快捷方式 |
| [1.6.0](#160) | 2026-10-05 | 性能 / Cookie 缓存管理 / 错误页 / 证书与网址安全 / 保存打印 / 多套界面 / UA |
| [1.1.0086（分发版）](#110086分发版) | 2026-10-02 | 提供 Windows 安装包与便携版 |
| [1.1.0086](#110086) | 2026-10-02 | 下载模块、历史记录、无痕浏览、数据加密 |

> 日期为对应版本的构建 / 发布时间。

---

## 1.7.9

发布日期：2026-12-31

本版是一次**安全加固 + 依赖升级**：修掉上一轮安全审计列出的全部 15 项。

### 一、依赖升级

* `PySide6==6.12.1`（Qt 6.12.1），QtWebEngine 内置 Chromium 从 **122 升到 140**；
* `cryptography>=45,<52`、`pythonnet>=3.0.5,<4` 增加上限；
* 新增 `.github/dependabot.yml` 与 `.github/workflows/security.yml`（每周 `pip-audit`）。

### 二、更新通道：校验清单 Ed25519 签名

* 新增 `tools/sign_release.py`：从 Release 正文解析 `SHA256(文件名) = 哈希`，
  按文件名排序拼成 `name=digest` 规范化文本，用**离线 Ed25519 私钥**签名，输出签名块；
* `updater.py` 内置公钥（`UPDATE_SIGNING_PUBLIC_KEY`），新增
  `canonical_checksum_text` / `parse_signature` / `verify_checksums_signature`；
* `CheckResult` 新增 `signature_valid`；`verified_manifest` 要求"有哈希**且**签名有效"；
* `download_asset()` 在哈希或签名缺失/无效时**直接拒绝下载**（不再下载后标未验证）；
* 更新对话框显示签名验证状态，未通过时禁用下载按钮；
* 更新对话框只打开本仓库的 https 页面（`html_url` 前缀校验）。

### 三、油猴脚本：GM 消息令牌与防劫持

* `build_bootstrap(token=...)` 把每个引擎随机签发的令牌放进注入脚本闭包，所有 GM 消息
  附带 `__lb_token`；`WebView2Engine._on_web_message` 用 `hmac.compare_digest` 校验，
  缺失或不匹配一律丢弃（此前脚本 id 是元数据 SHA-1，可被页面推算后伪造 GM 调用）；
* 引导脚本在页面脚本运行前绑定原生 `postMessage`，页面即使覆盖
  `window.chrome.webview.postMessage` 也截获不到脚本发出的消息；
* GM 请求号改用 `crypto.getRandomValues` 随机化，`__lbGmResult` 无法被猜测在途 id；
* `@require` 只接受 HTTPS，支持 `#sha256=<hex>`，缓存与引导注入都核对哈希；
* 嵌入脚本的 JSON 中 `</` 转义为 `<\/`。

### 四、其它安全修复

* WebView2 引导安装器：私有临时目录（`tempfile.mkdtemp`）、改走 `safefetch`、
  执行前用 Authenticode 验证签发者必须包含 Microsoft（新增 `litebrowser/winverify.py`）；
* 证书错误放行改为一次性 `Allow`（不再 `AlwaysAllow`，与会话文案一致）；
* `_allow_once` 命中即从集合移除（WebView2 与 QtWebEngine 两个引擎）；
* `shelllink` 的 PowerShell 单引号改为成对转义（`''`）；
* `safefetch` 拒绝带 userinfo 的 URL，Host 头只由 hostname + 非默认端口组成；
* `origin.parse_origin` 把 `file:` 当 opaque origin；
* WebView2 `PermissionRequested` 与 Qt `featurePermissionRequested` 默认拒绝；
* `decrypt_data.py` 不传 `--password` 时交互式（不回显）输入口令。

### 五、测试

新增 `tests/test_security_179.py`（29 个用例）；`tests/test_updater.py` 增加 Ed25519
签名与"未签名拒绝下载"用例；更新 `test_origin.py` / `test_engine_integration.py` 等。
本地 **624 个用例 / 420 个子测试**全部通过，`ruff` 无告警。

## 1.7.8

发布日期：2026-12-12

本版是 **UI Refactoring, Theme System, Performance Benchmark & Documentation**：
引入 qt-material 建立统一主题管理，把主题从七套精简为四套，第一次把**真实内存
测试数据**写进 README，并修订了 Flash 插件的兼容性说明。

### 一、新增：统一主题管理（qt-material）

新增 `litebrowser/theming/`：

```
theming/
├── manager.py    ThemeManager：解析 → 选后端 → 刷 QApplication → 广播
├── backend.py    ClassicBackend（自绘 QSS）/ MaterialBackend（qt-material）
├── material.py   qt-material 加载、资源重定向、主色映射、失败回退
└── overlay.py    追加在 material 之后的项目覆盖层
```

* **两种后端**：XP / Windows 2000 走完全自绘（经典控件不能被 Material 覆盖），
  HarmonyOS / 哈基米走 qt-material + 覆盖层；
* **资源不外溢**：qt-material 默认往 `~/.qt_material` 生成 111 个 SVG，
  这里重定向到 `%APPDATA%\LiteBrowser\qt_material`（同时改
  `qt_material.RESOURCES_PATH` 与 `qt_material.resources.generate.RESOURCES_PATH`）；
* **三层回退**：导入失败 → 不走 material；应用失败 → 回退经典；经典也失败 → 保持原样式；
* **切换不重建**：`apply()` 只改 `QApplication` 样式表与调色板，
  **不重建引擎、标签页、下载任务或信号槽**。

实测：`apply_stylesheet` 在 PySide6 6.8.3 上正常，QSS 约 30 KB；
`density_scale` 需通过 `extra` 传入（不是函数参数）；改主色只有
`extra={"primaryColor": ...}` 生效，写 `primary` 无效。

### 二、主题：七套 → 四套

**移除**：Windows 7 (Aero)、Windows 8.1、Windows 10。

**保留并重做**：

| 主题 | 定位 | 实现 |
| --- | --- | --- |
| Windows XP (Luna) | 亮蓝渐变标题栏、圆角 8px、立体按钮 | 完全自绘 |
| **Windows 2000** | 灰色 3D 控件、深蓝**横向**渐变、直角、凹陷输入框 | 完全自绘 |
| HarmonyOS | 鸿蒙蓝 `#007DFF`、圆角胶囊、柔和层次 | material + 覆盖层 |
| 哈基米（猫猫） | 奶油白 / 樱花粉 `#F08FB0` / 暖黄、猫爪猫耳 | material + 覆盖层 |

原 `win98` 升级为 `win2000`（id 与视觉一起改），旧配置自动迁移。

**旧配置迁移**：`Config._migrate_theme()` 在 `load()` 后执行，映射表：

```
win7 / win81 / win10 → harmony
win98                → win2000
mac                  → xp
win11                → cat
未知 / 空            → xp
```

只改 `ui_theme` 一个键，其余设置原样保留，迁移后**写回磁盘**（不重复迁移）。

### 三、新增：内存基准测试（真实数据）

新增 `tests/performance/`：`memory_benchmark.py`（测量）、`summarize.py`（汇总）、
三类测试页面（A 静态 / B 中等 / C 复杂）、`results/*.json` 原始数据。

**方法**：真实启动程序 → 逐个打开标签并切到前台（后台标签会被 Chromium 节流，
测出来几乎不增长）→ 每档稳定 12 秒 → 连续采样 3 次取中位数 → 每档重复 3 轮 →
关闭全部后记录回收情况。

**口径**：`psutil` 递归收集主进程的全部后代，分「主进程 / 引擎子进程 / 其它」统计 RSS，
给出进程组总量。README 已明确说明 RSS 会重复计入共享页，不能与任务管理器直接对比。

**结果（3 轮中位数，MB）**：

| 页面数 | WebView2 进程组 | QtWebEngine 进程组 |
|---:|---:|---:|
| 1 | 779 | 519 |
| 5 | 1051 | 783 |
| 10 | 1396 | 1128 |
| 20 | 2094 | 1797 |
| 50 | 4234 | 3865 |

* 每多开一页约 **68–70 MB**，两种引擎几乎一致；
* 空闲基线 WebView2 约 625 MB、QtWebEngine 约 455 MB（Edge 多带 GPU/网络/存储/崩溃上报进程）；
* 50 页两个引擎都能跑完，无崩溃、无失败档位；
* 关闭后 WebView2 回落到约 798 MB、QtWebEngine 约 510 MB。

### 四、修订：Flash 兼容性说明

原文案把 Ruffle 描述成「Flash 小游戏网站可以直接游玩」「4399 等实测可玩」，
与实际能力不符。本版统一改为：

> 本程序集成了开源 Flash 插件，提供一定程度的 Flash 内容兼容能力。
> 根据作者实际测试，**Flash 游戏仅有极小概率能够正常运行**。
> 由于 Flash 内容及相关运行环境存在兼容性限制，本功能**不保证 Flash 游戏可用**，
> 不能视为完整的 Flash 游戏支持方案。

同步修改的位置：设置页说明、帮助页 Flash 主题（标题改为「Flash 兼容（Ruffle）」）、
菜单项与提示、README（中英，含更新记录里的旧表述）、CHANGELOG 旧条目加勘误。

Ruffle 的 MIT / Apache-2.0 许可声明**完整保留**。

### 五、修复：WebView2 程序集加载（真实缺陷）

从 GitHub 下载的 zip 解压出来的 `Microsoft.Web.WebView2.Core.dll` 可能被
.NET Framework 判定为「来自网络位置」，`Assembly.LoadFrom` 抛
`HRESULT 0x80131515`，导致「渲染引擎启动失败」。

* `_strip_motw()` 改为**原样重写文件**（比只删 `:Zone.Identifier` 更彻底）；
* 新增 `_add_assembly_reference()`：原路径失败时，把整套运行库复制到
  `%APPDATA%\LiteBrowser\wv2_runtime`，用**本地副本**重试。

### 六、截图与文档

* 新增 `tools/screenshots.py`，真实运行抓图（四主题 × 四窗口 = 16 张），
  输出到 `docs/themes/<id>/`；
* WebView2 是原生子窗口，`QWidget.grab()` 抓不到、`QScreen.grabWindow(winId)`
  又返回全黑，最终改用**全屏截图 + 按窗口几何裁剪**；
* 删除 `docs/` 里 Win7 / 8.1 / 10 / 98 / harmony / cat 六张过时截图；
* README 主题展示区整体重写：每套主题一组主窗口 + 设置窗口，再加四套控件对照；
* 新增 `THIRD-PARTY-NOTICES.md`，登记 qt-material（BSD-2-Clause）、Ruffle
  （MIT / Apache-2.0）、psutil（BSD-3-Clause）等依赖的版本与许可证原文出处。

### 七、测试

累计 **583 个用例 / 420 个子测试**。本版新增：

| 文件 | 用例 | 覆盖 |
| --- | --- | --- |
| `test_theme_manager.py` | 29 | 注册表、解析、后端选择、应用、失败回退 |
| `test_theme_migration.py` | 12 | 旧主题 id 迁移、其他设置不丢、写回、坏 JSON |
| `test_flash_disclosure.py` | 14 | 三处文案一致、禁止夸大表述、许可证保留、勘误 |
| `test_theme_screenshots.py` | 9 | 截图存在/尺寸一致、README 无死链、旧图清理 |
| `test_wv2_assembly_fallback.py` | 7 | 首次失败后复制副本重试、两次都失败要抛错 |
| `test_dpi_and_engines.py` | 8 | 双引擎能力表、四主题 × 四缩放、主题切换不重建引擎 |

同时更新 `test_ui_themes.py`（四套语义）、`test_about_style.py`、`test_toolbar_layout.py`。

### 八、升级提示

1. 配置格式与密钥文件格式**均未变更**，直接覆盖安装即可；
2. 选择过 Win7 / 8.1 / 10 的用户，首次启动会自动切到 **HarmonyOS**；
3. 选择过 Win98 的用户会切到 **Windows 2000**；
4. HarmonyOS 与哈基米的观感由 qt-material + 覆盖层重新实现，与 v1.7.7 不同；
5. 新增依赖 `qt-material==2.17`（打包已包含，无需用户安装）。

---

## 1.7.7

发布日期：2026-12-12

本版是 **Security Hardening & Update System**：新增更新检测，同时把三处安全缺陷
补上。核心原则是"检查不能只是提示"——所有校验都是**硬拒绝 + 日志**，没有一处
被降级成"弹个提醒继续跑"。

### 一、新增：GitHub Releases 更新检测

新增 `litebrowser/updater.py`（约 500 行）与 `litebrowser/updatedialog.py`。

**更新源固定**

```python
REPO_OWNER = "lvzian1203-lite"
REPO_NAME  = "lite-browser"
API_LATEST = "https://api.github.com/repos/lvzian1203-lite/lite-browser/releases/latest"
```

不接受任何外部注入的地址；下载 host 白名单只包含 GitHub 的发布域名
（`github.com` / `objects.githubusercontent.com` / `release-assets.githubusercontent.com` /
`codeload.github.com` / `api.github.com`）。

**版本比较**：SemVer，`1.7.9 < 1.7.10`，`1.7.7-beta.2 < 1.7.7-rc.1 < 1.7.7`。

**资产筛选**：`*-setup.exe` 优先，其次 `*-portable.zip`；同类型取名字最短的。

**SHA-256 校验**

清单从 Release 正文解析，支持三种写法：

```
SHA256(lite-browser-1.7.7-setup.exe) = 394a…
SHA256: lite-browser-1.7.7-portable.zip 394a…
lite-browser-1.7.7-setup.exe: 394a…
```

下载时**边写边算**，结束后比对：

| 情形 | 处理 |
| --- | --- |
| 一致 | 保留文件 |
| 不一致 | **删除文件**并抛 `UpdateError` |
| 清单缺失 | 保留文件，UI 明确标记"无法验证" |

**失败分类**：`RateLimited`（403/429）、`NoRelease`（没有正式版）、`UpdateError`
（非法 JSON / 结构异常 / 网络失败 / 超时 / 非白名单地址）。

**不阻塞 UI**：`UpdateChecker(QObject)` 内部起 daemon 线程，结果经 Qt 信号回主线程；
`busy` 时重复 `start()` 返回 `False`，任何异常都不会让线程静默死掉。

**自动检查**：`QTimer.singleShot(2500, self._maybe_auto_update)`，按
`startup / daily / weekly / manual` 节流。

**安全边界**：不执行、不提权、不自动安装。程序能做的最后一步是"打开所在文件夹"。

### 二、安全修复：WebMessage origin 校验（高危）

**问题**：v1.7.6 的 `_message_source_ok()` 只比较 scheme + hostname，**没有比较端口**：

```python
if src_scheme != cur_scheme or src_host != cur_host:
    return False
```

后果：`http://example.com:8080` 能冒充 `http://example.com`；
`about:` / `data:` / `blob:` 的 `args.Source` 没有 hostname，朴素比较可能放行；
基准取的是**实时 `current_url()`**，导航过程中存在竞态窗口。

**修复**：新增 `litebrowser/origin.py`，把 URL 归一成
`Origin(scheme, host, effective_port)`：

* 显式端口优先，否则补 scheme 默认端口 → `https://a.com` == `https://a.com:443`；
* `urlsplit().hostname` 天然小写、IPv6 去方括号；
* 非法端口 / 缺 host / 相对路径 / opaque scheme / 未知 scheme → 返回 `None`（一律拒绝）。

`_message_source_ok()` 改为与**文档锁定的 origin** 比较：

| 时机 | 动作 |
| --- | --- |
| `_on_nav_starting` | `_document_origin = None`（旧基准立即作废） |
| `_on_source_changed` | 按新 URL 更新 |
| `_on_content_loading` | 按 `current_url()` 锁定 |

导航期间的任何消息都 fail-closed。`file://` 内部页允许 `hover` / `adpick`，
但 `__lite_gm`（特权 GM 请求）要求 `is_web_origin()`。

### 三、安全修复：用户脚本权限（高危）

**问题 1**：`@grant` 解析了但从没用过。`runBlock` 写死 13 个参数名，
**任何脚本（含 `@grant none`）都能拿到 `GM_xmlhttpRequest` 和 `unsafeWindow`**。

**问题 2**：没有 `@connect`，`GM_xmlhttpRequest` 只受 SSRF 约束，任意公网目标都能打。

**问题 3**：没有 `@match` / `@include` 时兜底成 `*://*/*`，等于全站运行。

**问题 4**：`GM_openInTab` 的消息没带 `id`，宿主无从鉴权。

**修复**：

* 新增 `GRANTABLE_APIS` / `ALWAYS_APIS` / `normalize_grants()`
  （`none` 覆盖一切、未知 grant 忽略而非放行）；
* `build_bootstrap` 下发 `grants`，`runBlock` 按它裁剪 `new Function` 的参数表——
  未授权的 API **不在脚本作用域内**，调用得到 `ReferenceError`；
* 新增 `connect_allowed()` 与 `@connect` 解析；未声明时**只允许页面自身 host**；
* `safefetch.request()` 新增 `on_hop` 回调，**每一跳重定向都重新检查** `@connect`；
* `handle_gm_message` 按 grant 二次鉴权（纵深防御），`open` 补上 `id`；
* 移除"无 `@match` 就全站运行"的兜底；
* 安装确认框显示**实际生效**的权限与可访问域名。

**⚠️ 行为变更**：未声明 `@grant` 的脚本升级后会失去全部 GM 能力（页面操作照旧）；
未声明 `@match` / `@include` 的脚本不再运行。两者都符合 Tampermonkey 语义。

### 四、安全修复：DataVault 明文降级（高危）

**问题 1**：`initialize()` 在 DPAPI 失败时静默降级：

```python
except VaultError:
    self._wrapped = self._key      # 32 字节主密钥原文
    self._mode = MODE_PLAIN        # 写进 master.key
```

**问题 2**：`write_text()` 在"密钥存在但未解锁"时静默 `return`，调用方以为保存成功。

**问题 3**：`read_text()` 把"解密失败"折成 `None`，上层当成空数据，
下一次保存就用空列表覆盖那份**其实只是暂时解不开**的文件。

**修复**：

* 新增 `MODE_PLAIN_PENDING`：DPAPI 失败时**不写盘**，只把密钥留在内存，
  由 `main.py` 弹窗询问；默认按钮是「不保存」；
* 新增 `accept_plain_fallback()`：用户明确接受后才落盘；
* `write_text()` 返回 `bool`，四类失败（不可读文件 / 待确认 / 未解锁 / IO 错误）
  都返回 `False` 并记日志；
* 新增 `read_text_ex()` 返回 `READ_OK / READ_MISSING / READ_LOCKED / READ_CORRUPT`；
  `READ_CORRUPT` 的文件被记入 `unreadable_files`，后续写入**直接拒绝**；
* `describe()` 如实区分三种降级原因。

### 五、测试

新增 161 个用例，累计 **503 个用例 / 289 个子测试**：

| 新增文件 | 用例 | 覆盖 |
| --- | --- | --- |
| `tests/test_origin.py` | 34 | 默认端口、IPv6、大小写、opaque scheme、非法端口 |
| `tests/test_userscript_permissions.py` | 40 | grant 归一、API 暴露集合、`@connect`、宿主鉴权、重定向复查 |
| `tests/test_vault_degradation.py` | 18 | DPAPI 失败不写盘、写失败可感知、**解密失败禁止覆盖** |
| `tests/test_updater.py` | 60 | 版本比较、限流/非法响应、哈希不匹配删除、白名单、并发保护 |
| `tests/test_engine_integration.py` | 26 | WebView2 生命周期、消息链路、Qt 导航拦截、能力差异 |
| `tests/test_resilience.py` | 13 | 下载中断、渲染进程崩溃、标签恢复 |

同时更新了 `test_security_hardening.py`（origin 语义 + 7 条新断言）、
`test_userscripts.py`（4 条按新语义重写）。

本机结果：`pytest tests` → **503 passed / 289 subtests passed**；
`ruff check litebrowser tests` → 无告警。所有断言都是行为断言，
没有用 `skip` 掩盖失败。

### 六、升级提示

1. 直接覆盖安装即可，配置格式与密钥文件格式**均未变更**；
2. **首次启动会访问一次 GitHub API**（约 2 KB）。不想联网可在
   「设置 → 更新」改成「仅手动检查」；
3. 已安装的用户脚本若没写 `@grant` / `@match`，需要按 README
   「十一、用户脚本权限」补上元数据；
4. 若你之前在 DPAPI 不可用的环境里接受过明文主密钥，那个 `master.key` 继续可用，
   `describe()` 会显示"主密钥以明文保存（DPAPI 不可用）"。

---

## 1.7.6

发布日期：2026-12-10

本版是一次**纯安全修复**，不改界面、不改功能语义。起因是对 v1.7.5 二进制做完整静态审计
（解包 PyInstaller 归档 + 反汇编全部 3.13 字节码）时发现：油猴脚本的宿主消息桥没有做
来源校验，而 `GM_xmlhttpRequest` 直接走了裸 `urllib`——两者组合起来构成“任意网页读取
本机任意文件”的完整攻击链。

### 一、WebView2 消息桥来源校验（高危）

**问题**：`chrome.webview.postMessage` 对任何被加载的文档都可用，WebView2 把来源校验
完全交给宿主；v1.7.5 的 `_on_web_message` 只取 `args.TryGetWebMessageAsString()`，
**从未读过 `args.Source`**。任何网站（或页面里的跨源 iframe、被投毒的第三方脚本）
都能直接调用完整 GM API。

**修复**：

* 新增 `WebView2Engine._message_source_ok(args)`：按 `args.Source` 的 scheme + host
  与当前文档逐项比对，不一致即丢弃并写 `log.warning`；
* 当前文档尚未确定（`about:` / 正在导航）时一律拒绝，避免时序窗口；
* 校验放在 JSON 解析之后、**任何特权动作之前**。

### 二、GM_xmlhttpRequest 改走 safefetch（高危）

**问题**：`_perform_request` 使用 `urllib.request.urlopen`。`urllib` 默认启用
`FileHandler`，于是 `file:///C:/Users/…/Documents/xxx` 会被当成普通请求读取，内容装进
`body` 回传页面；`http://127.0.0.1/`、`192.168.*`、`169.254.169.254`（云元数据）也能被
当作内网探针使用。原先 Ruffle 代理已有完整 SSRF 防护（`safefetch.py`），但这条路径
完全绕过了它。

**修复**：新增 `safefetch.request()`，与 `safefetch.fetch()` 共用同一套校验：

* scheme 白名单（仅 `http` / `https`），`file:` / `data:` / `javascript:` 直接拒绝；
* `resolve_public()` 要求**全部**解析结果为公网地址（沿用 v1.7.0 的判定，
  含 IPv4-mapped IPv6、组播、保留段）；
* TCP 连接钉死在已校验 IP（`_pinned_connection`），逐跳重新校验，最多 5 次跳转；
* 响应体积上限；301/302/303 降级为 GET 并丢弃请求体，307/308 保留方法与请求体；
* 方法与请求头白名单：`Host / Connection / Content-Length / Transfer-Encoding /
  Accept-Encoding / Proxy-Connection / Upgrade / Keep-Alive / TE / Trailer` 一律不可覆盖；
  头名或头值含 CRLF 直接丢弃（防请求头注入与响应拆分）。

`_perform_request` 返回结构保持不变（`ok / status / statusText / body / url`），
被拒时返回 `ok=False` 并在日志里记录原因，用户脚本侧感知为普通网络失败。

### 三、GM 回包通道不可被页面覆盖（高危）

**问题**：`window.__lbGmResult` 是普通全局函数，页面把它替换掉之后，其他脚本的 GM 响应
（含 Cookie、接口返回）会被静默劫持。

**修复**：注入脚本改用 `Object.defineProperty(window, name, { value, writable: false,
enumerable: false, configurable: false })` 固定 `__lbGmResult` / `__lbGmMenu`；
若页面上已存在不可配置的同名属性（极端情况），退化为直接赋值并保持可用。

### 四、`lite:` 内部命令收紧（中危）

**问题**：`engine.handle_internal_url()` 会把任何 `lite:` 开头的 URL 直接转成
`command_requested`，而网页可以 `location.href = 'lite:allow?url=...'`：

* `lite:allow?url=<任意地址>` 会把它塞进 `_allow_once` → **恶意站点可以给自己发
  “本次放行”通行证，再导航过去，完全跳过可疑网址警告页**；
* `lite:adpick?selector=&host=` 允许跨站写入广告屏蔽规则。

**修复**：

* `lite:allow` 只放行与 `engine._blocked_url` 完全一致的地址（兼容一次/两次 URL 编码），
  不匹配则记日志并忽略；
* `lite:adpick` 校验 `host` 与当前页面 host 一致，跨站写入忽略；
* `handle_gm_message` 的 `value` / `menu` 分支要求 `store.at(id)` 命中——只允许操作
  **已安装脚本**的数据；`open` 分支只允许 `http` / `https`，挡掉 `file:` / `lite:` /
  `javascript:` 等能操纵本程序自身界面的 scheme。

### 五、用户脚本安装与依赖下载加固

`UserScriptStore.parse_url()` 与 `@require` 下载同样改走 `safefetch.request()`：
把链接拖进浏览器、或在页面里点击 `.user.js`，都不会再让本程序去访问内网或本地文件。

### 六、测试

新增 `tests/test_security_hardening.py`（29 用例）：

* `safefetch.request` 的 scheme / 内网地址 / 危险方法拦截；
* 危险请求头与 CRLF 头注入过滤；
* `_perform_request` 对 `file://`、`127.0.0.1`、`10.0.0.1`、大写 `FILE://` 的回归断言；
* `handle_gm_message` 各分支的权限校验（含“未知脚本 ID 不得写值”）；
* `lite:allow` 精确匹配（放行同一地址 / 拒绝其他地址 / 无拦截地址时拒绝）；
* `_message_source_ok` 的同源放行与跨源、跨 scheme、空来源、未知文档拒绝。

本机结果：**29 项新测试全部通过**；全量 `pytest tests` 为 284 passed / 12 skipped /
3 failed，其中 3 个失败为 DPAPI 在测试容器内不可用导致（`CryptProtectData` 返回失败，
`DataVault.initialize()` 为 False），**在未修改的 v1.7.5 源码上同样失败**，与本版改动无关；
`ruff check litebrowser tests` 无告警。

### 七、升级提示

* 本版没有配置格式变更，直接覆盖安装即可；
* 若你曾在 v1.7.5 上打开过不可信的网页，建议顺手清理
  `%APPDATA%\\LiteBrowser\\webview2` 下的站点数据（设置 → 隐私与安全 → 清除站点数据）。

---
## 1.7.5

发布日期：2026-10-11

### 一、油猴脚本（userscript）支持

功能来自 1.0.test 试验版的完整实现（`userscripts.py`，730 行），本版移植进正式线：

* **元数据解析**：`==UserScript==` 块，支持
  `@name / @namespace / @version / @description / @match / @include /
   @exclude / @run-at / @grant / @require`；
* **URL 匹配**：Chrome 匹配模式（scheme / host 通配 / path）、`<all_urls>`、
  `/正则/` 写法、glob 兜底；
* **GM API 兼容层**：`GM_info / unsafeWindow / GM_getValue / GM_setValue /
  GM_deleteValue / GM_listValues / GM_addStyle / GM_log / GM_setClipboard /
  GM_notification / GM_openInTab / GM_registerMenuCommand / GM_xmlhttpRequest`；
* **GM 数据**存进与书签/历史同一套 **AES-256-GCM** 加密库（`data/userscripts.dat`），
  不是明文；`GM_xmlhttpRequest` 由宿主代发，绕过同源限制；
* `@require` 依赖安装时下载缓存、注入时内联；`@run-at` 三种时机都支持。

**由用户决定是否安装**：访问 `.user.js` 时（地址栏、程序内打开、页面里点击）
不直接导航，而是先下载解析并弹确认框，列出名称 / 版本 / 命名空间 / 说明 /
生效范围 / 运行时机 / 申请权限 / 依赖脚本，并提示脚本能读写网页、能代发跨域请求；
**默认按钮是「取消」**；用户取消则磁盘上不留任何文件（安装拆成
`parse_text`/`parse_url` 解析 + `commit()` 落盘两阶段）。

**界面**：「工具 → 油猴脚本管理」(Ctrl+Shift+U)：脚本列表、从文件安装、
从网址安装、启用停用、删除、打开脚本目录；
「工具 → 获取油猴脚本（官网）」与管理窗口里的按钮直达
**https://www.tampermonkey.net/** 与 Greasy Fork。**程序不预装任何脚本**。

**运行可行性实测**（真实 WebView2 + 真实页面）：

    页面侧探测: {"title":"油猴脚本已生效","marker":"userscript ok",
                "color":"rgb(1, 2, 3)","ran":true}
    GM_setValue 落库: {'e2e': 'from-page'}

即注入执行、改 DOM、挂样式、GM 数据持久化四条链路都通。

### 二、系统要求

**本程序要求 Windows 10 或 Windows 11（64 位）**，更早的 Windows 不支持。

* 安装程序在解包前检查系统版本（用 `RtlGetVersion` 取真实内核版本，
  避免 `Environment.OSVersion` 把 Win8.1/10 误报成 6.2），不满足时弹窗说明原因并以退出码 3 结束，
  不会装到一半才失败或装完打不开；
* `lite browser.exe --env-report` 的诊断报告新增「系统支持」一行；
* 便携版附带 `检查系统版本.bat`（只用 cmd 内建命令），可先自查系统版本。

### 三、测试与验收

* 新增 `tests/test_userscripts.py`（29 用例）：匹配规则、元数据解析、
  存储层（含"GM 数据不得以明文落盘"与两阶段安装"解析不写盘"）、
  GM 消息处理、油猴官网链接与"安装必须经用户确认"的静态检查；
* 新增 `tests/test_oscompat.py`（16 用例 / 13 子测试）：版本号解析
  （含 Win11 的 build 区分与垃圾输入）、支持等级、提示文案关键事实、
  以及三条接线静态检查（安装程序须在解包前检查且用 `RtlGetVersion`、
  便携版脚本须为 CRLF 且不依赖 PowerShell、诊断报告须含系统行）；
* 补 58 条英文译文，i18n 覆盖率测试保持全绿；
* 本地：`pytest` **270 passed, 249 subtests passed**；`ruff` 无告警。

## 1.7.4

发布日期：2026-10-11

### 一、修复英文界面下工具栏按钮被挤出可视区

**现象**：同一窗口宽度下，中文 XP 工具栏可见「后退 … 下载 历史 无痕 设置」，
切到英文后只剩到「下载」——**历史 / 无痕 / 设置三个入口消失**
（快捷键仍在、功能没坏，但入口不见了）。

**根因**：经典主题用「图标 + 文字」按钮，英文标签明显更长
（主页 → Home page、收藏夹 → Favorites、无痕 → Incognito）。
新增测试实测各按钮 sizeHint 之和：

| 组合 | 宽度 |
| --- | --- |
| 中文 XP（文字+图标） | 800px |
| 英文 XP（文字+图标） | **1030px（+29%）** |
| 英文 XP（仅图标） | **356px** |

所有 action 都是无条件 `addAction`，宽度不足就被挤出可视区，
而且没有 `>>` 溢出提示按钮，用户得不到任何提示。

**修复**：`apply_nav_style()` 里，英文界面下经典主题自动降为纯图标
（`if is_english(): show_text = False`）。
只影响 XP / 98 两套经典主题，现代主题本来就是 IconOnly；
**只改显示风格，没有删除或隐藏任何 action**——测试断言 13 个 action 在
「中/英 × 六套主题」共 12 种组合下数量一致且都可见。
未使用 `setExtensionEnabled`：实测 PySide6 的 QToolBar 没有这个方法。

### 二、修复打开浏览器主页黑屏

**现象**：空白页（`about:blank`、「使用空白页」启动、首帧之前的加载空窗）
在界面上表现为**一片纯黑**，实测页面区域 RGB ≈ (18,18,18)。

**根因**：WebView2 默认背景透明，空白文档没有内容可画，透出黑色合成面。

**修复**（两处互为兜底）：

* 显式设置 `controller.DefaultBackgroundColor = Color.White`。
  **关键细节**：必须先 `clr.AddReference("System.Drawing")`，
  否则 import 抛 ModuleNotFoundError 被 except 吞掉，表现为"设了却没效果"；
* 在引擎就绪与 DOM 加载后注入白色底。about:blank 不执行文档创建期的注入脚本，
  必须主动补一次。实测页面区域 (18,18,18) → **(255,255,255)**。

注入的两条安全约束（都踩过坑）：只在 html 与 body **都**没有背景时才补
（inline 样式优先级高于样式表，否则会顶掉网站自己的背景色）；
且只设 html 不设 body（CSS 规定 body 背景会传播到画布，但给 html 设了背景后
传播失效，body 只覆盖自身内容高度）。修正后复验：
空白页 (255,255,255)、演示页 (247,249,252) 各自正确。

### 三、修复「创建桌面快捷方式.bat」不能运行

**现象**（真实执行捕获）：

    'E' is not recognized as an internal or external command
    Value does not fall within the expected range.
    + ... $s.TargetPath=''; $s.WorkingDirectory=''; $s.IconLocation=''; ...

**根因**：仓库里三个 `.bat` 都是 **LF-only 行尾**（0 个 CRLF）。
cmd.exe 需要 CRLF，LF 会拆碎 `if (...)` 块与变量展开，
于是 `%EXE%` 展开为空、命令行碎片被当成命令执行。

**修复**：三个 .bat 全部转 CRLF；重写「创建桌面快捷方式.bat」，
只把 **ASCII** 传给 PowerShell（中文经 cmd → PowerShell 传递时编码易被误解），
路径改用 `$env:` 传参并增加失败分支。
实测快捷方式生成成功，TargetPath / WorkingDirectory / IconLocation / Description
全部正确、目标存在、退出码 0。

### 四、测试跨平台修复（Linux 上 4 个用例失败）

`tests/test_engine_pages.py` 的 `_path_of()` 用 `lstrip("/")` 还原 file:// 路径，
只对 Windows 成立：POSIX 的 `file:///tmp/x.html` 路径部分本身是绝对路径，
去掉前导斜杠就变成相对路径。改用 `urllib.request.url2pathname()`
（必须传 `urlsplit(...).path`，传完整 URL 会把 `file:///` 留在结果里）。

### 五、文档

* 重新截取 `screenshot-main.png`（中文，状态栏 v1.7.4）、
  `screenshot-en-main.png`（英文，可见按钮齐全）；
* `screenshot-flash.png` 改为**内置 Ruffle 实际运行 Flash 小游戏**的画面，
  不再与 `screenshot-video-check.png` 共用同一张图；
* 删除与 `screenshot-main.png` 内容完全相同的 `screenshot-theme-xp.png`
  （两个文件 MD5 一致，白占 208KB），README 引用改为 `screenshot-main.png`；
* `docs/` 内已无重复 MD5。

### 验收

* 本地：`pytest` **225 passed, 236 subtests passed**；`ruff check litebrowser tests` 无告警。
* 用户数据格式未变；未改动 `safefetch.py`；未删除任何工具栏 action。

## 1.7.3

发布日期：2026-10-11

### 一、修复首页在部分入口无法加载

**现象**：打开浏览器后「主页」打不开——地址栏里的地址看着是对的，页面却加载失败。

**根因**：配置里的首页经常写成不带协议头的 `cn.bing.com`，也可能被填成关键字。
程序里本来就有 `normalize_homepage()` 负责补全这类写法，但**只有启动路径调用了它**：

* 工具栏「主页」按钮（`go_home()`）→ 把原始配置直接交给导航；
* 内置错误页的「回到主页」命令 → 把原始配置直接交给内核；
* 「＋ 新标签页」（关闭最后一个标签页后自动新建）→ 同样用原始配置。

于是首页写成 `cn.bing.com`、`localhost:8123` 或关键字时，
启动能打开、点「主页」却打不开。

**修复**：新增唯一解析入口 `MainWindow.home_url()`：

* 统一补全协议头（`cn.bing.com` → `https://cn.bing.com`，`localhost:8123` → `http://localhost:8123`）；
* 补全后仍没有协议头，说明填的是关键字，改由默认搜索引擎打开；
* 首页为空时回退到默认首页；
* **启动 / 主页按钮 / 错误页回到主页 / 新标签页四个入口全部改走它**。

**测试**：新增 `tests/test_home_url.py`（8 个用例 / 15 个子测试），
含静态检查"除 `home_url()` 自身外不允许再直接读 `config.homepage`"。

### 二、哈基米主题重绘为可爱风

v1.7.2 的哈基米主题观感不及预期：暗棕橙配色偏"土"，猫爪与箭头两个元素硬叠在一起
（停图像"棉花糖 + 叉"、刷新环被箭头压断、小图标里的猫爪成了噪点）。本版重做：

* **配色**：整主题改为柔和樱花粉——标题栏 `#FFE7F0 → #FFA8C8` 渐变、
  奶白面板 `#FFF8FB`、玫红描边 `#F2B9CE`、粉色强调 `#FF7BA9`；
  圆角由 12 放大到 14，导航胶囊半径 14、高 34；
* **后退 / 前进**：圆胖的粗描边箭头，猫爪放在箭头开口处的自然空白里，
  不再与箭头重叠；肉垫带内层高光；
* **停止**：圆胖实心叉号，中心**镂空**一枚猫爪——一个造型 + 一块负空间，干净不糊；
* **刷新**：粗圆环箭头，圆心留出空隙放猫爪；
* **主页**：**猫耳朵小屋**（屋顶两侧伸出两只实心小耳朵）+ 门里一枚猫爪，一眼就懂又最可爱；
* 新增 `_paw_hole()`：用 `CompositionMode_Clear` 在实心剪影上挖出猫爪，
  缩到 16px 也不糊；顺手修正一处坐标 bug（比例被重复乘 `s`，箭头被画到画布外）。

**测试**：`tests/test_ui_themes.py` 新增 `CatCuteStyleTests`（6 个用例）——
主色调必须是粉色系（防止退回棕橙）、标题栏必须够浅、肉垫颜色是粉色、
圆角足够柔和、哈基米图标必须与 modern/harmony/flat/aero 都不同、
五个导航图标在 32px 下必须有足够着墨。

### 三、「关于」里的界面风格随当前 UI 变化

**现象**：无论用哪套主题，「关于」都显示「界面风格：Windows XP (Luna)」。

**根因**：这段文案在 `AboutPanel` 里**写死**成字符串，从未读过当前主题；
而且整段 info 是普通 f-string，没有接入翻译层，英文界面下仍是中文。

**修复**：

* 「界面风格」改为读取 `theme.current().name` 并过 `tr()`，
  主题名同样跟随界面语言（英文下显示 `Hakimi (Cat)` / `HarmonyOS`）；
* 整段 info 改成带 5 个占位符的 `trf` 模板并补英文译文；
* 面板内加 500ms 轻量定时器同步文本（主题 id 未变时直接返回），
  已打开的「关于」也会随主题切换立刻更新。

**测试**：新增 `tests/test_about_style.py`（5 个用例 / 7 个子测试）——
七套主题各显示自己的名字且互不相同、不再出现写死的 Windows XP、
面板打开后切换主题文本会更新、中英文下文案都正确，以及静态检查防止再次写死。

### 验收

* 本地：`pytest` **211 passed, 206 subtests passed**；`ruff check litebrowser tests` 无告警。
* 用户数据格式未变（`bookmarks.dat` / `history.dat` / `downloads.dat` 加密方式与
  `adblock.json`、`blocklist.txt`、`settings.json` 结构均未改动）。
* 重新截取受影响的截图：哈基米主题整窗、以及展示「界面风格：哈基米（猫猫）」的「关于」。

## 1.7.2

发布日期：2026-10-11

### 一、各系统风格的导航按钮与图标重构，删除 win11 主题

**保留边框风格，重做控件。** 每套主题原有的标题栏渐变、圆角与边框配色不变，
只把**后退 / 前进 / 停止 / 刷新 / 主页**等导航按钮的布局与图标按对应系统重做：

| 主题 | 按钮布局 | 图标风格 |
| --- | --- | --- |
| Windows XP (Luna) | 图标 + 文字（经典 IE） | 原版彩色大图标 |
| Windows 98 | 图标 + 文字 | 原版彩色图标 |
| Windows 7 (Aero) | 纯图标 24px，**后退/前进连体** | Aero 玻璃球 |
| Windows 8.1 | 纯图标 22px，无圆角 | 细圆环 + 扁平箭头 |
| Windows 10 | 纯图标 24px | Fluent 细线箭头 |
| HarmonyOS（鸿蒙） | 圆形悬停底，强调色 | 粗圆头线条 |
| 哈基米（Win11 风格） | 胶囊悬停底 + 连体布局 | **猫爪 + 功能组合** |

* **哈基米主题的按钮图标在表意的同时带猫爪元素**：后退/前进＝箭头接猫爪、
  停止＝猫爪托叉号、刷新＝环形箭头中心猫爪、主页＝屋顶上踩猫爪印；
  其余工具栏图标（转到/收藏/下载/历史/无痕/设置/查找/星标）也改为暖橙色描边并点缀猫爪。
* **删除 win11 主题**：其 Mica 外观由哈基米主题承载（哈基米即 Win11 风格 + 猫爪元素）。
  旧配置若写着 `win11` 会自动回退到哈基米，不会出现未知主题。
* 导航按钮的排版通过动态属性（`navPos`）实现"连体"效果，
  避免在实时切换主题时重新挂载控件导致闪烁。
* 新增 `tests/test_ui_themes.py`（**20 个用例 / 104 个子测试**）：
  主题清单与 win11 回退、导航字段合法性、五种风格下全部图标均能正常绘制且互不相同、
  猫爪图标含暖色且与经典版不同、图标缓存按风格区分、样式表包含导航规则。

### 二、新增中英双语界面

* 新增 `litebrowser/i18n.py`：**以中文原文为键**的翻译层（改成抽象键会失去可读性，
  且漏翻时只会退回中文而不是显示键名）。提供 `tr()`、`trf()`（`{0}` 占位符）、
  `tr_text()`（长文本逐行）、`tr_html()`（内置页面短语级）；
  中文环境下 `tr()` 原样返回、零额外开销。
* 新增 `litebrowser/catalog_en.py`（**947 条**英文译文，由构建脚本生成）与
  `litebrowser/catalog_extra.py`（手工条目：错误页文案、主题名、内核名、默认书签等）。
* **717 处**界面文字接入翻译层，覆盖 13 个界面模块；由 AST 工具自动包装，
  f-string 会重写为 `trf("模板 {0}", 表达式…)`，长模板（错误页 HTML、帮助正文）
  改由短语/逐行翻译处理，不产生巨大的翻译条目。
* 「设置 → 外观」新增**界面语言**下拉（中文（简体）/ English）；切换后写入配置
  `ui_language`，重启程序整体生效；英文环境下首次运行生成的默认书签标题也是英文。
* 新增 `tests/test_i18n.py`（**21 个用例**）：语言清单与归一化、中文模式原样返回、
  英文模式命中译文、未知字符串回退、占位符一致性、坏模板容错、
  `tr_html`/`tr_text` 的替换与保留、**覆盖率**（用运行时真实查找验证 621 条界面字面量
  都能翻成英文）、以及**零中文残留**（子进程复现真实启动顺序，
  检查 21 个帮助主题与两个内置页面）。

### 三、修复国际化过程中发现的 4 个真实缺陷

1. **打开设置会弹模态框并阻塞**：载入配置时 `setCurrentIndex` 触发语言下拉的
   `currentIndexChanged`，处理函数弹出"语言已切换"提示框——每次打开设置都会莫名弹窗，
   严重时阻塞对话框构造。现用载入标志位屏蔽信号，并且值没有变化就直接返回。
2. **帮助里主题名 / 内核名仍是中文**（"Windows 98 / 2000 经典、哈基米"）：
   模板翻译了但**插值**没有；现插值处也走 `tr()`，并补上内核名译文。
3. **短语替换把中文句子切碎**：实测 `直接使用 IP 地址访问` 被替换成
   `直接使用 IP Address访问`，也出现过 `On startupAutomatic` 这类拼接病句。
   现限制"只替换短短语、且短语必须独立出现（两侧不能紧邻其它中文）"，
   长文本只做整行匹配——宁可保留中文，也不产生病句。
4. **模块级 `tr()` 在导入期执行**：`main.py` 顶部导入界面模块发生在读取
   `ui_language` 之前，导致 61 处模块级 `tr()`（UA 预设名、诊断项名称等）
   被永久固定在中文。现把界面模块的导入移入 `main()`，**先定语言、再导入**，
   一次修好全部 61 处。

### 四、文档：README 改为中英双语，全部截图重新截取

* README 顶部增加语言切换，正文同时提供**中文全篇**与 **English** 全篇。
* **全部 26 张截图重新截取**，并新增英文界面两张：
  7 套 UI 主题、深色模式、主界面、6 个设置页、历史 / 下载 / 气泡 / 帮助 / 关于 /
  错误页 / 恶意网址警告 / 视频自检 / 广告屏蔽 / 启动画面 / 安装向导、
  英文主界面、英文设置页。
* 截图改用**本地示例页**（`http://localhost:8123/`）渲染，
  不含广告、登录框与第三方站点内容，可离线复现，避免把真实站点的新闻热词、
  登录弹窗等无关内容带进文档。
* 已废弃的 `screenshot-theme-win11.png` 一并移除。

### 验收

* 本地：`pytest` **190 passed, 181 subtests passed**；`ruff check litebrowser tests` 无告警。
* 用户数据格式未变：`bookmarks.dat` / `history.dat` / `downloads.dat` 仍为
  AES-256-GCM 加密，`adblock.json`、`blocklist.txt`、`settings.json` 结构兼容，
  仅新增配置项 `ui_language`。

## 1.7.1

`2026-10-06`

本版修复一个多标签页正确性缺陷、一个用户直接反馈的地址栏问题、一个会随
使用时间变差的性能问题，并让数据解密工具摆脱 Qt 依赖。
**用户数据格式完全不变**（书签 / 历史 / 下载 / 设置 / 加密文件均可直接沿用）。

### 修复

* **多标签页错误页文件互相覆盖**（正确性 bug）：
  ``show_error_page()`` 原先用**实例级**计数器命名 ``internal-<n>.html``，
  而每个标签页是一个独立的引擎实例，计数器都从 1 开始 → 多个标签页写出同名文件；
  它还会 ``glob("internal-*.html")`` **删光共享目录下所有同名文件**，
  包括其它标签页正在显示的那一份。结果是标签页 A 的错误页被 B 删除/覆盖，
  刷新后变成「文件不存在」或显示成别的标签页的内容。
  现在文件名改用随机 UUID，清理逻辑改为 ``_sweep_stale()``：
  只按修改时间回收超过 1 小时的孤儿文件（程序异常退出遗留），不再按前缀全量删除。
* **地址栏回车"没反应"**（用户实测反馈）：
  ``_on_url_changed()`` 原先无条件用引擎上报的 URL 覆盖地址栏文本。
  用户点进地址栏开始输入后，首页加载完成 / 页面重定向同样会上报 URL，
  于是刚输入的网址被悄悄换回旧网址；此时按回车其实执行了，
  但导航目标是旧网址，看起来就像回车无效（稍后点「转到」却正常）。
  现在新增 ``address_keeps_user_input()`` 判定：地址栏**有焦点且内容被改动过**
  时保留用户输入；提交导航后清除改动标记，使地址栏随后能更新为规范化网址。
* **历史记录写盘开销**（唯一会随使用时间必然变差的问题）：
  ``record()`` 原先每次访问都要「O(n) 线性去重（最多 2 万条）+ 全量序列化 +
  AES-256-GCM 加密 + 同步写盘」，且运行在 UI 线程。
  现在改为**合并写盘**：``record()`` 只置脏标记，由 2 秒单次定时器统一落盘；
  程序退出（``closeEvent``）调用 ``flush_now()`` 保证不丢数据；
  删除/清空仍立即写盘。实测连续 20 次访问由 20 次全量加密写盘降为 1 次。
* **非中文系统上命令行工具中文输出崩溃**：
  在英文 / 其它区域的 Windows 上，当标准输出被重定向（管道、文件、CI 捕获 stdout）
  时，Python 用系统 ANSI 代码页（英文系统 cp1252）编码，打印中文会抛
  ``UnicodeEncodeError: 'charmap' codec can't encode characters`` ——
  实测 ``PYTHONIOENCODING=cp1252 python tools/decrypt_data.py --list`` 直接退出码 1。
  这对**数据恢复**工具尤其致命（用户很可能在非中文系统上把结果重定向到文件）。
  新增零依赖的 ``litebrowser/console.py``：输出到真实控制台时只放宽
  ``errors=replace``（中文照旧正常显示），输出被重定向时改用 UTF-8；
  ``tools/decrypt_data.py`` 与 ``main.py --env-report`` 均已接入。

### 改进

* **数据解密工具不再依赖 PySide6**：``litebrowser/__init__.py`` 原先
  ``from .config import ...``，而 ``config`` 依赖 ``PySide6.QtCore``，
  于是导入本包任何子模块都会拉起 Qt —— 实测在未安装 PySide6 的环境下
  ``python tools/decrypt_data.py --list`` 直接 ``ModuleNotFoundError`` 崩溃。
  这是**数据恢复**工具，用户往往正是浏览器出问题、想抢救书签和历史时才用它，
  此时要求先装 200MB+ 的 Qt 并不合理。现在：
  * 新增零依赖的 ``litebrowser/version.py``（版本/作者/版权常量），
    ``config`` 重新导出，既有 ``from litebrowser.config import APP_VERSION`` 不受影响；
  * ``litebrowser/__init__.py`` 改为 PEP 562 惰性 ``__getattr__``。

### 测试

* 新增 ``tests/test_engine_pages.py``（9）、``tests/test_address_bar.py``（13）、
  ``tests/test_package_import.py``（11）、``tests/test_history_flush.py``（12）。
  其中错误页与地址栏两组用例**在修复前实测失败**（分别为
  「5 个标签页应有 5 个不同文件 1 != 5」「A 的错误页内容被 B 覆盖」
  「'https://cn.bing.com/' != 'baidu.com'」），修复后全部通过。
* 用例总数 104 → **149**；``ruff check litebrowser tests`` 无告警。
* 既有用例 ``test_persistence_round_trip`` 由"record() 立即可见"改为
  显式 ``flush_now()`` 后验证可读回——这属于被本次有意修改的实现细节，
  断言语义（数据能持久化并被读回）没有削弱。
* **CI 修复过程记录**（对后续维护有用）：
  1. 首次推送（``7261285``）CI 失败，失败步骤是「运行单元测试」；
  2. 第一轮修复（``f079ebf``）以为是无桌面环境导致 ``hasFocus()`` 为 False，
     把地址栏测试改成不依赖平台焦点的替身方案，并给 workflow 加了
     ``QT_QPA_PLATFORM=offscreen`` —— 仍然失败；
  3. 第二轮定位到真因（``4d43666``）：新测试暴露的是上面那条
     **cp1252 编码缺陷**。修复后 CI 通过（run #6 = success）。
  教训：job 日志下载需要 token（匿名访问返回 403），本次是靠"在本地
  用 ``PYTHONIOENCODING=cp1252`` 复现 runner 的英文区域环境"定位的；
  以后排查 CI 差异时，优先复现"区域 / 编码 / 无桌面"这三类环境差异。

### 已评议但本版未采纳的建议

* **把 14MB 的 Ruffle wasm 移出 Git**（改为构建时下载或使用 Git LFS）：
  本版**暂缓**。理由见下方「已知事项」。
* **用 ``git fast-import`` 重建 1.1.0086 → 1.6.95 的历史**：**跳过**。
  本机已找不到那 7 个版本的源码（仅存一个不同的 ``1.0.test`` 构建目录），
  按"不要为了好看伪造历史"的原则不做重建，后续正常增量提交。

### 已知事项

* ``lib/ruffle/826bb0938097485a2c9d.wasm``（13.58 MB）仍在 Git 里，
  仓库体积约 28 MB 中二进制约 15 MB。``.gitattributes`` 已把
  ``*.wasm`` / ``*.dll`` 标为 binary，不会产生无意义的差异。
  后续若改为「构建时下载」，需要额外满足两点，否则会**静默弄坏 Flash**：
  1. ``litebrowser/ruffle.py`` 的 ``available()`` 只检查 ``ruffle.js`` 是否存在，
     因此下载步骤必须**同时校验 wasm 存在**并在缺失时让构建失败；
  2. 打包后需重新验证 4399 等站点确实能玩（v1.7.0 已验证的基线）。
  在补齐这两点之前，保留随包分发更稳妥（构建流程目前完全离线可用）。
* **静默 ``except``**：UI 绘制与探测路径仍有少量剩余
  （``theme.py`` / ``widgets.py`` / ``webview2doctor.py`` 等非关键路径），
  与 v1.7.0 报告一致，未在本版继续收敛。

---

## 1.7.0

`2026-10-06`

本版是一次**安全与工程质量迭代**，按外部 Code Review 清单执行，
在解决安全问题的同时**没有改变产品定位、界面风格与用户数据格式**。

### 安全修复（P0）

* **修复 Ruffle 代理的 SSRF 风险**：
  原实现只校验初始 URL，且依赖 `urllib` 的自动跳转——攻击者可以用
  `https://attacker/a.swf` → `302 http://127.0.0.1:xxxx/` 绕过检查。
  现改为**手动逐跳**处理跳转（最多 5 次），每一跳都完整重跑安全校验：
  * 只允许 `http` / `https`，拒绝 `file:` / `ftp:` / `data:` / `javascript:` 等；
  * 解析主机名的**全部** A / AAAA 记录，任一为非公网即拒绝
    （loopback / private / link-local / multicast / reserved / unspecified，
    含 `::ffff:127.0.0.1` 这类 IPv4-mapped IPv6）；
  * **TCP 连接钉死在已校验的 IP 上**，Host 头与 TLS SNI / 证书校验仍用域名，
    因此校验通过后再发生 DNS 重绑定也无法把连接导向别的地址；
  * 响应体积限制（`Content-Length` 预检 + 流式读取上限）与内容校验
    （必须是合法 SWF，`text/html` 等网页响应直接拒绝）。
  * 实测踩到一个 `ipaddress` 陷阱：`is_global` 对组播地址（`224.0.0.1`、`ff02::1`）
    返回 `True`，已改为按类别逐项显式判断。
* **Ruffle 代理不再把 Referer 当唯一授权依据**：新增按播放会话发放的
  **随机 token**（`secrets.token_urlsafe(32)`，带过期时间与数量上限），
  代理请求必须携带有效 token；token 随文档导航轮换、标签页关闭即失效，
  且不会写入历史记录（内置页面地址不参与历史记录）。Referer 降级为辅助信号。

### 语义与文案修正（P1）

* **明确 netsec 是本地启发式规则，而非恶意网址库**：
  新增 `netsec.DISCLAIMER` 并在可疑网址提示页与设置页展示；
  「恶意网址」统一改为「**可疑网址**」，「安全连接（HTTPS，已加密）」
  改为「**HTTPS 加密连接**」——HTTPS 只代表传输层加密与证书校验通过，
  不代表网站本身可信；提示页标题与状态文案同步修正。
  注意：**没有删除任何既有规则**，只是把语义说清楚。
* **QtWebEngine 弹窗判定改用用户手势时间窗**：`hasFocus()` /
  `isActiveWindow()` 无法代表"用户刚刚点了东西"，现改为记录真实
  鼠标按下 / 按键 / 滚轮 / 触摸时间戳，只有 1.5 秒内的输入才视为用户触发，
  既放行用户点击的 `target="_blank"`，又能拦掉页面自行弹出的脚本窗口。
* **降低 AdBlock 注入脚本的性能开销**：MutationObserver 回调改为
  **脏标记 + `requestAnimationFrame` 批处理**，同一帧内的多次 DOM 变更只处理一次；
  只有样式元素缺失或内容真正变化时才写 DOM（原先每次 mutation 都会重算 CSS）。
  动态插入的广告、SPA / React / Vue 页面行为保持不变。
* **异常不再静默吞掉**：新增统一日志模块（默认不输出，
  `LITE_BROWSER_LOG=1` 写入数据目录的 `litebrowser.log`）；
  将 101 处 `except ...: pass` 规范化为带说明的 `log.debug`，
  关键路径（WebView2 初始化、Cookie、下载、PDF、Ruffle、CDP、文件操作、安全检查）
  失败时可在日志中看到原因。
* **加密能力缺失时不再静默降级**：`cryptography` 不可用时弹出对话框，
  明确说明"本次运行书签 / 历史 / 下载记录只能以明文保存"，
  由用户选择「继续使用明文」或「退出」。

### 架构改进（P2）

* 新增 `EngineCapabilities` 能力描述（`ruffle` / `proprietary_codecs` / `mhtml` /
  `pdf` / `cookie_management` / `certificate_management` / `suspend` 等），
  界面改为**按能力判断**而不是到处比较 `engine_id`，便于以后接入第三种内核。
* 新增 `EngineState` 状态机（created / initializing / ready / failed / closing / closed），
  不再仅靠"超时 + 轮询"猜测内核是否就绪。
* 新增 `TaskBridge`：把 .NET `Task` 的**轮询 / 完成 / 失败 / 超时 / 清理**
  收敛到一处，避免各调用点重复 `QTimer` + `IsCompleted` + `Result` 逻辑。
* `preload_links`（DNS 预解析）在设置与帮助中补充**隐私说明**：
  开启后会提前向页面内链接的域名发起 DNS 查询或连接；该选项**默认仍为关闭**。
* `browser.py` 的拆分（Tab / Security / Download 控制器）**本版未执行**：
  该文件是 1700+ 行的界面主类，一次性拆分回归风险过高，
  建议在后续版本中按控制器逐步提取，每步都跑一遍现有测试后再继续。

### 修复

* 地址栏输入 `localhost:8000`、`lite:video-check` 等不再被误当作搜索词。
* 下载成功后进度不再停留在中途百分比（已完成的下载一定显示 100%）。
* 解密失败统一抛出 `VaultError`（原先会漏出底层加密库的 `InvalidTag`），
  并补充了密文长度不足的判断。

### 测试与 CI（P4 / P5）

* 新增 `tests/` 测试体系（**104 个用例**，仅依赖标准库 `unittest`）：
  * `test_safefetch.py` —— SSRF 防护：地址类别、scheme、跳转链、跳转次数上限、
    跳转到 `file:` / loopback、体积上限、HTML 响应拒绝；
  * `test_ruffle.py` —— 会话 token（随机性、伪造、撤销、过期、数量上限）、
    代理地址往返、`fetch_swf` 的安全边界；
  * `test_netsec.py` —— 正常站点误报统计与可疑 URL 漏报统计、文案不含"恶意"断言；
  * `test_adblock.py` —— 规则存储（域名归一、通配、持久化、损坏文件容错）、
    注入脚本的批处理与动态内容支持；
  * `test_crypto.py` —— 加解密往返、错误密钥、篡改与截断密文、原子写入、
    缺失主密钥、旧明文迁移、口令模式锁定/解锁、加密库缺失时的显式降级；
  * `test_data.py` —— 历史记录（去重计数、内部协议不记录、搜索、日期分组、保留期）、
    下载管理（首次询问目录、进度与完成信号、失败不提示）、配置默认值与持久化、
    地址栏输入归一化。
  运行方式：`python -m unittest discover -s tests -t .`
* 新增 GitHub Actions（`.github/workflows/tests.yml`）：
  在 **windows-latest + Python 3.13** 上安装依赖、执行 `ruff check` 与 `pytest`，
  并在 Pull Request 与 main 分支推送时触发。
* 新增 `ruff.toml`：只启用语法错误 / 未定义名等硬性规则
  （`E9` / `F63` / `F7` / `F82`），不做与安全无关的风格改造。

### 关于本版发现的其他问题

按清单要求，与本次修复无关的重大问题**未顺手改动**，仅在此记录：

* `netsec` 对局域网 IP（`192.168.x.x`）直连不提示——这是**有意设计**，
  避免误报路由器 / NAS 等设备，已在测试中固化为预期行为；
* `browser.py` 体量偏大（1700+ 行），需要后续分阶段拆分。

---

## 1.6.95

`2026-10-05`

### 新增

* **内置 Flash 运行时（Ruffle 0.6.0）**。
  > 勘误（v1.7.8）：原文写的是「Flash 小游戏网站可以正常游玩」，经复核该表述不准确。实际情况是：Ruffle 只能提供一定程度的 Flash 内容兼容能力，Flash 游戏仅有极小概率能正常运行，本功能不保证 Flash 游戏可用。
  * 官方 Flash Player（PPAPI 插件）自 Chromium 88 起被**彻底移除**，已无法集成；
    本项目改用 GitHub 开源项目 [Ruffle](https://github.com/ruffle-rs/ruffle)
    （Rust 编写的 Flash 运行时，编译为 WebAssembly）：**无需插件、没有任何广告**。
  * 自动伪造 Flash 插件条目（`navigator.plugins` / `mimeTypes`），
    老站点不会再提示「请安装 Flash」。
  * 通过虚拟域名向网页供給 Ruffle 资源，并**把页面里的 `.swf` 地址改写为内部代理地址**，
    由程序代取后附带 CORS 头返回——很多 Flash 站点不发跨域头，
    直接抓取会报「被 CORS 策略阻止」。
  * 直接把 `.swf` 地址粘到地址栏、用命令行传入 `.swf`、或双击关联文件，
    都会用内置播放器打开，而不是下载文件。
  * 开关：「设置 → 网络 → Flash 兼容（Ruffle，无广告）」，默认开启。
* **手动标记广告并屏蔽**：按 `Ctrl+Shift+A` 进入点选模式，
  鼠标移动时红框实时高亮当前元素，点一下即记录规则并立即隐藏；
  规则按域名保存，动态插入的广告也会被持续隐藏；
  「工具 → 广告屏蔽规则」可查看、删除、清空规则。
* **拦截网页自动弹窗**：网页脚本在无用户点击的情况下弹出的窗口会被直接拦掉，
  状态栏显示本次拦截数量；用户自己点击打开的新标签页不受影响。

### 变更

* **移除 macOS 界面风格**，界面风格现为 8 种：
  Windows XP / 98 经典 / 7 / 8.1 / 10 / 11 / HarmonyOS / 哈基米。
  旧配置若保存的是该风格，升级后会自动回退到 XP，不会出现空白界面。
* 裁剪内置 Flash 运行时体积：只保留运行实际需要的一份 core 与 wasm，
  从 28 MB 降到 **14.1 MB**。
* 环境自检（「设置 → 内核与环境」与命令行 `--env-report`）
  增加 Flash 兼容检测，报告 Ruffle 版本与体积。
* 帮助系统扩充到 **21 个主题**，新增「Flash 小游戏（无广告）」「广告与弹窗拦截」。

### 修复

* 修复命令行传入或双击打开 `.swf` 时不走内置播放页的问题。
* 修复广告标记的结果回传方式：原先通过内部协议导航会被内核忽略并替换页面，
  现改用消息通道回传。
* 修复本地文件页面（`file://`）的规则域名归一问题。

---

## 1.6.91

`2026-10-05`

### 新增

* **新增 4 套界面风格**（当时共 9 套）：Windows 11（扁平标题栏 + 强调色底边 + 圆角）、
  macOS（左侧红黄绿灯圆点）、HarmonyOS（鸿蒙，白色扁平标题栏 + 强调线）、
  哈基米（暖奶油配色 + 标题栏猫爪印）。
  > 其中 macOS 风格已在 1.6.95 中移除。
* **底边栏显示版本号**：状态栏最右侧常显当前版本，点击即可打开「关于」。
* **WebView2 运行环境自动诊断与一键修复**（「设置 → 内核与环境」）：
  自动检测操作系统与位数、WebView2 运行时（读注册表，含用户级安装）、
  随程序分发的组件文件、pythonnet 互操作组件、.NET 运行时、用户数据目录可写性，
  逐项给出「正常 / 注意 / 异常」与处理建议；
  缺少运行时可**从官方渠道下载引导安装器并安装**（约 1.8 MB，签名有效），
  并支持一键复制 / 保存诊断报告。
* **深色 / 浅色选择会被记住**：新增「查看 → 深色模式」（`Ctrl+Shift+D`）快捷切换，
  切换后立即写入配置，下次启动保持上次选择。
* **历史记录搜索高亮**：按标题或网址搜索时，
  命中的关键字以荧光笔底色高亮显示。
* **下载完成气泡提示**：下载完成后右下角弹出气泡，
  显示文件名与保存位置；可点右上角关闭，
  鼠标停留在气泡上时不会消失，无人操作则 5 秒自动关闭，
  点击气泡可直接打开所在文件夹。
* **命令行环境自检**：`lite browser.exe --env-report` 不打开界面，
  直接把检测报告写到数据目录，适合网页完全打不开、进不了设置界面时使用。

### 变更

* 帮助系统扩充到 19 个主题（当时新增「内核与环境诊断」）。

### 修复

* **修复设置页在浅色环境下「黑底 + 深灰字」看不清的问题（根因修复）**：
  当系统处于深色模式时，Qt 的默认调色板本身就是深色的，
  凡是样式表没有显式配色的控件（设置页滚动区、分组框、提示框等）都会被画成深色底，
  浅色主题下就变成黑底深灰字。现改为用**当前主题的调色板覆盖 Qt 默认调色板**
  （Window / Base / Text / Button / Highlight 等角色全部覆盖），
  所有控件底色都会跟随主题；同时加深了浅色主题的次要文字颜色。
* 修复标题栏按钮被布局撑开的问题（`setFixedSize()` 不会把尺寸策略设为 Fixed）。
* 修复下载提示与主题切换逻辑中缺少模块引用导致的异常。
* 修复外观设置页「五种界面风格」等写死的文案，改为从程序动态生成。

---

## 1.6.5

`2026-10-05`

### 新增

* **视频播放自检**（「帮助 → 视频播放自检」）：显示当前渲染引擎、内核版本、
  User-Agent、H.264 / AAC / H.265 / AV1 支持情况、MediaSource 与加密媒体支持，
  并播放一段测试视频；若不支持 H.264 会直接给出切换内核的步骤。
* 帮助系统新增「视频播放」章节，说明常见原因与处理方式。

### 修复

* **修复后台标签页挂起打断视频/直播播放的问题**：
  挂起前会检查页面是否正在播放音视频，正在播放的标签页会自动跳过挂起。

### 变更

* 仅在关闭「加载网页图片」时才启用 DevTools 网络域拦截，
  正常浏览时不再做任何网络干预，避免影响视频分片等流式加载。

---

## 1.6.1

`2026-10-05`

### 新增

* **帮助系统**（`F1`）：逐项解释各功能的作用与用法；
  快捷键、界面风格、渲染引擎、UA 预设等内容**从程序读取**，随功能更新自动同步。
* **桌面 / 开始菜单快捷方式**：一键生成，便携版也可使用。
* 启动画面：进程启动约 0.2 秒即可看到界面，
  并保持显示到渲染引擎就绪，不再出现「空白标签页、以为卡住」的情况。

### 变更

* **启动速度大幅优化**：
  * 改用系统自带的托管运行时承载 WebView2，打包后运行时初始化
    从约 6.4 秒降到约 0.5 秒，**首页打开时间从约 9 秒降到约 2.7 秒**；
  * 样式表改为界面构造完成后一次性应用（主窗口构造耗时 452 ms → 55 ms）；
  * 状态栏改为单个容器承载，避免重复排版；
  * WebView2 环境启动时预热并与所有标签页共享。
* 首页地址保存与启动时自动补全协议头（此前填写不带协议的地址会打不开）。
* 新增 `LITE_BROWSER_DATA_DIR` 环境变量，可指定数据目录。

### 修复

* 修复设置页面在深色模式下文字与背景对比度过低、可读性差的问题
  （内联硬编码颜色改为主题角色）。

---

## 1.6.0

`2026-10-05`

### 新增

* **性能优化**：后台标签页闲置后自动挂起、切回自动恢复且不丢页面状态；
  隐藏标签页停止渲染；新增 DNS 预解析、平滑滚动、图片开关、磁盘缓存上限等选项；
  「设置 → 性能」实时显示内存、缓存、标签页数与挂起数量，并可一键挂起 / 清理缓存。
* **Cookie 与基础缓存管理**（`Ctrl+Shift+Del`，入口整合在设置与工具菜单）：
  列出全部 Cookie（域名 / 名称 / 路径 / 安全标记 / 过期时间）并支持筛选、
  删除所选、删除全部、删除会话 Cookie；同时提供清除缓存、清除站点数据
  与一键清理全部浏览数据。
* **自定义错误页**：网络错误与 HTTP 4xx/5xx 显示自绘错误页，
  页面里的**猫会追着鼠标指针跑**，走路留下脚印、靠近时跳一下；
  同时显示状态码、中文说明与网址，并提供重新加载 / 返回上一页 / 回到主页。
* **HTTPS 证书校验与恶意网址警告**：证书异常时弹出详情对话框由用户决定，
  可开启严格模式直接拒绝；地址栏左侧新增连接安全性指示；
  新增恶意网址本地判定引擎（黑白名单 + 启发式规则），命中后显示红色警告页。
* **网页保存与打印**：支持另存为 **MHTML 单文件** / 完整网页 / 仅 HTML，
  支持**打印**与**导出 PDF**。
* **界面自定义**：新增 Windows 98 / 7 / 8.1 / 10 四套界面风格（与 XP 共五套），
  支持**深色 / 浅色**模式与**自定义边框颜色**，切换立即生效、无需重启；
  设置页改为可滚动布局。
* **User-Agent 可修改**：内置十余种预设（Windows Chrome/Edge/Firefox、macOS Safari、
  Linux、Android、iPhone/iPad、微信等），也可完全自定义并实时预览。

---

## 1.1.0086（分发版）

`2026-10-02`

### 新增

* **Windows 安装包**：单文件安装程序，带安装向导、快捷方式、
  控制面板卸载项与独立卸载程序；支持 `/S` 静默安装与 `/DIR=` 指定目录；
  同时提供免安装便携版压缩包。

---

## 1.1.0086

`2026-10-02`

### 新增

* **内置下载模块**：统一下载目录与进度管理，
  首次下载由用户设定保存目录并记住，之后默认使用该目录，
  也可勾选「每次下载都询问」；支持进度 / 大小 / 状态显示、
  打开文件与所在文件夹、取消、删除、清除已完成，下载记录加密保存。
* **历史记录模块**：按日期分组展示，**每条记录标注打开的日期（含星期）与时间**，
  同一地址自动合并并统计访问次数；支持搜索、双击打开、删除、
  按时间范围清除、清空全部；可在设置中关闭记录或设定保留天数。
* **无痕浏览模式**：工具栏按钮 / `Ctrl+Shift+N` / 设置三处开关；
  开启后不写入历史，Cookie 与缓存仅存内存，状态栏显示红色标识。
* **数据加密保护**：书签、历史、下载记录改为 **AES-256-GCM** 加密存储，
  主密钥由系统凭据保护机制（DPAPI）保护，并支持设置口令（scrypt 派生）；
  附带解密 / 明文导出工具，旧版明文数据自动迁移。
* 设置新增「隐私与安全」页，常规页新增下载目录设置；新增「工具」菜单。

---

## 更早的版本

* **1.1.0**：新增 Edge WebView2 渲染引擎，解决 QtWebEngine 不含 H.264/AAC
  导致视频网站提示「不支持 HTML5 播放器」的问题；
  引入引擎抽象层，设置中可选择渲染引擎，新增开发者工具。
* **1.0.1**：修复搜索结果点击无法打开（`target="_blank"` 链接处理）；
  新增命令行网址参数。

---

## 附：几个技术决策说明

* **为什么是双内核**：系统自带的 Edge WebView2 含 H.264 / AAC 等专有编解码器，
  可正常播放视频；QtWebEngine 作为回退方案。
* **为什么不集成官方 Flash**：Flash Player 已于 2020 年底停止支持，
  Chromium 自 88 版起彻底移除了 Flash 插件接口，
  因此改用开源的 Ruffle（WebAssembly）在现代内核中运行 Flash 内容。
* **为什么优先使用系统自带的 .NET Framework 承载 WebView2**：
  它是 Windows 自带组件，且打包后加载速度明显更快
  （实测比另一运行时快约 6 秒），另一运行时保留为回退。
* **数据安全**：书签、历史、下载记录等全部加密存储，
  同时提供明文导出工具，避免数据被锁定在专有格式中。
