# Psychedelic Art

Slug：`psychedelic`｜分类：历史平面设计｜上游年代：1965–1971

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/psychedelic.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Warped, melting, hand-drawn lettering
- Intense vibrating complementary colors
- Swirling Art-Nouveau-derived forms
- Kaleidoscopic symmetry

- 英文别名：1960s psychedelia, acid poster
- 上游所列来源：San Francisco (Wes Wilson, Victor Moscoso).
- 上游参考例：Fillmore concert posters (Wes Wilson).（识别线索，不表示已实看或获资产授权）
- 易混风格：[art-nouveau](art-nouveau.md)、[op-art](op-art.md)、[vaporwave](vaporwave.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ff5f9e",
    "surface": "#ffe14d",
    "surface-strong": "#ff8a3d",
    "border": "#1a0b2e",
    "text": "#1a0b2e",
    "text-muted": "#4b2c63",
    "primary": "#00c2a8",
    "accent": "#6a1fd0",
    "vibrate-a": "#ff5f9e",
    "vibrate-b": "#00c2a8"
  },
  "radius": {
    "sm": "12px",
    "md": "40% 60% 55% 45% / 50% 40% 60% 50%",
    "lg": "60% 40% 30% 70% / 60% 30% 70% 40%",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 0 4px var(--color-vibrate-a)",
    "md": "0 0 0 4px var(--color-vibrate-b), 0 8px 24px rgba(26,11,46,0.3)",
    "lg": "0 0 0 6px var(--color-accent), 0 16px 40px rgba(26,11,46,0.35)"
  },
  "font": {
    "sans": "'Cooper Black', 'Baloo 2', system-ui, sans-serif",
    "display": "'Cooper Black', 'Baloo 2', cursive",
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
    "standard": "cubic-bezier(0.65, 0, 0.35, 1)"
  },
  "extra": {
    "swirl-bg": "radial-gradient(circle at 20% 30%, #ffe14d 0%, transparent 40%), radial-gradient(circle at 80% 20%, #00c2a8 0%, transparent 45%), radial-gradient(circle at 50% 80%, #6a1fd0 0%, transparent 50%), var(--color-bg)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A hard-edged, no-blur "vibrating" outline ring in a complementary hue (`--color-vibrate-a`/`--color-vibrate-b`) wrapped around every raised surface, combined with melting, asymmetric blob border-radii that look hand-drawn rather than geometric. The vibration comes from placing two intense, equal-value complementary colors directly against each other with zero gradient softening — the eye can't settle, exactly like Wilson's lettering pulsing against Moscoso's clashing fields.



### Defining traits

- Warped, melting, hand-drawn lettering
- Intense vibrating complementary colors
- Swirling Art-Nouveau-derived forms
- Kaleidoscopic symmetry

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The warped display font (`--font-display`) is a legibility risk at body sizes — restrict it to headlines/short labels and set all paragraph and form text in `--font-sans` at `--text-base` or larger.
- Vibrating complementary colors are designed to strain the eye on purpose; never place body text directly on `--color-bg`, `--color-vibrate-a`, or `--color-vibrate-b` — always land text on the flatter `--color-surface`/`--color-text` pair and verify with 当前工程的对应校验.
- The melting/asymmetric radii and hover rotate/scale transforms should collapse to a plain border-radius and opacity-only hover under `prefers-reduced-motion: reduce` — rapid shape distortion can trigger discomfort.
- Keep focus rings a single solid, high-contrast color distinct from the vibrating ring so keyboard focus doesn't get lost in the pattern.



### Do

- ✅ Pair every raised surface with the same vibrating-ring + melting-radius combo.
- ✅ Reserve full-saturation complementary pairs for chrome and rings, not body text backgrounds.
- ✅ Let the kaleidoscopic `--swirl-bg` show through on nav/page level, not inside dense content blocks.

### Don't

- ❌ Set body copy in the warped display font.
- ❌ Stack more than two vibrating rings on one element — it turns into flicker.
- ❌ Use perfectly round or perfectly square corners anywhere; it breaks the "melting" illusion.

### Don't confuse this with…

*Commonly confused neighbors:* art-nouveau, op-art, vaporwave.

vs art-nouveau: art-nouveau's curves are botanical and restrained in color; psychedelic pushes the same whiplash line into full-saturation vibration and hand-lettered distortion. vs op-art: op-art achieves its buzz through geometric black/white or monochrome pattern precision; psychedelic gets there through loose, organic color clash instead of grid precision. vs vaporwave: vaporwave is a cool-toned, nostalgic pastel/neon 1980s-90s digital pastiche; psychedelic is warm, hand-drawn, and rooted in 1960s poster printing.
