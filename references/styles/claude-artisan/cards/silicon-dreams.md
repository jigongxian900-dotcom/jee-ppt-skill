# Silicon Dreams

Slug：`silicon-dreams`｜分类：复古未来主义｜上游年代：2005–2012

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/silicon-dreams.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dark glossy tech backgrounds
- Blue glow, circuitry, HUD hints
- Corporate futurism
- Glass + neon-blue accents

- 英文别名：Frutiger Metro
- 上游所列来源：Frutiger-family aesthetic; darker tech-corporate variant.
- 上游参考例：Mid-2000s corporate tech keynotes.（识别线索，不表示已实看或获资产授权）
- 易混风格：[frutiger-aero](frutiger-aero.md)、[cyberprep](cyberprep.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#050b14",
    "surface": "#0d1b2a",
    "surface-strong": "#132840",
    "border": "#234a6b",
    "text": "#eaf4ff",
    "text-muted": "#8fb3d1",
    "primary": "#2fb8ff",
    "accent": "#6ee7ff",
    "glow": "rgba(47,184,255,0.55)"
  },
  "radius": {
    "sm": "6px",
    "md": "12px",
    "lg": "20px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(0,0,0,0.4)",
    "md": "0 8px 24px rgba(0,0,0,0.5), 0 0 20px var(--color-glow)",
    "lg": "0 18px 44px rgba(0,0,0,0.55), 0 0 32px var(--color-glow)"
  },
  "font": {
    "sans": "'Frutiger', 'Segoe UI', system-ui, sans-serif",
    "display": "'Frutiger', 'Eurostile', 'Segoe UI', sans-serif",
    "mono": "'Consolas', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  },
  "extra": {
    "glass-sheen": "linear-gradient(180deg, rgba(255,255,255,0.06), rgba(255,255,255,0) 40%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A near-black glass panel (`--color-surface`) with a thin `--glass-sheen` highlight along its top edge, floating on a deep-space background and haloed by a soft blue glow (`--color-glow` baked into `--shadow-md`/`--shadow-lg`). The glow is the tell: it should trace the edge of every raised surface like circuit backlighting, not just sit behind headline text.



### Defining traits

- Dark glossy tech backgrounds
- Blue glow, circuitry, HUD hints
- Corporate futurism
- Glass + neon-blue accents

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text-muted` on `--color-bg`/`--color-surface` is a mid-value blue-gray on near-black — verify it clears body-text contrast with 当前工程的对应校验, not just the primary text color.
- Glow shadows (`--color-glow`) are decorative, not a substitute for a real focus outline — pair focus-visible with a solid `--color-accent` ring.
- Keep long-form body copy off `--color-bg` directly at the deepest blacks; prefer `--color-surface`/`--color-surface-strong` for text-bearing panels so the glow has somewhere to land without washing out type.



### Do

- ✅ Let the blue glow trace surface edges consistently, like backlighting on hardware.
- ✅ Keep the base as close to black as `--color-bg` allows so the glow reads as light, not just tint.
- ✅ Use the glass-sheen highlight sparingly — top edge only, never a full-surface wash.

### Don't

- ❌ Warm the palette — this style stays cold blue/near-black, never amber or warm neutrals.
- ❌ Rely on glow alone for focus/active states.
- ❌ Overuse `--color-accent` (cyan) for body text — it's an accent, not a text color.

### Don't confuse this with…

*Commonly confused neighbors:* frutiger-aero, cyberprep.

vs frutiger-aero: frutiger-aero is bright, airy, glossy-nature-lit; silicon dreams is its dark corporate-tech mirror image, near-black with cold blue glow instead of sunlight. vs cyberprep: cyberprep leans preppy/pastel with tech accents; silicon dreams is monochrome-dark corporate keynote futurism with no pastel palette.
