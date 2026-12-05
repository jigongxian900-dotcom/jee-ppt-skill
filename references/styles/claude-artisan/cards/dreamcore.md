# Dreamcore

Slug：`dreamcore`｜分类：亚文化与情绪｜上游年代：2020–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/dreamcore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Hazy surreal dreamlike scenes
- Nostalgic uncanny imagery
- Soft glow, impossible spaces
- Between comforting and unsettling

- 英文别名：oneiric core
- 上游所列来源：Surreal dream/nostalgia internet aesthetic.
- 上游参考例：Dreamcore compilations.（识别线索，不表示已实看或获资产授权）
- 易混风格：[weirdcore](weirdcore.md)、[liminal-spaces](liminal-spaces.md)、[dreampunk](dreampunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f3e9f7",
    "surface": "#fdf6ff",
    "surface-strong": "#ecd9f2",
    "border": "#d9b8e8",
    "text": "#3a1f4d",
    "text-muted": "#6d4a80",
    "primary": "#c04fd6",
    "accent": "#f4c96b",
    "glow": "#ffe9a8"
  },
  "radius": {
    "sm": "10px",
    "md": "18px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 10px rgba(150, 70, 170, 0.14)",
    "md": "0 8px 28px rgba(150, 70, 170, 0.20)",
    "lg": "0 20px 50px rgba(150, 70, 170, 0.26)",
    "glow": "0 0 32px rgba(255, 233, 168, 0.55)"
  },
  "font": {
    "sans": "'Quicksand', 'Comic Neue', system-ui, sans-serif",
    "display": "'Cormorant Garamond', 'Playfair Display', serif",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  },
  "extra": {
    "glow-ring": "0 0 0 6px rgba(255, 233, 168, 0.35)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A hazy lavender-and-lilac field where every raised surface carries a warm, buttery `--color-glow` halo (`--shadow-glow: 0 0 32px rgba(255,233,168,0.55)`) that feels like light bleeding through fog — nothing has a hard edge, and generous soft-purple shadows (`0 8px 28px rgba(150,70,170,0.20)`) keep surfaces floating rather than sitting.



### Defining traits

- Hazy surreal dreamlike scenes
- Nostalgic uncanny imagery
- Soft glow, impossible spaces
- Between comforting and unsettling

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text-muted` on `--color-bg` is a lavender-on-lavender pairing — verify with 当前工程的对应校验 and darken muted text if it fails, even though it slightly dulls the haze.
- Glow effects (`--shadow-glow`, `--glow-ring`) must never be the *only* focus indicator — pair them with a crisp 2px outline in `--color-text` for keyboard users, since soft glows are easy to miss.
- This style pairs a serif display font with a rounded sans body font — keep the serif to headlines only so body copy stays highly legible.



### Do

- ✅ Let glow bleed asymmetrically from one edge/corner rather than centering it — it feels more like ambient dream-light.
- ✅ Keep the palette narrow: lavender/lilac base, gold glow accent, nothing else competing.
- ✅ Slow down transitions (400ms+) to match the woozy, unhurried mood.

### Don't

- ❌ Add sharp black shadows or hard borders — they snap the illusion back to "normal app."
- ❌ Overuse the glow on every element at once; reserve it for 1–2 focal points per screen.
- ❌ Use saturated primary colors outside the lavender/gold pairing — it breaks the hazy palette.

### Don't confuse this with…

*Commonly confused neighbors:* weirdcore, liminal-spaces, dreampunk.
