# Street Art / Graffiti

Slug：`street-art-graffiti`｜分类：亚文化与情绪｜上游年代：1970s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/street-art-graffiti.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Bold interlocking outlined 'bubble' or 'wildstyle' letterforms
- Drip and spray-can grain texture
- High-contrast fill colors with hard black keyline outlines
- Energetic, tagging-inspired composition on a concrete-grey ground

- 英文别名：graffiti art, wildstyle lettering, spray-can art, writer culture
- 上游所列来源：Spray-can wall art and wildstyle lettering culture, born on New York City subway cars and handball courts in the 1970s, spreading into a global writer culture of tags, throw-ups, and burners.
- 上游参考例：NYC subway car pieces of the 1970s–80s; contemporary legal wall 'burners' and yard productions.（识别线索，不表示已实看或获资产授权）
- 易混风格：[punk-zine](punk-zine.md)、[grunge](grunge.md)、[comic](comic.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#2b2b2b",
    "surface": "#383838",
    "surface-2": "#454545",
    "text": "#f5f5f0",
    "text-muted": "#b8b8b0",
    "primary": "#ff3b3b",
    "accent": "#ffd400",
    "cyan": "#26c6da",
    "keyline": "#0a0a0a"
  },
  "radius": {
    "sm": "2px",
    "md": "8px",
    "lg": "18px",
    "pill": "999px"
  },
  "shadow": {
    "spray": "0 0 0 4px #0a0a0a, 0 10px 24px rgba(0,0,0,0.45)",
    "drip": "0 8px 0 -2px rgba(255,59,59,0.35), 0 12px 4px -4px rgba(0,0,0,0.4)"
  },
  "blur": {},
  "font": {
    "sans": "'Archivo Black', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Titan One', 'Archivo Black', 'Impact', sans-serif",
    "mono": "ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.3, 0.9, 0.4, 1.2)"
  },
  "extra": {
    "spray-texture": "radial-gradient(circle at 20% 30%, rgba(255,255,255,0.05) 0, transparent 3%), radial-gradient(circle at 70% 60%, rgba(255,255,255,0.04) 0, transparent 4%), radial-gradient(circle at 40% 80%, rgba(255,255,255,0.04) 0, transparent 3%)",
    "wildstyle-outline": "0 0 0 3px #0a0a0a, 0 0 0 5px #ffd400",
    "bg-image": "linear-gradient(165deg, #383838 0%, #2b2b2b 55%, #1f1f1f 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Bold, interlocking bubble or wildstyle letterforms outlined in a hard black keyline plus a thin secondary pinstripe, filled with high-contrast spray-can color and set against a gritty concrete-grey ground textured with faint spray grain and paint drips.



### Defining traits

- Bold interlocking outlined "bubble" or "wildstyle" letterforms
- Drip and spray-can grain texture
- High-contrast fill colors with hard black keyline outlines
- Energetic, tagging-inspired composition on a concrete-grey ground

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text` (#f5f5f0) on `--color-bg` (#2b2b2b) is off-white on mid-dark concrete grey — passes AA comfortably; verify with 当前工程的对应校验.
- `--color-text-muted` (#b8b8b0) on `--color-surface`/`--color-surface-2` stays above 4.5:1 — re-check if you lighten either surface.
- Dark-ink (`--color-keyline`) labels on the accent-yellow badge/tooltip fill are intentional and pass AA; the primary red at small sizes should carry light text, never dark-on-red.
- The spray-grain texture and drip shadows are decorative; never let grain opacity climb high enough to interfere with text legibility on a card.
- Rotation/overshoot "sticker slap" animations must respect `prefers-reduced-motion` — keep the keyline styling but drop the transform.
- Keep focus rings a solid cyan outline with real offset; the wildstyle double-outline is decorative, not a substitute for a focus indicator.



### Do

- ✅ Keep every filled shape wrapped in a hard black keyline — that's what reads as "outlined letterform," not flat color.
- ✅ Ground everything on a concrete-grey surface with faint spray grain, never a clean white studio background.
- ✅ Let raised elements sit slightly off-axis (a degree or two of rotation) — hand-sprayed work is never perfectly square.

### Don't

- ❌ Drop the black keyline in favor of a soft drop-shadow — that loses the stencilled, spray-outlined feel entirely.
- ❌ Use pastel or muted color fills — graffiti fills are high-contrast, saturated spray-can color.
- ❌ Arrange everything in a rigid grid with zero tilt — that reads as corporate flat design, not writer culture.

### Don't confuse this with…

*Commonly confused neighbors:* punk-zine, grunge, comic.
