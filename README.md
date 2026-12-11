简体中文 · [English](README.en.md)

# Slate 极简（community.slate）

冷灰配色、直角控件的极简深色主题。灵感来自 Zed 编辑器；非官方项目，与 Zed Industries 无关，不包含 Zed 的任何代码、图标或字体资源。

## 已实现

- 冷灰配色与蓝色强调。
- 主题控件直角（`corner_radius: 0`）。
- 弱化但仍可见的分隔线（宿主护栏要求分隔线可见）。
- 系统 UI 字体 + IBM Plex Mono（Iris 内置）。
- 不覆盖图标。
- 建议使用宿主的「悬浮沉浸」布局：「界面样式」为「跟随主题」时，加载媒体并收起侧栏后，指针离开控件区域、闲置一段时间，顶栏和底栏会自动隐藏；空态或侧栏展开时顶栏仍会显示。

## 待宿主支持

永久隐藏顶部标题栏、只在底部区域唤出底栏、侧栏承接设置等应用入口、去掉布局分隔线，跟踪 [Iris #141](https://github.com/Alpenl/iris/issues/141)。当前版本不提供这些能力。

macOS 系统窗口外轮廓的圆角由系统管理，主题无法改为直角。

## 安装与选用

从本仓库 Releases 下载 `community.slate.irisplugin` 或带版本号的安装包。

Iris → 设置 → 插件 → 手动安装 →「本地安装包…」选择 `.irisplugin`，或「GitHub 仓库…」填入本仓库地址；确认权限审核（`ui_theme`）。

权限审核框里的「包摘要 (SHA-256)」由 Iris 按包内文件计算，和 Releases 页列出的文件 SHA-256 不是同一个值；每个版本的发布说明会写出审核框应显示的值。

设置 → 外观 → 主题与字体 中选择「Slate 极简」；「界面样式」保持「跟随主题」才会采用悬浮沉浸布局。

## 兼容性

- Protocol 2 / ABI 2。
- 清单字段需要 Iris v0.0.12+（按源码推断）。
- macOS：2026-12-06 在 Iris main `acc2737`（v0.0.13 之后）的调试构建上实机验证：安装、选用、悬浮布局的自动隐藏与唤醒、Tab 侧栏、窄窗、1.35 倍界面缩放、全屏往返、重启后保持、「恢复默认外观」。
- Windows：2026-12-11 在 Iris `v0.0.29`（`5a7951d`，Windows x64 / 175% DPI）上经 `scripts/plugin-ui-harness.py` 实机验证：`slate-minimal` 主题激活、165/165 组合矩阵扫描（0 对比度/重叠错误）、新两页侧栏下 `row_height: 24` 对齐及「恢复默认外观」。

## 本地打包

使用 Python 3.10+：

```bash
python3 -B package.py --versioned-copy
python3 -B -m unittest discover -s tests -v
```

产物在 `dist/`，包含两个字节相同的 `.irisplugin` 包和 `SHA256SUMS`。

## 许可证

MIT OR Apache-2.0。
