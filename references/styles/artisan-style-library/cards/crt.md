# CRT / Scanline / Retro Monitor

Slug：`crt`｜分类：纹理、材料与渲染｜上游年代：Evokes 1970s–90s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/crt.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Horizontal scanlines and screen curvature
- Phosphor glow and bloom
- RGB subpixel/aperture-grille texture
- Flicker, vignette, chromatic edges

- 英文别名：scanlines, phosphor, retro monitor
- 上游所列来源：Emulation of cathode-ray-tube displays.
- 上游参考例：Retro game emulators; Fallout terminals; VHS/CRT web filters.（识别线索，不表示已实看或获资产授权）
- 易混风格：[ascii-terminal](ascii-terminal.md)、[glitch-art](glitch-art.md)、[vhs](vhs.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#06110a",
    "surface": "#0b1f13",
    "surface-strong": "#123020",
    "border": "#2f6b45",
    "text": "#7dffb0",
    "text-muted": "#4fbf82",
    "primary": "#39ff88",
    "accent": "#ff5fa2",
    "phosphor-glow": "rgba(57, 255, 136, 0.45)"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 4px var(--color-phosphor-glow)",
    "md": "0 0 12px var(--color-phosphor-glow)",
    "lg": "0 0 28px var(--color-phosphor-glow)"
  },
  "font": {
    "sans": "'VT323', 'Share Tech Mono', ui-monospace, monospace",
    "display": "'Press Start 2P', 'VT323', monospace",
    "mono": "'Share Tech Mono', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.375rem",
    "2xl": "1.75rem",
    "3xl": "2.25rem",
    "4xl": "3rem",
    "5xl": "4rem"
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
    "standard": "steps(3, end)"
  },
  "extra": {
    "scanlines": "repeating-linear-gradient(0deg, rgba(0,0,0,0.35) 0px, rgba(0,0,0,0.35) 1px, transparent 1px, transparent 3px)",
    "glow": "0 0 2px var(--color-text), 0 0 8px var(--color-phosphor-glow)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A `repeating-linear-gradient` scanline overlay (`--scanlines`, dark 1px lines every 3px) sits above every surface as a fixed-position pseudo-element, plus a `text-shadow`/`box-shadow` `--glow` built from `--color-phosphor-glow` on all text and primary fills to simulate phosphor bloom. Text and accents render in a single saturated phosphor color (`--color-text: #7dffb0`) rather than true white, because a real CRT's phosphor never renders neutral white at this saturation.



### Defining traits

- Horizontal scanlines and screen curvature
- Phosphor glow and bloom
- RGB subpixel/aperture-grille texture
- Flicker, vignette, chromatic edges

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The `--scanlines` overlay and simulated flicker are strobe-adjacent — gate ALL flicker/glow-pulse animation behind `@media (prefers-reduced-motion: no-preference)` and provide a static, non-flickering fallback by default for anyone who hasn't explicitly allowed motion.
- Single-hue phosphor text (`--color-text` green-on-near-black) usually passes contrast, but verify with 当前工程的对应校验 — the glow's `text-shadow` doesn't count toward contrast, only the base fill color does.
- Keep the scanline overlay's darkening at low opacity (per the token, ~35% on 1px lines) so it doesn't drop body text below readable contrast; never stack scanlines AND a vignette AND chromatic-aberration text-shadow on the same text block.



### Do

- ✅ Keep scanlines and glow on every panel for a consistent "one screen" feel.
- ✅ Use a single phosphor hue as the dominant text/accent color, reserving `--color-accent` for rare highlights.
- ✅ Gate flicker/bloom animation behind `prefers-reduced-motion`.

### Don't

- ❌ Animate flicker/glow by default with no reduced-motion fallback.
- ❌ Mix multiple phosphor colors for body text (pick one — green or amber, not both).
- ❌ Let the scanline overlay intercept pointer events (`pointer-events: none` is required).

### Don't confuse this with…

*Commonly confused neighbors:* ascii-terminal, glitch-art, vhs.
