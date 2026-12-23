<div align="center">

# DSH ASCII Whale Overlay

**Sharp, deep-blue ASCII whales swimming across the DeepSeek Harness UI, with local fading only behind real text so the interface stays readable.**

[English](README.md) · [简体中文](README.zh-CN.md)

[![Release](https://img.shields.io/github/v/release/yuanquanlink/ascii-whale-overlay?style=for-the-badge&color=2563eb)](https://github.com/yuanquanlink/ascii-whale-overlay/releases/tag/v3.0.0)
[![Stars](https://img.shields.io/github/stars/yuanquanlink/ascii-whale-overlay?style=for-the-badge&color=f59e0b)](https://github.com/yuanquanlink/ascii-whale-overlay/stargazers)
[![License: MIT](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3-3776ab?style=for-the-badge&logo=python&logoColor=white)](patch-ascii-whales.py)

[Preview](#preview) · [Features](#features) · [How it works](#how-it-works) · [Install](#install) · [Tuning](#tuning) · [Rollback](#rollback) · [Limitations](#limitations) · [Development history](#history) · [License](#license) · [Changelog](CHANGELOG.md)

</div>

This repository is a **local patch** for the installed [`dsh-ascii-whales`](https://github.com/Chael-Chael/dsh-ascii-whales) plugin. `patch-ascii-whales.py` rewrites that plugin’s `lib/client.js` so the whales stay crisp in the foreground, while a feathered Canvas 2D mask lowers their opacity only where real glyphs, icons, and compact controls sit.

Current release: **v3.0.0**. Version history lives in [CHANGELOG.md](CHANGELOG.md).

---

<a id="preview"></a>
## Preview

Both images below are real captures from a running DSH desktop session. They are already in this repository under `assets/`.

![Dark chat view: a deep-blue ASCII whale swims across the conversation while the message text stays readable](assets/final-whale.png)

*Dark theme, conversation view. The whale keeps its full ASCII grid in open space; text remains readable where the body crosses the messages.*

![Light plugin page: three ASCII whales swim over the plugin list](assets/plugin-page-whales.png)

*Light theme, Plugins page. Three whales cross the sidebar and the plugin list. Panels stay opaque, and the ASCII grid stays sharp.*

Earlier local verification also included a 15-second desktop recording, a chat-area still, a zoomed mask check, and a settings-panel pass. Those extra files stayed on the author’s machine; this public repository ships the two captures above.

---

<a id="features"></a>
## Features

- **Crisp foreground whales.** The canvas sits above the UI (`z-index: 2147483000`) with `mix-blend-mode: multiply` and a deeper blue (`#17316f`). Panels and theme tokens stay as DSH shipped them.
- **Local text avoidance.** Whales keep full strength in open space. Behind real text glyphs, small SVG icons, and compact controls, opacity drops to about **14%**.
- **Layout-driven mask rebuilds.** The mask is rebuilt on `resize`, after scroll settles (320 ms), and after DOM mutations settle (1200 ms). Animation frames only composite the cached mask.
- **Same motion defaults as the previous round.** Count `3`, size `1.12`, speed `0.55`.
- **Reversible.** Restore the backed-up `client.js`, or disable `dsh-ascii-whales` in Settings → Plugins.

| Setting | v3 default |
| --- | --- |
| Count / size / speed | `3` whales · `size 1.12` · `speed 0.55` |
| Color | `#17316f` |
| Foreground blend | `mix-blend-mode: multiply` |
| Local avoidance strength | `0.86` (~14% residual opacity behind text) |
| Feather | `blur(7px)` |
| SVG icon area cap | `9000 px²` |
| Compact control area cap | `24000 px²` |

Compared with the earlier grayed-out experiment, v3 restored:

| Item | Grayed-out experiment | v3 |
| --- | --- | --- |
| Canvas position | Chat background layer `z-index: 0`, translucent UI | Foreground layer; whales stay directly visible |
| Canvas effect | `filter: blur(2px)` plus panel alpha | Sharp canvas; multiply blend and deep-blue contrast restored |
| UI panels | Theme tokens rewritten to translucent white | Original DSH light panels restored |
| Theme tokens | `--dsw-alias-bg-*` / `--dsw-specific-*` overridden | Theme tokens left unchanged |

---

<a id="how-it-works"></a>
## How it works

`patch-ascii-whales.py` reads a backup of the plugin’s original `client.js`, applies a fixed set of string replacements, and writes the result over the installed file. Each replacement must match **exactly once**; otherwise the script exits without writing.

The injected protection path is a lightweight offscreen alpha mask:

1. **Collect protected regions** only when layout changes:
   - Walk text nodes with `TreeWalker` and read real glyph boxes via `Range.getClientRects()`
   - Include `svg` icons up to `9000 px²`
   - Include compact interactive controls (`button`, `input`, `a[href]`, and similar) up to `24000 px²`, so a full-width row is not punched out as one block
2. **Feather the mask** by drawing those rectangles on an offscreen canvas and applying `blur(7px)`.
3. **Composite once per frame** with `destination-out` at `globalAlpha = 0.86`, after the whales are drawn.
4. **Keep protection local.** Sidebar, conversation, and status areas stay intact; whales still travel across the whole window.

The patch also:

- Moves the whale canvas from the chat background layer to a fixed foreground layer
- Keeps whales active outside the empty-chat hero phase
- Mounts the canvas on `document.body`
- Restores the deeper blue defaults and clears leftover glass / theme-token overrides from earlier experiments

---

<a id="install"></a>
## Install

This patch is meant for **local personal use**. Read [License](#license) before you apply it.

### Requirements

- DeepSeek Harness (DSH) with the [`dsh-ascii-whales`](https://github.com/Chael-Chael/dsh-ascii-whales) plugin already installed
- Python 3
- Write access to the installed plugin file `.../dsh-ascii-whales/lib/client.js`

Install the upstream plugin first. Desktop builds use the client plugin manager. A Web profile can use:

```sh
dsh plugin --profile web add dsh-ascii-whales
```

Replace `web` with your profile name. Then restart that DSH instance.

### Apply the patch

1. Clone this repository and open `patch-ascii-whales.py`.
2. Point the two path constants at the top of the file to **your** machine:
   - `installed`: the plugin’s live `lib/client.js`
   - `orig`: a backup copy of that same original file, saved **before** patching
3. Copy the current `client.js` to the backup path you chose for `orig`.
4. From the repository root, run:

```sh
python patch-ascii-whales.py
```

On success the script prints `patched` and the output path. If it prints `REPLACEMENT COUNT` and exits, the installed plugin build does not match the strings this patch expects. Restore from the backup and stop.

5. Restart DSH and confirm the whales are sharp, deep blue, and still readable behind text.

The published script still contains the author’s original machine paths. Those paths will not exist on another computer; step 2 is required.

Typical locations for `client.js` (confirm on your install):

- Desktop profile: `<user home>/.dsh/profiles/desktop/node_modules/dsh-ascii-whales/lib/client.js`
- Web profile: `<user home>/.dsh/profiles/<profile>/node_modules/dsh-ascii-whales/lib/client.js`

---

<a id="tuning"></a>
## Tuning

Edit `patch-ascii-whales.py`, then re-run it against the **original** backup (`orig` must still be the unpatched file):

- Clearer whales behind text: lower `PROTECT.strength` (for example `0.80`, about 20% residual) or reduce the feather
- Stronger text protection: raise `PROTECT.strength` (for example `0.90`, about 10% residual)
- Faster mask catch-up after scrolling: lower the scroll debounce from `320` ms toward `120` ms

Count, size, and speed live in the patched `defaults` object (`count: 3`, `size: 1.12`, `speed: 0.55`).

---

<a id="rollback"></a>
## Rollback

1. Copy the backup (`orig`) back over the installed `lib/client.js`.
2. Restart DSH.

Other ways to turn the effect off:

- Disable `dsh-ascii-whales` in **Settings → Plugins**
- Uninstall the plugin from the same plugin manager used to install it

If a separate local theme patch was applied earlier, restore that theme independently. This overlay itself does not rewrite theme tokens.

---

<a id="limitations"></a>
## Limitations

- The avoidance is **local**. Whales fade to about 14% only behind protected glyphs, icons, and compact controls; the rest of each whale stays at full strength.
- After a layout change the previous mask can linger for up to about **300 ms** during fast scrolling or dialog animation, then catch up.
- A full-screen canvas plus one mask composite per frame was measured at about **one CPU core** on the author’s 24-core machine (~4.5%). Hidden tabs pause the animation, following the upstream plugin.
- The script matches exact source strings from the plugin build it was written against. A later `dsh-ascii-whales` release can make those replacements fail.
- Public verification in this repository is the two screenshots in `assets/`. Extra local recordings and zoom checks are described above and are not redistributed here.
- This is a file patch on an installed plugin, not a separately packaged DSH plugin.

---

<a id="history"></a>
## Development history

Development started on the evening of 2026-11-07 and went through a pixel whale plugin, matching the ASCII whales against reference frames, and a frosted-glass trial that made the whales look washed out. The third version was finalized early on 2026-11-08: it restored the crisp deep-blue whales and added a local mask that fades them only behind real text. It was published as v3.0.0 on 2026-12-22. The history documents are in Chinese.

- [Development history](docs/development-history.md)

---

<a id="license"></a>
## License and upstream

The integration notes and patch script in this repository are released under the [MIT License](LICENSE).

`dsh-ascii-whales` vendors its animation engine from [`stackedlol/ascii-sharks`](https://github.com/stackedlol/ascii-sharks). The upstream snapshot used by that plugin does **not** include a separate LICENSE file. **Local personal use only. Do not redistribute the animation engine or its assets, and do not reuse those assets as showcase-page material.**

Upstream plugin: [Chael-Chael/dsh-ascii-whales](https://github.com/Chael-Chael/dsh-ascii-whales).  
Animation source: [stackedlol/ascii-sharks](https://github.com/stackedlol/ascii-sharks).

See also: [简体中文说明](README.zh-CN.md) · [CHANGELOG](CHANGELOG.md)
