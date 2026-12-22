# DSH ASCII 鲸鱼氛围层 — 第三版：恢复锐利质感 + 局部文字避让

## 本轮结论

按你的决定执行了“精细修复”，没有重做整体方案：

1. **恢复上一版鲸鱼的锐利质感**：撤销全局 blur、撤销面板透明度/白化覆盖、恢复前景合成方式与深蓝色对比；
2. **只新增局部避让**：鲸鱼保持完整强度游过整个界面，只在真实文字字形、图标、按钮/输入控件位置，
   用带羽化的局部 Alpha 蒙版把鲸鱼擦淡到原强度的 ~14%；
3. 尺寸、数量、速度保持上一轮不变（`size 1.12`、3 条、`speed 0.55`）。

## 一、恢复了什么（对照上一轮差异）

| 项 | 上一轮（发灰版） | 本轮（恢复） |
| --- | --- | --- |
| 画布位置 | 主背景层 `z-index:0` + UI 半透明 | **前景层 `z-index:2147483000`**，鲸鱼直接可见 |
| 画布效果 | `filter:blur(2px)` + 面板 alpha | **无 blur**；恢复 `mix-blend-mode:multiply` + `brightness(.72) contrast(1.28) saturate(1.15)` |
| UI 面板 | token 覆盖成半透明白，整体偏蓝发灰 | **全部移除**，恢复 DSH 原始浅色面板 |
| 主题 token | `--dsw-alias-bg-*` / `--dsw-specific-*` 被覆盖 | 不再改任何主题 token |
| 尺寸/数量/速度 | — | 保持不变（不改） |

因此鲸鱼重新是：**清晰、锐利、深蓝色、字符网格完整、无模糊边缘**。

## 二、新增的局部避让（唯一新功能）

实现方式（Canvas 2D + 离屏蒙版，不逐帧扫 DOM）：

1. **保护区域收集**（只在布局变化时执行）：
   - `TreeWalker` 遍历文本节点，用 `Range.getClientRects()` 取**真实字形矩形**（不是整块面板）；
   - 所有 `svg` 图标矩形（面积上限 9000 px²）；
   - 小型交互控件矩形：`button / [role=button] / [role=switch] / [role=checkbox] / [role=tab] /
     [role=menuitem] / input / textarea / select / a[href] / [contenteditable]`，
     面积上限 24000 px²（避免整行大按钮被整块挖空）。
2. **蒙版生成**：在离屏 canvas 上把这些矩形填白，`ctx.filter = blur(7px)` 羽化边缘，避免矩形硬边；
3. **应用**：每帧鲸鱼画完（`drawSharks` 之后）用 `destination-out` + `globalAlpha 0.86`
   把蒙版盖到主 canvas 上 —— 文字/图标处鲸鱼只剩约 14% 不透明度，其它地方保持 100%；
4. **触发更新**：`resize`、`scroll`（停止 320ms 后）、`MutationObserver`（停止 1200ms 后）才重建蒙版，
   动画帧内只做一次全屏 `drawImage`，不扫描 DOM；
5. 保护范围是**局部**的：侧边栏、对话区、状态栏本身不会被整体遮白；鲸鱼继续穿过整个软件界面。

参数（在 `D:\dsh\tools\patch-ascii-whales.py` 顶部可调）：
- `PROTECT.strength = 0.86` → 文字处剩余 14%（需求 10%–20%）；
- 羽化 `blur(7px)`；
- 文字/图标/控件选择器与面积阈值。

## 三、验证材料

- **15 秒实机录屏**：`D:\dsh\rec\ascii-whales-15s.mp4`（2560×1600，10 fps；录制时正好切到了设置面板，属真实使用）
- **参考视频 00:39 对照**：`D:\dsh\shots\compare-final.png`
- **聊天区鲸鱼穿过文字的真实帧**：`D:\dsh\shots\pre-record.png`、`D:\dsh\shots\win2.png`
- **局部蒙版放大检查（文字清晰、鲸鱼在字间保留）**：`D:\dsh\shots\mask-zoom2.png`
- **侧边栏/插件页**：`D:\dsh\shots\crisp2-plugins.png`
- **设置面板**：录屏中后段（设置弹窗打开时，鲸鱼仍在弹窗外围正常游动）

## 四、取舍与已知限制

- 为了让文字永远清晰，文字/图标处鲸鱼会被局部擦淡到 14%，这是**局部的**，不会让整条鲸鱼变浅；
- 蒙版在布局变化后重建：快速滚动或弹窗动画期间可能有最多 ~300ms 的旧蒙版延迟，
  之后自动追上；若需要更即时可把 scroll debounce 降到 120ms；
- 全屏 canvas + 每帧一次蒙版合成，实测约 1 个 CPU 核心（24 核 ~4.5%）；后台标签页暂停。

## 五、回滚与调参

- 恢复锐利/避让强度：改 `patch-ascii-whales.py` 后重跑：
  - 更清晰 = 降低 `strength`（如 0.80，剩 20%）或减小羽化；
  - 更保护文字 = 提高 `strength`（如 0.90，剩 10%）。
- 还原原始插件：`copy D:\dsh\patches\ascii-whales-client.orig.js` 覆盖
  `node_modules/dsh-ascii-whales/lib/client.js`；
- 停用/卸载：设置 → 插件里的 `dsh-ascii-whales`；
- 主题仍为浅色（profile `ui-theme` 补丁，备份 `.bak-whales`），如要回深色自行切换即可。

## 六、许可

`dsh-ascii-whales` 集成部分 MIT；动画引擎 vendor 自 `stackedlol/ascii-sharks`，上游快照无独立
LICENSE，**仅本机个人使用，不要二次分发**。
