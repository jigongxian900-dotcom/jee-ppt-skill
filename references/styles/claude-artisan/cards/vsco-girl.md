# VSCO Girl

Slug：`vsco-girl`｜分类：亚文化与情绪｜上游年代：2019

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/vsco-girl.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Faded warm film-filter photos
- Scrunchies, Hydro Flasks, seashells
- Beige/teal beachy palette
- Casual, sunny, laid-back

- 英文别名：2019 aesthetic, soft summer
- 上游所列来源：Summer-2019 teen aesthetic (named after VSCO app).
- 上游参考例：2019 VSCO/TikTok trend.（识别线索，不表示已实看或获资产授权）
- 易混风格：[nostalgiacore](nostalgiacore.md)、[cottagecore](cottagecore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f3ece1",
    "surface": "#fbf7f0",
    "surface-strong": "#ece2d0",
    "border": "#d8c9ae",
    "text": "#4a4038",
    "text-muted": "#8a7c68",
    "primary": "#6fa8a3",
    "accent": "#e8a598",
    "shell": "#f0d9c0"
  },
  "radius": {
    "sm": "10px",
    "md": "18px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(74,64,56,0.08)",
    "md": "0 6px 18px rgba(74,64,56,0.12)",
    "lg": "0 12px 32px rgba(74,64,56,0.15)"
  },
  "font": {
    "sans": "'Poppins', 'Segoe UI', sans-serif",
    "display": "'Caveat', 'Poppins', cursive",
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
    "standard": "cubic-bezier(0.3, 0, 0.2, 1)"
  },
  "extra": {
    "faded-wash": "linear-gradient(135deg, rgba(255,255,255,0.5), rgba(232,165,152,0.15))",
    "scrunchie-underline": "3px dashed var(--color-accent)",
    "film-grain-opacity": "0.05"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A faded warm-film wash (`--faded-wash`) with a low-opacity grain overlay (`--film-grain-opacity: 0.05`) sits over every image/hero surface, and a hand-lettered scrunchie-style dashed underline (`--scrunchie-underline`) marks headings and links — the whole thing reads like an oversaturated beach photo run through a washed-out VSCO filter.



### Defining traits

- Faded warm film-filter photos
- Scrunchies, Hydro Flasks, seashells
- Beige/teal beachy palette
- Casual, sunny, laid-back

### Accessibility corrections (required)

- `--film-grain-opacity` noise overlays must sit below text layers and stay under ~0.06 opacity or they measurably reduce text contrast — verify with 当前工程的对应校验 on real composited values.
- `--color-text-muted` (#8a7c68) on `--color-bg` (#f3ece1) is a warm-on-warm low-contrast pairing — check it explicitly, don't assume the "faded" look is fine for body copy.
- The dashed scrunchie underline is decorative, not a focus indicator — pair links/buttons with a solid `--color-primary` focus outline.



### Do

- ✅ Apply the faded wash consistently to photographic/hero surfaces, not to every UI chrome element.
- ✅ Keep the palette to warm beige, teal, and coral blush — the "beachy" triad is the whole story.
- ✅ Use the scrunchie dashed underline as a recurring, recognizable accent motif on headings/active states.

### Don't

- ❌ Don't let the film grain overlay sit at a strength that dulls text contrast.
- ❌ Don't oversaturate colors — the entire point is a washed-out, faded palette.
- ❌ Don't mix in cool blues/greys; VSCO girl stays warm beige and beach teal, not corporate cool tones.

### Don't confuse this with…

*Commonly confused neighbors:* nostalgiacore, cottagecore.
