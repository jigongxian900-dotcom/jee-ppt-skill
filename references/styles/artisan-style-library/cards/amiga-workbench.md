# Amiga Workbench

Slug：`amiga-workbench`｜分类：亚文化与情绪｜上游年代：1985–1990s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/amiga-workbench.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Chunky low-res pixel icons and blocky bitmap system font (Topaz)
- Tight saturated 4-8 color core palette: orange, blue, white, black
- Thick flat 3D-beveled window/button chrome, no gradients
- Cheerful, toy-like chunky-pixel charm

- 英文别名：Workbench UI, AmigaOS desktop, Topaz UI
- 上游所列来源：Commodore's AmigaOS desktop environment, shipped with the Amiga 1000 in 1985, through the A500/A1200 era into the mid-1990s.
- 上游参考例：Workbench 1.3/2.0/3.1 desktop; Deluxe Paint chrome; Amiga demoscene installer screens.（识别线索，不表示已实看或获资产授权）
- 易混风格：[ascii-terminal](ascii-terminal.md)、[teletext](teletext.md)、[y2k-futurism](y2k-futurism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#a8a8a8",
    "surface": "#ffffff",
    "surface-2": "#d4d4d4",
    "text": "#000000",
    "text-muted": "#4a4a4a",
    "primary": "#0055aa",
    "accent": "#ff8800",
    "bevel-light": "#ffffff",
    "bevel-dark": "#555555",
    "titlebar": "#0055aa"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "bevel-out": "inset 2px 2px 0 #ffffff, inset -2px -2px 0 #555555",
    "bevel-in": "inset -2px -2px 0 #ffffff, inset 2px 2px 0 #555555"
  },
  "blur": {},
  "font": {
    "sans": "'Topaz New', 'Press Start 2P', 'Courier New', monospace",
    "display": "'Topaz New', 'Press Start 2P', monospace",
    "mono": "'Topaz New', 'Courier New', monospace"
  },
  "text": {
    "xs": "0.625rem",
    "sm": "0.75rem",
    "base": "0.875rem",
    "lg": "1rem",
    "xl": "1.25rem",
    "2xl": "1.5rem",
    "3xl": "2rem",
    "4xl": "2.5rem",
    "5xl": "3rem"
  },
  "space": {
    "1": "4px",
    "2": "8px",
    "3": "12px",
    "4": "16px",
    "6": "24px",
    "8": "32px",
    "12": "48px",
    "16": "64px",
    "24": "96px"
  },
  "ease": {
    "standard": "steps(1, end)"
  },
  "extra": {
    "titlebar-stripes": "repeating-linear-gradient(90deg, #ff8800 0 4px, #0055aa 4px 8px)",
    "bg-image": "none"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every surface is built from thick, hard-edged 3D bevels — a 2px light edge on top-left, a 2px dark edge on bottom-right, no gradient, no blur — carved directly out of a tight 4–8 color palette anchored by orange, blue, white, and black. Icons are chunky low-res pixel art, and all system text renders in the blocky bitmap Topaz font. The overall effect is a cheerful, toy-like chunkiness that never apologizes for its resolution.



### Defining traits

- Chunky low-res pixel icons and blocky bitmap system font (Topaz)
- Tight, saturated 4–8 color core palette: orange, blue, white, black
- Thick flat 3D-beveled window/button chrome (hard light/dark edges, no gradients)
- Cheerful, toy-like chunky-pixel charm; zero anti-aliasing anywhere

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Body text `#000000` on the mid-grey desktop background `#a8a8a8` measures 8.83:1 — passes AA/AAA comfortably; verify with 当前工程的对应校验 if you lighten the desktop grey.
- Bitmap fonts (Topaz) can be illegible below their native pixel size when scaled — always provide a real, scalable fallback (`'Courier New', monospace`) for body copy rather than shipping only the bitmap face.
- The bevel-only affordance for pressed/unpressed states relies on directional light/dark edges; add a focus-visible outline (dotted, per the classic Amiga selection marquee) so keyboard users get a state cue that doesn't depend on perceiving bevel direction.
- Because the palette is intentionally tight (4–8 colors), don't introduce additional low-contrast greys for "disabled" — use opacity reduction on the existing high-contrast palette instead.



### Do

- ✅ Keep bevels hard-edged and 2px — no blur, no gradient softening.
- ✅ Restrict the palette to the orange/blue/white/black core, plus at most a couple of muted greys.
- ✅ Use blocky, low-res-feeling type and icons throughout, not just in one hero spot.

### Don't

- ❌ Add soft drop shadows or rounded corners — Workbench chrome is always hard-edged and square.
- ❌ Use anti-aliased icons or smooth gradients — everything reads as stepped/blocky, deliberately.
- ❌ Expand the palette into a modern 20+ color system — the tight core palette is the point.

### Don't confuse this with…

*Commonly confused neighbors:* ascii-terminal, teletext, y2k-futurism.
