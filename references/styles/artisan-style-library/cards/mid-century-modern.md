# Mid-Century Modern

Slug：`mid-century-modern`｜分类：历史平面设计｜上游年代：1945–1969

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/mid-century-modern.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Clean organic + geometric balance
- Warm retro palette (mustard, teal, orange, brown)
- Simple friendly illustration, atomic motifs
- Functional optimism

- 英文别名：MCM, atomic age design
- 上游所列来源：Post-war US/Scandinavia (Charles & Ray Eames, Paul Rand era).
- 上游参考例：Eames furniture; Paul Rand IBM/Westinghouse logos; Saul Bass.（识别线索，不表示已实看或获资产授权）
- 易混风格：[scandinavian](scandinavian.md)、[atompunk](atompunk.md)、[space-age](space-age.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f2e9d8",
    "surface": "#fbf5e9",
    "surface-strong": "#e8dcc0",
    "border": "#b08d4f",
    "text": "#2b241a",
    "text-muted": "#6b5c42",
    "primary": "#c1531c",
    "accent": "#2f7d6e",
    "mustard": "#e0a52c",
    "brown": "#6f4324"
  },
  "radius": {
    "sm": "4px",
    "md": "10px",
    "lg": "18px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 4px rgba(43,36,26,0.14)",
    "md": "0 6px 14px rgba(43,36,26,0.18)",
    "lg": "0 14px 32px rgba(43,36,26,0.22)"
  },
  "font": {
    "sans": "'Futura', 'Century Gothic', 'Poppins', sans-serif",
    "display": "'Cooper Black', 'Futura', serif",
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
    "standard": "cubic-bezier(0.3, 0, 0.2, 1)",
    "sunburst-rule": "linear-gradient(90deg, var(--color-primary), var(--color-mustard) 50%, var(--color-accent))"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

An orbiting-dot "atomic motif" (`--atomic-motif`) tucked into a corner of nav and card surfaces — a UI echo of period atomic-diagram imagery — paired with a 3px `--sunburst-rule` gradient stripe (terracotta → mustard → teal) used as a border accent and primary-button fill. Corners are `--radius-md`/`--radius-lg`, rounded but not pill-soft: organic enough to feel warm and hand-designed like an Eames shell chair, geometric enough to stay confident, echoing Paul Rand's balance of playful mark and disciplined grid.



### Defining traits

- Clean organic + geometric balance
- Warm retro palette (mustard, teal, orange, brown)
- Simple friendly illustration, atomic motifs
- Functional optimism

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-mustard` and `--color-accent` teal read as friendly accents but can fail contrast against `--color-bg` at small text sizes — reserve them for large headlines, icons, and fills, and verify any text use with 当前工程的对应校验.
- The rounded-but-not-pill `--radius-md`/`--radius-lg` geometry is a visual signature, not a functional cue — never rely on shape alone to distinguish interactive elements; pair with the `--color-border`/`--sunburst-rule` treatment consistently.
- Keep `--font-display` (Cooper Black) to short headlines; body and form copy stays in `--font-sans` (Futura/Century Gothic) at `--text-base` or larger for comfortable reading.
- The `--atomic-motif` dot cluster must stay a low-opacity corner accent, never placed under running text, so it doesn't degrade legibility.



### Do

- ✅ Repeat the atomic-motif corner accent and sunburst-rule stripe across nav, card, and modal.
- ✅ Keep the warm retro palette (mustard, terracotta, teal, brown) balanced — no single hue should dominate more than the others.
- ✅ Use rounded-but-not-pill radii everywhere for the organic/geometric balance.

### Don't

- ❌ Use pure black, pure white, or a cool neutral gray — the palette must stay warm.
- ❌ Place the atomic-motif dots behind or overlapping running text.
- ❌ Sharpen all corners to 0px — that reads as brutalist/Bauhaus, not MCM optimism.

### Don't confuse this with…

*Commonly confused neighbors:* scandinavian, atompunk, space-age.

vs scandinavian: Scandinavian design shares the wood-warm minimalism but drops the atomic motifs and saturated terracotta/mustard/teal palette for a cooler, more muted, near-monochrome one. vs atompunk/space-age: those push the atomic-era imagery into full speculative-fiction sci-fi (rockets, ray guns, chrome); Mid-Century Modern stays grounded in period-accurate furniture, editorial design, and corporate identity work.
