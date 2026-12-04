# Goth / Gothic

Slug：`goth`｜分类：亚文化与情绪｜上游年代：1980s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/goth.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Black-dominant, deep reds/purples
- Ornate Victorian/ecclesiastical motifs
- Blackletter/serif type, crosses, roses
- Romantic, dark, dramatic

- 英文别名：gothcore, dark aesthetic
- 上游所列来源：Post-punk goth subculture.
- 上游参考例：Goth music/fashion; The Cure-era visuals.（识别线索，不表示已实看或获资产授权）
- 易混风格：[dark-academia](dark-academia.md)、[victorian](victorian.md)、[witchcore](witchcore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0a0508",
    "surface": "#150c11",
    "surface-strong": "#1f1218",
    "border": "#4a1f2e",
    "text": "#ece3e6",
    "text-muted": "#b79aa5",
    "primary": "#7a1128",
    "accent": "#9c6b3f",
    "blood": "#5c0e1f",
    "rose": "#b83a52"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(0,0,0,0.6)",
    "md": "0 6px 20px rgba(0,0,0,0.7)",
    "lg": "0 14px 40px rgba(0,0,0,0.8)",
    "ecclesiastic": "inset 0 0 0 1px rgba(156,107,63,0.35)"
  },
  "font": {
    "sans": "'Cormorant Garamond', 'EB Garamond', Georgia, serif",
    "display": "'UnifrakturCook', 'Pirata One', 'Cinzel Decorative', serif",
    "mono": "'Courier Prime', ui-monospace, monospace"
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
    "border-filigree": "1px solid var(--color-border)",
    "hairline-gradient": "linear-gradient(90deg, transparent, var(--color-accent) 50%, transparent)",
    "bg-image": "radial-gradient(90% 60% at 50% -10%, #1f0c14 0%, #0a0508 60%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A near-black base with a hairline `--border-filigree` and a repeating `--hairline-gradient` (transparent → antique-gold → transparent) run along dividers, like the gilt edge of a Victorian mourning card. Deep blood/rose reds (`--color-blood`, `--color-rose`) appear only as small, deliberate accents against the void, and blackletter/decorative serif display type carries the drama the color palette withholds.



### Defining traits

- Black-dominant, deep reds/purples
- Ornate Victorian/ecclesiastical motifs
- Blackletter/serif type, crosses, roses
- Romantic, dark, dramatic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Near-black-on-black surfaces (`--color-bg` vs `--color-surface`/`--color-surface-strong`) need 当前工程的对应校验 run on real text, since the visual difference between these tones is subtle by design.
- Blackletter/`UnifrakturCook` `--font-display` is illegible at body-text sizes and for many screen readers' font-rendering paths — restrict it strictly to large display headers, never labels, buttons, or paragraphs.
- `--color-blood` and `--color-primary` reds are dark and can fail contrast against `--color-bg`; use `--color-rose` (the lighter red) for any text that must sit directly on the near-black background.



### Do

- ✅ Keep reds and golds as accents against the black-dominant base, never as large fills.
- ✅ Reuse `--border-filigree` and `--hairline-gradient` on every card/nav/divider for the ornate-but-restrained signature.
- ✅ Use `--font-display` sparingly — its illegibility at small sizes is a feature for headers, a bug everywhere else.

### Don't

- ❌ Fill large surfaces with saturated red — it should stay a deep, restrained accent.
- ❌ Set body copy or UI labels in blackletter type.
- ❌ Flatten the near-black tonal layering into a single flat black — the subtle depth between bg/surface/surface-strong is the whole "candlelit" effect.

### Don't confuse this with…

*Commonly confused neighbors:* dark-academia, victorian, witchcore.
