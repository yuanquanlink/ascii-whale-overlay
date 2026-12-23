# Changelog

All notable changes to this repository are recorded here.

## [Unreleased]

### Documentation

- Rewrote the English and Chinese READMEs to the same structure: title and one-line summary, language switch, in-page navigation, real captures, features, install and rollback, known limitations, and license / upstream notes.
- Removed author-machine paths from the Chinese README. Public verification now points at `assets/final-whale.png` and `assets/plugin-page-whales.png`.
- Added install steps for applying `patch-ascii-whales.py`, including the need to retarget the script’s path constants on each machine.
- Kept the upstream notice: the animation engine snapshot has no separate LICENSE file; local personal use only; do not redistribute the assets or reuse them as showcase-page material.

## [3.0.0] - 2026-12-22

### Changed

- Restored crisp, deep-blue ASCII whales in the foreground. Removed the global blur, translucent panel overlay, and theme-token overrides from the earlier grayed-out experiment.
- Added a feathered local avoidance mask. Whales stay at full strength in open space and drop to about 14% opacity only behind real text glyphs, small SVG icons, and compact controls.
- Kept count `3`, size `1.12`, and speed `0.55`.

### Verification

- Published two real DSH captures: `assets/final-whale.png` and `assets/plugin-page-whales.png`.

[Unreleased]: https://github.com/yuanquanlink/ascii-whale-overlay/compare/v3.0.0...HEAD
[3.0.0]: https://github.com/yuanquanlink/ascii-whale-overlay/releases/tag/v3.0.0
