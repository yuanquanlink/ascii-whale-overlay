<div align="center">

# DSH ASCII 鲸鱼氛围层

**在 DeepSeek Harness 界面上保留锐利的深蓝 ASCII 鲸鱼，只在真实文字背后局部减淡，阅读不受影响。**

[English](README.md) · [简体中文](README.zh-CN.md)

[![Release](https://img.shields.io/github/v/release/yuanquanlink/ascii-whale-overlay?style=for-the-badge&color=2563eb)](https://github.com/yuanquanlink/ascii-whale-overlay/releases/tag/v3.0.0)
[![Stars](https://img.shields.io/github/stars/yuanquanlink/ascii-whale-overlay?style=for-the-badge&color=f59e0b)](https://github.com/yuanquanlink/ascii-whale-overlay/stargazers)
[![License: MIT](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3-3776ab?style=for-the-badge&logo=python&logoColor=white)](patch-ascii-whales.py)

[效果预览](#preview) · [功能](#features) · [工作原理](#how-it-works) · [安装](#install) · [调参](#tuning) · [回滚](#rollback) · [已知限制](#limitations) · [开发历程](#history) · [许可](#license) · [更新日志](CHANGELOG.zh-CN.md)

</div>

本仓库是给已安装的 [`dsh-ascii-whales`](https://github.com/Chael-Chael/dsh-ascii-whales) 插件打的**本机补丁**。`patch-ascii-whales.py` 会改写该插件的 `lib/client.js`：鲸鱼继续以完整强度游过前景，同时用带羽化的 Canvas 2D 蒙版，只在真实字形、图标和小型控件处降低不透明度。

当前版本：**v3.0.0**。版本记录见 [CHANGELOG.zh-CN.md](CHANGELOG.zh-CN.md)。

---

<a id="preview"></a>
## 效果预览

下面两张都是 DSH 桌面端的真实运行截图，文件已放在本仓库的 `assets/` 目录。

![深色对话页：深蓝 ASCII 鲸鱼游过会话区域，正文仍然可读](assets/final-whale.png)

*深色主题、对话视图。空白处鲸鱼保持完整字符网格；鲸身穿过消息时，文字仍然可读。*

![浅色插件页：三条 ASCII 鲸鱼游过插件列表](assets/plugin-page-whales.png)

*浅色主题、插件页。三条鲸鱼穿过侧边栏和插件列表。面板保持不透明，ASCII 网格保持锐利。*

作者本机还做过这些核对：15 秒桌面录屏、聊天区静帧、蒙版放大检查、设置面板打开时的游动。这些额外材料留在作者电脑上；公开仓库只提供上面两张图。

---

<a id="features"></a>
## 功能

- **前景锐利鲸鱼。** 画布位于界面上方（`z-index: 2147483000`），使用 `mix-blend-mode: multiply` 和更深的蓝色（`#17316f`）。面板和主题 token 保持 DSH 原样。
- **局部文字避让。** 空白处鲸鱼保持 100% 强度。真实文字字形、小 SVG 图标和小型控件背后，不透明度降到约 **14%**。
- **按布局重建蒙版。** 在 `resize`、滚动停止 320 ms 后、DOM 变更停止 1200 ms 后重建。动画帧只合成已经算好的蒙版。
- **数量、尺寸、速度与上一轮相同。** 3 条、`size 1.12`、`speed 0.55`。
- **可以撤回。** 用备份覆盖 `client.js`，或在 设置 → 插件 里关闭 `dsh-ascii-whales`。

| 设置 | v3 默认值 |
| --- | --- |
| 数量 / 大小 / 速度 | `3` 条 · `size 1.12` · `speed 0.55` |
| 颜色 | `#17316f` |
| 前景混合 | `mix-blend-mode: multiply` |
| 局部避让强度 | `0.86`（文字处剩余约 14%） |
| 羽化 | `blur(7px)` |
| SVG 图标面积上限 | `9000 px²` |
| 小型控件面积上限 | `24000 px²` |

相对更早的发灰试验稿，v3 恢复了这些行为：

| 项 | 发灰试验稿 | v3 |
| --- | --- | --- |
| 画布位置 | 主背景层 `z-index: 0`，UI 半透明 | 前景层，鲸鱼直接可见 |
| 画布效果 | `filter: blur(2px)` 加面板透明 | 画布保持锐利；恢复 multiply 与深蓝对比 |
| UI 面板 | 主题 token 被改成半透明白 | 全部撤回，恢复 DSH 原来的浅色面板 |
| 主题 token | `--dsw-alias-bg-*` / `--dsw-specific-*` 被覆盖 | 主题 token 保持原样 |

---

<a id="how-it-works"></a>
## 工作原理

`patch-ascii-whales.py` 读取插件原始 `client.js` 的备份，按固定字符串做替换，再写回已安装文件。每条替换必须**恰好匹配一次**，否则脚本退出且不写文件。

注入的保护逻辑是一层轻量离屏 Alpha 蒙版：

1. **收集保护区域**（只在布局变化时执行）：
   - 用 `TreeWalker` 遍历文本节点，再用 `Range.getClientRects()` 取真实字形矩形
   - 纳入面积不超过 `9000 px²` 的 `svg` 图标
   - 纳入面积不超过 `24000 px²` 的小型交互控件（`button`、`input`、`a[href]` 等），避免整行大按钮被整块挖空
2. **生成蒙版**：把这些矩形画到离屏 canvas，再用 `blur(7px)` 羽化边缘。
3. **每帧合成一次**：鲸鱼画完后，用 `destination-out` 和 `globalAlpha = 0.86` 盖上蒙版。
4. **保护范围保持局部。** 侧边栏、对话区、状态栏本身不会被整体遮白；鲸鱼继续穿过整个窗口。

补丁还会：

- 把鲸鱼画布从聊天背景层挪到固定前景层
- 让鲸鱼在空白新对话页之外也保持活动
- 把画布挂到 `document.body`
- 恢复深蓝默认值，并清掉早期试验留下的毛玻璃和主题 token 覆盖

---

<a id="install"></a>
## 安装

本补丁仅限**本机个人使用**。应用前请先阅读 [许可](#license)。

### 环境要求

- 已安装 [`dsh-ascii-whales`](https://github.com/Chael-Chael/dsh-ascii-whales) 的 DeepSeek Harness（DSH）
- Python 3
- 对已安装插件文件 `.../dsh-ascii-whales/lib/client.js` 的写权限

请先装好上游插件。桌面版通过客户端插件管理安装。Web profile 可以使用：

```sh
dsh plugin --profile web add dsh-ascii-whales
```

把 `web` 换成你的 profile 名，然后重启该 DSH 实例。

### 应用补丁

1. 克隆本仓库，打开 `patch-ascii-whales.py`。
2. 把文件顶部的两个路径常量改成**你自己电脑**上的路径：
   - `installed`：插件当前正在使用的 `lib/client.js`
   - `orig`：打补丁**之前**备份出来的同一份原始文件
3. 把当前的 `client.js` 复制到你为 `orig` 选定的备份路径。
4. 在仓库根目录运行：

```sh
python patch-ascii-whales.py
```

成功时脚本会打印 `patched` 和输出路径。如果打印 `REPLACEMENT COUNT` 后退出，说明当前安装的插件构建与本补丁要匹配的字符串不一致。请从备份还原，并停止继续打补丁。

5. 重启 DSH，确认鲸鱼清晰、呈深蓝色，并且文字背后仍然可读。

仓库里发布的脚本仍写着作者本机路径。这些路径在其他电脑上不存在，所以第 2 步必须做。

`client.js` 的常见位置（以你的实际安装为准）：

- 桌面 profile：`<用户主目录>/.dsh/profiles/desktop/node_modules/dsh-ascii-whales/lib/client.js`
- Web profile：`<用户主目录>/.dsh/profiles/<profile>/node_modules/dsh-ascii-whales/lib/client.js`

---

<a id="tuning"></a>
## 调参

修改 `patch-ascii-whales.py` 后，对着**原始备份**重新运行（`orig` 必须仍是未打补丁的文件）：

- 文字背后的鲸鱼更清楚：降低 `PROTECT.strength`（例如 `0.80`，剩余约 20%），或减小羽化
- 更保护文字：提高 `PROTECT.strength`（例如 `0.90`，剩余约 10%）
- 滚动后蒙版更快跟上：把滚动防抖从 `320` ms 降到接近 `120` ms

数量、大小、速度写在补丁后的 `defaults` 对象里（`count: 3`、`size: 1.12`、`speed: 0.55`）。

---

<a id="rollback"></a>
## 回滚

1. 用备份文件（`orig`）覆盖已安装的 `lib/client.js`。
2. 重启 DSH。

也可以这样关掉效果：

- 在 **设置 → 插件** 里关闭 `dsh-ascii-whales`
- 用当初安装它的插件管理器卸载

如果更早还单独打过本机主题补丁，请另行恢复主题。本氛围层本身不改主题 token。

---

<a id="limitations"></a>
## 已知限制

- 避让是**局部**的。鲸鱼只在受保护的字形、图标和小型控件背后降到约 14%，其余部分仍保持完整强度。
- 布局变化后，快速滚动或弹窗动画期间，旧蒙版最多可能停留约 **300 ms**，随后会自动追上。
- 全屏 canvas 加每帧一次蒙版合成，作者在 24 核机器上实测约占 **1 个 CPU 核心**（约 4.5%）。后台标签页会暂停动画，这一点跟随上游插件。
- 脚本按编写时所针对的插件构建做精确字符串匹配。之后的 `dsh-ascii-whales` 版本可能导致替换失败。
- 本仓库公开的验证材料是 `assets/` 里的两张截图。额外的本机录屏和放大检查已在上文说明，不随仓库分发。
- 这是对已安装插件文件的补丁，不是单独打包的 DSH 插件。

---

<a id="history"></a>
## 开发历程

这个补丁从 2026-11-07 晚上开始，先后尝试了像素鲸鱼、ASCII 鲸鱼对照参考效果和一次发灰的毛玻璃试验，最后在 11-08 凌晨定稿为第三版：恢复锐利的深蓝鲸鱼，只在真实文字背后局部减淡。2026-12-22 以 v3.0.0 公开发布。

- [逐阶段开发历程](docs/development-history.md)
- [局部文字避让蒙版设计](docs/design/local-text-protection-mask.md)
- [验证记录](docs/verification/verification-notes.md)
- 小部分：[锐利前景渲染的恢复](docs/parts/crisp-foreground-rendering.md) · [对照参考效果的检查方法](docs/parts/reference-comparison-method.md)

---

<a id="license"></a>
## 许可与上游来源

本仓库中的集成说明和补丁脚本按 [MIT 许可证](LICENSE) 发布。

`dsh-ascii-whales` 的动画引擎 vendor 自 [`stackedlol/ascii-sharks`](https://github.com/stackedlol/ascii-sharks)。该插件使用的上游快照**没有独立 LICENSE 文件**。**仅限本机个人使用。不要二次分发动画引擎或其素材，也不要把这些素材做成展示页素材。**

上游插件：[Chael-Chael/dsh-ascii-whales](https://github.com/Chael-Chael/dsh-ascii-whales)。  
动画来源：[stackedlol/ascii-sharks](https://github.com/stackedlol/ascii-sharks)。

另见：[English README](README.md) · [更新日志](CHANGELOG.zh-CN.md)
