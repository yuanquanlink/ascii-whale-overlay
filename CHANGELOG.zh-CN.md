# 更新日志

本文件记录本仓库的主要变更。

## [未发布]

### 文档

- 按同一结构重写英文和中文 README：标题与一句话定位、语言切换、页内导航、真实效果图、功能、安装与回滚、已知限制、许可与上游来源说明。
- 去掉中文 README 里的作者本机路径。公开验证材料改为仓库内的 `assets/final-whale.png` 和 `assets/plugin-page-whales.png`。
- 补上应用 `patch-ascii-whales.py` 的安装步骤，并写明每台机器都要改脚本里的路径常量。
- 保留上游说明：动画引擎快照没有独立 LICENSE 文件；仅限本机个人使用；不要二次分发这些素材，也不要把它们做成展示页素材。

## [3.0.0] - 2026-12-22

### 变更

- 恢复前景中清晰的深蓝 ASCII 鲸鱼。撤回更早发灰试验稿里的全局模糊、半透明面板罩和主题 token 覆盖。
- 新增带羽化的局部避让蒙版。空白处鲸鱼保持完整强度，只在真实文字字形、小 SVG 图标和小型控件背后降到约 14% 不透明度。
- 数量保持 3 条，大小 `1.12`，速度 `0.55`。

### 验证

- 公开发布两张 DSH 实机截图：`assets/final-whale.png`、`assets/plugin-page-whales.png`。

[未发布]: https://github.com/yuanquanlink/ascii-whale-overlay/compare/v3.0.0...HEAD
[3.0.0]: https://github.com/yuanquanlink/ascii-whale-overlay/releases/tag/v3.0.0
