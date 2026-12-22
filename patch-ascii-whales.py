import os, sys

installed = r"C:\Users\The One\.dsh\profiles\desktop\node_modules\dsh-ascii-whales\lib\client.js"
orig = r"D:\dsh\patches\ascii-whales-client.orig.js"
code = open(orig, "r", encoding="utf-8").read()

PROTECT = r'''
    /* ================= local text/icon protection =================
     * The whale canvas sits above the UI (crisp ASCII look). Before the frame
     * is presented we erase the canvas only where real text glyphs / icons
     * live, with a soft feathered edge. UI behind stays readable; the rest of
     * the whale keeps its full original opacity. Rebuilt on layout changes
     * only, never per frame.
     */
    var PROTECT = window.__dshWhaleProtect || (window.__dshWhaleProtect = {
      dirty: true, raw: null, blur: null, w: 0, h: 0, strength: 0.86,
      installed: false, timer: 0, rects: 0
    });
    function markProtectDirty() { PROTECT.dirty = true; }
    function installProtectWatchers() {
      if (PROTECT.installed) return;
      PROTECT.installed = true;
      window.addEventListener("resize", markProtectDirty);
      var pending = 0;
      window.addEventListener("scroll", function () {
        if (pending) clearTimeout(pending);
        pending = setTimeout(function () { pending = 0; markProtectDirty(); }, 320);
      }, true);
      try {
        var mo = new MutationObserver(function () {
          if (PROTECT.timer) clearTimeout(PROTECT.timer);
          PROTECT.timer = setTimeout(function () { PROTECT.timer = 0; markProtectDirty(); }, 1200);
        });
        mo.observe(document.body, { childList: true, subtree: true, characterData: true });
      } catch (e) {}
      try {
        var ro = new ResizeObserver(markProtectDirty);
        ro.observe(document.body);
      } catch (e) {}
    }
    function collectProtectRects() {
      var rects = [];
      var vw = window.innerWidth, vh = window.innerHeight;
      var maxArea = vw * vh * 0.6;
      function push(r) {
        if (!r || r.width < 2 || r.height < 2) return;
        if (r.width * r.height > maxArea) return;
        if (r.right < 0 || r.bottom < 0 || r.left > vw || r.top > vh) return;
        rects.push({ x: r.left, y: r.top, w: r.width, h: r.height });
      }
      try {
        var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
          acceptNode: function (node) {
            if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
            var p = node.parentElement;
            if (!p) return NodeFilter.FILTER_REJECT;
            var tag = p.tagName;
            if (tag === "SCRIPT" || tag === "STYLE" || tag === "NOSCRIPT" || tag === "CANVAS") return NodeFilter.FILTER_REJECT;
            return NodeFilter.FILTER_ACCEPT;
          }
        });
        var node;
        var range = document.createRange();
        while ((node = walker.nextNode())) {
          range.selectNodeContents(node);
          var list = range.getClientRects();
          for (var i = 0; i < list.length; i++) push(list[i]);
        }
      } catch (e) {}
      try {
        var svgs = document.querySelectorAll("svg");
        for (var j = 0; j < svgs.length; j++) {
          var sr = svgs[j].getBoundingClientRect();
          if (sr.width * sr.height > 9000) continue;
          push(sr);
        }
      } catch (e) {}
      try {
        var controls = document.querySelectorAll(
          'button,[role="button"],[role="switch"],[role="checkbox"],[role="tab"],[role="menuitem"],' +
          'input,textarea,select,a[href],[contenteditable="true"],[contenteditable=""]'
        );
        for (var k = 0; k < controls.length; k++) {
          var cr = controls[k].getBoundingClientRect();
          if (cr.width * cr.height > 24000) continue;
          push(cr);
        }
      } catch (e) {}
      return rects;
    }
    function rebuildProtectMask(canvas) {
      if (!canvas || !canvas.width || !canvas.height) return;
      PROTECT.w = canvas.width; PROTECT.h = canvas.height;
      var raw = PROTECT.raw || (PROTECT.raw = document.createElement("canvas"));
      raw.width = PROTECT.w; raw.height = PROTECT.h;
      var g = raw.getContext("2d");
      g.clearRect(0, 0, raw.width, raw.height);
      var dpr = PROTECT.w / Math.max(1, window.innerWidth);
      var rects = collectProtectRects();
      PROTECT.rects = rects.length;
      g.fillStyle = "#ffffff";
      for (var i = 0; i < rects.length; i++) {
        var r = rects[i];
        var pad = 2;
        g.fillRect((r.x - pad) * dpr, (r.y - pad) * dpr, (r.w + pad * 2) * dpr, (r.h + pad * 2) * dpr);
      }
      var blur = PROTECT.blur || (PROTECT.blur = document.createElement("canvas"));
      blur.width = PROTECT.w; blur.height = PROTECT.h;
      var bg = blur.getContext("2d");
      bg.clearRect(0, 0, blur.width, blur.height);
      bg.filter = "blur(7px)";
      bg.drawImage(raw, 0, 0);
      bg.filter = "none";
      PROTECT.dirty = false;
    }
    function applyProtectionMask(ctx, canvas) {
      if (!canvas || !canvas.width) return;
      installProtectWatchers();
      if (PROTECT.dirty || !PROTECT.blur || PROTECT.w !== canvas.width || PROTECT.h !== canvas.height) {
        rebuildProtectMask(canvas);
      }
      if (!PROTECT.blur) return;
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalCompositeOperation = "destination-out";
      ctx.globalAlpha = PROTECT.strength;
      ctx.drawImage(PROTECT.blur, 0, 0);
      ctx.restore();
    }
    function cleanupGlass() {
      var st = document.getElementById("dsh-ascii-whales-glass");
      if (st) st.remove();
      var b = document.body;
      if (b) {
        ["background", "--dsw-alias-bg-base", "--dsw-alias-bg-layer-1", "--dsw-alias-bg-layer-2",
         "--dsw-alias-bg-overlay", "--dsw-specific-sidebar-fill", "--dsw-specific-input-major",
         "--dsw-specific-menu"].forEach(function (k) { b.style.removeProperty(k); });
      }
      var root = document.getElementById("root");
      if (root) { root.style.removeProperty("background"); root.style.removeProperty("position"); root.style.removeProperty("z-index"); }
      var stray = document.querySelectorAll("canvas.dsh-whales-canvas");
      for (var i = 0; i < stray.length; i++) stray[i].remove();
    }
'''

reps = [
    (
        'canvas.style.cssText = "position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:0;";',
        'canvas.style.cssText = "position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:2147483000;mix-blend-mode:multiply;filter:brightness(.72) contrast(1.28) saturate(1.15);";',
    ),
    (
        'const active = settings.enabled && scene.dataset.contentPhase === "hero";',
        'const active = settings.enabled;',
    ),
    (
        'for (const scene of document.querySelectorAll("[data-conversation-content]")) if (!mounted.has(scene)) attach(scene);',
        'const scene = document.body; if (!mounted.has(scene)) attach(scene);',
    ),
    (
        'scene.prepend(canvas);',
        'document.body.appendChild(canvas);',
    ),
    (
        'function mountBackgrounds(getSettings) {',
        PROTECT + '\nfunction mountBackgrounds(getSettings) {\n    cleanupGlass();',
    ),
    (
        '  this.drawSharks(t);',
        '  this.drawSharks(t); applyProtectionMask(this.ctx, this.canvas);',
    ),
    (
        '    this.draw(ocean.time, dt);',
        '    this.draw(ocean.time, dt); applyProtectionMask(this.ctx, this.canvas);',
    ),
    # keep the turn-3 size unchanged; restore the deeper blue of the crisp version
    (
        'var defaults = Object.freeze({ species: "humpback", enabled: true, colorfulShimmer: false, eyeColor: "primary", count: 3, bodySwing: 0.8, turnAgility: 0.7, tailFrequency: 0.8, speed: 0.65, size: 1.2, opacity: 1, glass: true, blur: 14, gridScale: 1, gridOpacity: 0.05, glassOpacity: 0.45, fishCount: 170, wake: 1, color: "#4d6bfe", glyphMode: "ascii", fontSource: "bundled", asciiFont: "", hanziFont: "" });',
        'var defaults = Object.freeze({ species: "humpback", enabled: true, colorfulShimmer: false, eyeColor: "primary", count: 3, bodySwing: 0.95, turnAgility: 0.8, tailFrequency: 0.85, speed: 0.55, size: 1.12, opacity: 1, glass: true, blur: 14, gridScale: 0.5, gridOpacity: 0.03, glassOpacity: 0.45, fishCount: 240, wake: 1, color: "#17316f", glyphMode: "ascii", fontSource: "bundled", asciiFont: "", hanziFont: "" });',
    ),
]

for old, new in reps:
    n = code.count(old)
    if n != 1:
        print("REPLACEMENT COUNT", n, "FOR", repr(old[:80]))
        sys.exit(1)
    code = code.replace(old, new)

open(installed, "w", encoding="utf-8").write(code)
print("patched", installed, len(code))

