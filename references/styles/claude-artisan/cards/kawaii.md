# Kawaii

Slug：`kawaii`｜分类：亚文化与情绪｜上游年代：1970s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/kawaii.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Round soft characters, big eyes
- Pastel pinks and candy colors
- Chubby friendly mascots
- Sweet, playful, wholesome

- 英文别名：cute Japanese, chibi
- 上游所列来源：Japanese 'cute culture' (Sanrio).
- 上游参考例：Hello Kitty; Pusheen; Japanese packaging.（识别线索，不表示已实看或获资产授权）
- 易混风格：[kidcore](kidcore.md)、[claymorphism](claymorphism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fff0f6",
    "surface": "#ffffff",
    "surface-strong": "#ffe1ec",
    "border": "#ffb6d5",
    "text": "#6b2447",
    "text-muted": "#a45b82",
    "primary": "#ff6fa5",
    "accent": "#7fd8e8",
    "candy": "#ffd166"
  },
  "radius": {
    "sm": "12px",
    "md": "20px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(255,111,165,0.25)",
    "md": "0 6px 18px rgba(255,111,165,0.30)",
    "lg": "0 12px 32px rgba(255,111,165,0.32)"
  },
  "font": {
    "sans": "'Baloo 2', 'Quicksand', system-ui, sans-serif",
    "display": "'Baloo 2', 'Fredoka', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)"
  },
  "extra": {
    "dots": "radial-gradient(circle at 10px 10px, rgba(255,111,165,0.14) 2.5px, transparent 2.5px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Everything is chubby and huggable: extreme border-radius (`--radius-lg: 28px`) on surfaces sized only slightly larger than their content, a candy-pink/sky-blue/yellow palette, and a soft polka-dot texture (`radial-gradient` dots) behind hero sections that reads as printed candy wrapping. Shadows are tinted pink, not neutral gray, so even elevation feels sweet.



### Defining traits

- Round soft characters, big eyes
- Pastel pinks and candy colors
- Chubby friendly mascots
- Sweet, playful, wholesome

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Pastel-on-pastel text (`--color-text-muted` on `--color-surface-strong`) is a common kawaii trap — verify every muted-text pairing with 当前工程的对应校验, not just the primary text color.
- The bouncy overshoot easing (`--ease-standard`) must respect `prefers-reduced-motion: reduce` — fall back to a simple opacity/scale fade with no overshoot.
- Keep body copy on `--font-sans` at full `--text-base` size; rounded display fonts (`--font-display`) lose legibility fast below 16px, so never use them for paragraph text.



### Do

- ✅ Push border-radius as large as the component's size allows — the roundness is non-negotiable.
- ✅ Tint every shadow with the primary pink rather than neutral gray/black.
- ✅ Keep the palette to 3–4 candy colors max — more starts to look chaotic instead of curated-cute.

### Don't

- ❌ Use sharp corners or neutral gray shadows anywhere — it instantly kills the "soft toy" feel.
- ❌ Overload dense data tables with dots/pastels — reserve texture for hero/marketing surfaces.
- ❌ Use saturated primary pink for large text blocks; keep saturated color to accents and fills only.

### Don't confuse this with…

*Commonly confused neighbors:* kidcore, claymorphism.
