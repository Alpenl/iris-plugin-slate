# Slate 极简（community.slate）

冷灰配色、直角控件的极简深色主题。灵感来自 Zed 编辑器；非官方项目，与 Zed Industries 无关，不包含 Zed 的任何代码、图标或字体资源。

## 已实现

- 冷灰配色与蓝色强调。
- 主题控件直角（`corner_radius: 0`）。
- 系统 UI 字体 + IBM Plex Mono（Iris 内置）。
- 不覆盖图标。
- 推荐宿主的「极简」界面样式（`preferred_chrome_style: "minimal"`），底栏高度 34（宿主默认 36）。「界面样式」为「跟随主题」时：
  - 窗口模式下，空态、播放中、侧栏展开都不显示标题栏，macOS 也不显示红绿灯；进出全屏后同样如此。
  - 底栏只在指针移到画面底部时出现，通栏贴边；画面其他位置的鼠标移动不会唤出底栏，指针离开后底栏自动隐藏。
  - 按 Tab 打开侧栏，置顶和设置入口在侧栏底部。每次启动后第一次进入这个样式时，会提示「按 Tab 打开侧栏」。
  - 不画布局分隔线：侧栏与画面之间、侧栏内部、底栏边框都没有线。

上面这组布局由宿主的「极简」界面样式提供（需求见 [Iris #141](https://github.com/Alpenl/iris/issues/141)，实现见 [Alpenl/iris#150](https://github.com/Alpenl/iris/pull/150)），Slate 只声明推荐。没有标题栏时，窗口的移动、关闭、缩放方式以宿主为准，见 #141「窗口操作与兜底」一节。

## 已知限制

- 窗口比例和视频比例不一致时，画面上下（或左右）有黑边。例如 1280×800 的窗口播放 16:9 视频，上下各约 40pt。主题只能改外观，管不了窗口尺寸；让窗口贴合视频需要宿主支持，见 [Alpenl/iris#155](https://github.com/Alpenl/iris/issues/155)。
- 底栏里按钮分组之间的细竖线目前不受「去掉分隔线」控制，见 [Alpenl/iris#154](https://github.com/Alpenl/iris/issues/154)。
- macOS 系统窗口外轮廓的圆角由系统管理，主题无法改为直角。

## 安装与选用

从本仓库 Releases 下载 `community.slate.irisplugin` 或带版本号的安装包。

Iris → 设置 → 插件 → 手动安装 →「本地安装包…」选择 `.irisplugin`，或「GitHub 仓库…」填入本仓库地址；确认权限审核（`ui_theme`）。

权限审核框里的「包摘要 (SHA-256)」由 Iris 按包内文件计算，和 Releases 页列出的文件 SHA-256 不是同一个值；每个版本的发布说明会写出审核框应显示的值。

设置 → 外观 → 主题与字体 中选择「Slate 极简」；「界面样式」保持「跟随主题」才会采用「极简」样式。手动选了其他界面样式时，以手动选择为准。

标题栏隐藏后，先按 Tab 打开侧栏，设置入口在侧栏底部；`⌘,` / `Ctrl+,` 也能直接打开设置。想回到有标题栏的布局，把「界面样式」改成其他样式即可；「恢复默认外观」（`⌘⌥⇧R` / `Ctrl+Alt+Shift+R`）也能退出，但会同时换回默认主题。

## 兼容性

- Protocol 2 / ABI 2。
- 需要包含 [Alpenl/iris#150](https://github.com/Alpenl/iris/pull/150) 的 Iris。更早的 Iris 要么拒绝安装 0.2.0（v0.0.13 及更早不认识 `minimal`，按源码推断），要么能装上但标题栏和底栏照常显示（#150 之前的部分开发构建）。这些版本请继续使用 [v0.1.0](https://github.com/Alpenl/iris-plugin-slate/releases/tag/v0.1.0)。
- macOS：2026-12-06 在 Iris main `6d86ccb`（合并 #150 后）的 release + devtools 构建上实机验证：经权限审核安装、选用、空态与播放中不显示标题栏和红绿灯、画面中部移动不唤出底栏、底部唤出与离开后隐藏、Tab 侧栏与底部入口、`⌘,` 打开设置、640×400 窄窗、1.35 倍界面缩放、全屏往返、重启后保持；手动改界面样式和「恢复默认外观」都能找回标题栏。
- 没有实测：拖动画面移动窗口（脚本只能发合成鼠标事件，拖不动真实窗口）。
- Windows：未验证。

## 本地打包

使用 Python 3.10+：

```bash
python3 -B package.py --versioned-copy
python3 -B -m unittest discover -s tests -v
```

产物在 `dist/`，包含两个字节相同的 `.irisplugin` 包和 `SHA256SUMS`。

## 许可证

MIT OR Apache-2.0。
