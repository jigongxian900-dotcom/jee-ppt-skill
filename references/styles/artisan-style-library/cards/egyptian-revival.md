# Egyptian / Ancient Revival

Slug：`egyptian-revival`｜分类：历史平面设计｜上游年代：1820s & 1920s revivals

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/egyptian-revival.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Hieroglyph and papyrus motifs, lotus, scarab
- Gold, lapis blue, terracotta
- Bold slab 'Egyptian' typefaces
- Monumental, symmetric, ancient

- 英文别名：hieroglyphic, Egyptomania
- 上游所列来源：Egyptomania after Napoleon's campaigns and Tutankhamun (1922).
- 上游参考例：Art Deco Egyptian revival; museum branding.（识别线索，不表示已实看或获资产授权）
- 易混风格：[art-deco](art-deco.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#efe2c0",
    "surface": "#f7ecd3",
    "surface-strong": "#e6d3a3",
    "border": "#b8860b",
    "text": "#241a0e",
    "text-muted": "#5a4527",
    "primary": "#1b3f6b",
    "accent": "#b8860b",
    "terracotta": "#a3441f"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 4px rgba(36,26,14,0.2)",
    "md": "0 6px 16px rgba(36,26,14,0.24)",
    "lg": "0 16px 36px rgba(36,26,14,0.3)"
  },
  "font": {
    "sans": "'Trajan Pro', 'Cinzel', 'Georgia', serif",
    "display": "'Cinzel', 'Trajan Pro', serif",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "key-pattern": "repeating-linear-gradient(90deg, var(--color-accent) 0 8px, transparent 8px 10px, var(--color-accent) 10px 18px, transparent 18px 24px)",
    "banded-border": "4px solid var(--color-accent)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A repeating Greek-key border pattern (`--key-pattern`, gold-on-parchment) used as a structural banding device, combined with a thick 4px gold `--banded-border` framing hero surfaces and near-square, low-radius corners (2–6px) that evoke carved stone rather than soft screens. Lapis-blue `--color-primary` and gold `--color-accent` are the only saturated colors — everything else is parchment and ink.



### Defining traits

- Hieroglyph and papyrus motifs, lotus, scarab
- Gold, lapis blue, terracotta
- Bold slab "Egyptian" typefaces
- Monumental, symmetric, ancient

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The parchment-on-parchment surfaces (`--color-bg` vs `--color-surface-strong`) are close in luminance — verify body text sits on `--color-surface` with `--color-text` and check the gold-on-parchment `--key-pattern` never carries text on top of it.
- Decorative display serif (`--font-display`, Cinzel/Trajan) has no lowercase-optimized forms in some cuts — keep body copy in `--font-sans` and reserve display type for short, often all-caps headings.
- `--key-pattern` and `--banded-border` are decorative only — mark them `aria-hidden` and never use them alone to convey a state change (e.g., error) without also changing text/icon.



### Do

- ✅ Frame hero cards/modals with the full gold `--banded-border` for a monumental, temple-facade feel.
- ✅ Keep corners near-square (2–6px) — soft rounded corners break the carved-stone illusion.
- ✅ Reserve lapis blue and gold as the only saturated colors; let terracotta appear sparingly as a tertiary accent.

### Don't

- ❌ Round corners into pills — this style is angular and monumental, not soft.
- ❌ Overuse the Greek-key pattern as a full background fill — it's a banding/border motif, not wallpaper.
- ❌ Set long paragraphs in the display serif — it's built for short, symmetric headline treatment.

### Don't confuse this with…

*Commonly confused neighbors:* art-deco.
