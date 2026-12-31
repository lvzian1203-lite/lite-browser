"""手工维护的界面翻译（与自动生成的 catalog_en 分离，避免被重新生成覆盖）。

放这里的内容有两类：

1. 内置页面（错误页 / 可疑网址提示页）里的整句文案 —— 它们是长 HTML 模板的一部分，
   不适合整体自动包装，由 ``i18n.tr_html`` 做短语替换；
2. 主题名称等少量固定文案。
"""

from __future__ import annotations

EXTRA: dict[str, str] = {
    # ---- 错误页（猫追鼠标）----
    "重新加载": "Reload",
    "返回上一页": "Go back",
    "回到主页": "Home page",
    "动一动鼠标，让小猫帮你把页面追回来 🐾":
        "Move the mouse — the cat will chase the page back for you 🐾",
    "该页面打不开": "This page can't be opened",
    # ---- 可疑网址提示页 ----
    "已暂停打开该网址。请确认您信任该网站后再继续。":
        "Opening this URL is paused. Continue only if you trust this website.",
    "我了解风险，继续访问": "I understand the risk — continue",
    "提示：可在「设置 → 隐私与安全 → 可疑网址拦截」中管理黑名单与规则。":
        "Tip: manage the block list and rules in "
        "Settings → Privacy and security → Suspicious URL blocking.",
    "该网址命中本地可疑规则": "This URL matched a local suspicious-URL rule",
    # ---- 主题名称 ----
    "Windows 98 / 2000 经典": "Windows 98 / 2000 Classic",
    "Windows 7 (Aero)": "Windows 7 (Aero)",
    "HarmonyOS（鸿蒙）": "HarmonyOS",
    "哈基米（猫猫）": "Hakimi (Cat)",
    # ---- 默认书签标题 ----
    "必应搜索": "Bing Search",
    "百度": "Baidu",
    # ---- 内核名称（帮助表格与设置页）----
    "Edge WebView2（Chromium，含 H.264/AAC）": "Edge WebView2 (Chromium, with H.264/AAC)",
    "QtWebEngine（Chromium，仅开源编解码器）": "QtWebEngine (Chromium, open codecs only)",
    "自动选择": "Automatic",
    # ---- 帮助正文里「标签 + 动态值」混排的片段 ----
    '一款用 Python 编写的轻量浏览器，界面为仿 Windows 经典风格，作者': 'A lightweight browser written in Python with a classic Windows look. Author',
    '。': '.',
    ' 种 UI 风格': ' UI styles',
    '：「设置 → 外观 → 界面风格」，': ': "Settings → Appearance → UI style",',
    '切换立即生效，无需重启。': 'Changes take effect immediately; no restart needed.',
    '程序内置两种 Chromium 内核，启动时自动选择，也可在': 'Two Chromium engines are bundled; the browser picks one automatically at startup, or you can force one in',
    '「设置 → 外观 → 渲染引擎」强制指定（切换后需重启程序）。': '"Settings → Appearance → Rendering engine" (restart required after switching).',
    '（Ruffle 0.6.0，Rust 编写的 Flash 运行时，编译成 WebAssembly），': '(Ruffle 0.6.0, a Flash runtime written in Rust and compiled to WebAssembly),',
    '名称：': 'Name: ',
    '版本：': 'Version: ',
    '作者：': 'Author: ',
    '版权：': 'License: ',

    # ---- 「关于」信息块（含界面风格，随主题与语言变化）----
    '渲染引擎：{0}\n内核版本：{1}\n视频解码：{2}\n界面风格：{3}\n{4}':
        'Rendering engine: {0}\nEngine version: {1}\nVideo decoding: {2}\nUI style: {3}\n{4}',

    # ---- 油猴脚本（v1.7.5）----
    '油猴脚本（用户脚本）':
        'User scripts (Tampermonkey)',
    '安装用户脚本？':
        'Install this user script?',
    '来自 {0} 的脚本希望安装到本浏览器：':
        'A script named {0} wants to be installed into this browser:',
    '命名空间：':
        'Namespace: ',
    '说明：':
        'Description: ',
    '生效范围：':
        'Applies to: ',
    '运行时机：':
        'Run at: ',
    '申请权限：':
        'Requests permissions: ',
    '依赖脚本：':
        'Dependencies: ',
    '未注明':
        'not specified',
    '无（仅操作页面）':
        'none (page only)',
    '无':
        'none',
    '提示：用户脚本可以读取和修改你打开的网页内容，也能代表你发起跨域请求。\n请只安装你信任来源的脚本；不确定的话可以先取消。':
        'Note: a user script can read and modify the pages you open, and can make cross-origin requests on your behalf.\nOnly install scripts you trust; if unsure, click Cancel.',
    '安装此脚本(I)':
        'Install this script(I)',
    '用户脚本（userscript，俗称油猴脚本）是一小段 JS，可以在指定网站上自动做点什么，\n例如去掉广告位、给页面加装功能。本程序兼容 Greasemonkey / Tampermonkey 的元数据格式。\n程序不预装任何脚本，安不安装完全由你决定。':
        'A user script (userscript) is a small piece of JavaScript that runs on the sites you choose — for example to remove ad slots or add features to a page.\nThis browser reads the Greasemonkey / Tampermonkey metadata format.\nNothing is preinstalled: whether to install anything is entirely up to you.',
    '版本':
        'Version',
    '生效范围':
        'Applies to',
    '已启用':
        'Enabled',
    '已停用':
        'Disabled',
    '出错':
        'Error',
    '从文件安装(I)...':
        'Install from file(I)...',
    '从网址安装(U)...':
        'Install from URL(U)...',
    '从网址安装':
        'Install from URL',
    '启用/停用(A)':
        'Enable / disable(A)',
    '删除(D)':
        'Delete(D)',
    '删除脚本':
        'Delete script',
    '打开脚本目录(O)':
        'Open script folder(O)',
    '获取脚本：打开油猴官网':
        'Get scripts: open the Tampermonkey site',
    '浏览 Greasy Fork':
        'Browse Greasy Fork',
    '已安装 {0} 个脚本；双击可启用/停用。':
        '{0} script(s) installed; double-click one to enable or disable it.',
    '还没有安装任何脚本。可以点「获取脚本：打开油猴官网」去找，或用「从文件安装」导入本地的 .user.js。':
        'No scripts installed yet. Click "Get scripts: open the Tampermonkey site" to find some, or use "Install from file" to import a local .user.js.',
    '{0}\n版本：{1}\n命名空间：{2}\n说明：{3}\n生效范围：{4}':
        '{0}\nVersion: {1}\nNamespace: {2}\nDescription: {3}\nApplies to: {4}',
    '选择用户脚本':
        'Choose a user script',
    '用户脚本 (*.user.js);;JavaScript (*.js);;所有文件 (*)':
        'User scripts (*.user.js);;JavaScript (*.js);;All files (*)',
    '安装失败':
        'Installation failed',
    '已安装':
        'Installed',
    '已安装并启用：{0}':
        'Installed and enabled: {0}',
    '粘贴 .user.js 的地址（例如 Greasy Fork 上的安装链接）：':
        'Paste the URL of a .user.js file (for example an install link from Greasy Fork):',
    '确定要删除「{0}」及其保存的数据吗？':
        'Delete "{0}" and the data it saved?',
    '油猴脚本管理(U)...':
        'User scripts(U)...',
    '管理用户脚本（油猴脚本），安装前会先征求你的同意':
        'Manage user scripts; you are asked before anything is installed',
    '获取油猴脚本（官网）':
        'Get user scripts (official site)',
    '当前启动方式没有启用油猴脚本支持。':
        'User scripts are not enabled in the current launch mode.',
    '无法读取用户脚本':
        'Cannot read the user script',
    '已取消安装用户脚本':
        'User script installation cancelled',
    '已在桌面创建快捷方式：\n':
        'Desktop shortcut created:\n',
    '已在开始菜单创建快捷方式：\n':
        'Start menu shortcut created:\n',
    '\n当前内核：{0}':
        '\nCurrent engine: {0}',
    '传输加密：TLS 加密，证书校验由内核完成（仅代表传输层安全）\n':
        'Transport: TLS, certificate checks are done by the engine (transport security only)\n',
    '传输加密：无（内容可能在传输过程中被窃取或篡改）\n':
        'Transport: none (content can be read or altered in transit)\n',
    '没有找到 ==UserScript== 元数据块，不是有效的用户脚本':
        'No ==UserScript== metadata block found — this is not a valid user script',
    '（未指定 @match/@include，不会运行）':
        '(no @match/@include given, so it never runs)',

    '\n系统支持：': '\nSystem support: ',
    '系统兼容性提示': 'System compatibility notice',
    '仍然继续': 'Continue anyway',
    '退出': 'Exit',
    '\n当前内核：{0}\n': '\nCurrent engine: {0}\n',
    '\n报告已保存：{0}\n': '\nReport saved: {0}\n',
    # ---- v1.7.9 安全更新 ----
    '更新清单未通过发布者签名验证，已禁止下载；可打开发布页手动核对。':
        'The update manifest did not pass the publisher signature check; download is disabled. You can open the release page and verify it manually.',
    '校验值：发布说明里没有提供，已禁止下载':
        'Checksum: not provided in the release notes; download is disabled',
    '校验值：已通过发布者签名验证（{0}…）':
        'Checksum: verified with the publisher signature ({0}…)',
    '校验值：清单未通过发布者签名验证（可能被篡改），已禁止下载':
        'Checksum: the manifest failed the publisher signature check (it may have been tampered with); download is disabled',
    '下载失败：HTTP {0}':
        'Download failed: HTTP {0}',
    '未通过签名验证，已拒绝运行：{0}':
        'Signature verification failed; refusing to run: {0}',
    '文件不存在':
        'File does not exist',
    '签发者不匹配：{0}':
        'Publisher mismatch: {0}',
    '签名无效（{0}）':
        'Invalid signature ({0})',
    '签名验证仅支持 Windows':
        'Signature verification is only available on Windows',
    '签名验证失败：{0}':
        'Signature verification failed: {0}',
    '签名验证超时':
        'Signature verification timed out',

    '无法读取签名者':
        'cannot read signer',
    # ---- 其它固定文案 ----
    "中文（简体）": "Chinese (Simplified)",
    "界面语言已切换为 {0}。\n菜单与对话框将在重新启动程序后全部生效。":
        "The interface language is now {0}.\n"
        "Menus and dialogs will fully switch after you restart the browser.",
    "切换到 English 后，菜单、对话框与提示都会变成英文":
        "Switch to English for menus, dialogs and messages",
    "界面语言(L)：": "Language (L): ",
}
