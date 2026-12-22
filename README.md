<div align="center">

# DSH ASCII Whale Overlay · ASCII 鲸鱼氛围层

**Sharp, deep-blue ASCII whales swimming across your UI — without hurting readability.**

[![Stars](https://img.shields.io/github/stars/yuanquanlink/ascii-whale-overlay?style=for-the-badge&color=f59e0b)](https://github.com/yuanquanlink/ascii-whale-overlay/stargazers)
[![License: MIT](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)](LICENSE)

![DSH ASCII Whale Overlay Preview](assets/final-whale.png)

</div>

> **No global blur. No panel opacity hacks. No theme token overrides.**
> Just razor-sharp ASCII whales swimming across the foreground, gently masked to ~14% opacity *only* behind real text glyphs, icons, and interactive controls.

## Why It Looks Clean (The Trick)

Instead of blurring the whole screen or washing out the UI, `patch-ascii-whales.py` uses a lightweight **Canvas 2D offscreen alpha mask**:

1. **Collect real protected glyphs** (only when layout changes — never per frame):
   - Walks text nodes via `TreeWalker` and reads real glyph boxes with `Range.getClientRects()`
   - Includes `svg` icons (`<= 9000 px²`) and compact interactive controls (`button`, `input`, `a[href]`, etc., `<= 24000 px²`)
2. **Feather the mask**: Draws those rectangles on an offscreen canvas with `blur(7px)` so edges dissolve naturally.
3. **Apply once per frame**: Composites the mask via `destination-out` at `globalAlpha = 0.86` → whales stay 100% sharp in open space, ~14% right behind text.
4. **Event-driven rebuilds**: Rebuilds only on `resize`, debounced `scroll` (320 ms), and `MutationObserver` (1200 ms).

## More Real Capture

![Plugin Page with Whales](assets/plugin-page-whales.png)

## Default Parameters (v3)

| Setting | Value |
| --- | --- |
| Count / Size / Speed | `3` whales · `size 1.12` · `speed 0.55` |
| Foreground blend | `mix-blend-mode: multiply` (no blur) |
| Local avoidance strength | `0.86` (~14% residual opacity behind text) |
| Feather blur | `7px` |

## Full Chinese Docs & Rollback

See [`README.zh-CN.md`](README.zh-CN.md) for full technical notes, tuning parameters, and rollback steps.
