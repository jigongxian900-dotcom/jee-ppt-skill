# Punk Zine / Cut-and-Paste

Slug：`punk-zine`｜分类：历史平面设计｜上游年代：1976–1985

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/punk-zine.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Photocopied, torn, cut-and-paste collage
- Ransom-note lettering from clippings
- High-contrast xerox degradation
- Anti-authority DIY energy

- 英文别名：zine, ransom note, DIY punk
- 上游所列来源：UK/US punk subculture (Jamie Reid, Sex Pistols).
- 上游参考例：Jamie Reid Sex Pistols 'God Save the Queen'; punk fanzines.（识别线索，不表示已实看或获资产授权）
- 易混风格：[dada](dada.md)、[grunge](grunge.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#efefe8",
    "surface": "#ffffff",
    "surface-strong": "#f5f2e6",
    "border": "#0d0d0d",
    "text": "#0d0d0d",
    "text-muted": "#3d3d3a",
    "primary": "#e60023",
    "accent": "#f5d000",
    "tape": "rgba(245, 208, 0, 0.55)"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "3px 3px 0 #0d0d0d",
    "md": "5px 5px 0 #0d0d0d",
    "lg": "8px 8px 0 #0d0d0d"
  },
  "font": {
    "sans": "Arial, 'Helvetica Neue', sans-serif",
    "display": "'Times New Roman', Georgia, serif",
    "mono": "'Courier New', ui-monospace, monospace"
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
    "xerox-noise": "repeating-linear-gradient(0deg, rgba(13,13,13,0.05) 0px, transparent 1px, transparent 3px), repeating-linear-gradient(90deg, rgba(13,13,13,0.03) 0px, transparent 1px, transparent 4px)",
    "tape-strip": "linear-gradient(var(--color-tape), var(--color-tape))"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A hard black offset shadow with zero blur — `3px 3px 0 #0d0d0d` scaling up to `8px 8px 0` — simulating a cut-out scrap of paper photocopied and Pritt-sticked to the page, plus a fine xerox-grain texture washing over the whole body. Headlines mix a serif "ransom note" clipping (`--font-display: 'Times New Roman'`) against a plain sans body (`--font-sans: Arial`), as if two different magazines were cut up for the same sentence. Cards get a literal tape strip pseudo-element and a slight rotation, so nothing sits perfectly square.



### Defining traits

- Photocopied, torn, cut-and-paste collage
- Ransom-note lettering from clippings
- High-contrast xerox degradation
- Anti-authority DIY energy

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Ransom-note type mixing multiple display faces at small sizes is a real legibility risk — reserve the mixed-clipping treatment for headlines only; body copy stays in the plain `--font-sans` at full contrast.
- The `--xerox-noise` texture must stay under ~5% opacity behind body text, or verify contrast with 当前工程的对应校验 including the texture's darkest pixels composited in.
- `steps(3, end)` motion reads as glitchy/strobing — respect `prefers-reduced-motion` and drop to a simple opacity fade.
- Rotated cards/nav must not rotate focus outlines out of alignment with their target — keep `:focus-visible` outlines axis-aligned and high-contrast (`--color-accent`) regardless of parent rotation.



### Do

- ✅ Repeat the exact hard-offset shadow value across every raised surface.
- ✅ Clash exactly two fonts (one serif clipping, one plain sans) — no third.
- ✅ Use rotation sparingly (under 1°) so it reads as "taped down," not "spinning."

### Don't

- ❌ Blur the shadow — any blur kills the photocopy illusion instantly.
- ❌ Rotate interactive controls enough to misalign their click target from their visual bounds.
- ❌ Let xerox-grain texture sit directly under long-form body text without a contrast check.

### Don't confuse this with…

*Commonly confused neighbors:* dada, grunge.
