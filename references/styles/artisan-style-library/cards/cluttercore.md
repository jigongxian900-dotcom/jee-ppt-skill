# Cluttercore

Slug：`cluttercore`｜分类：亚文化与情绪｜上游年代：2020–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/cluttercore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Densely layered objects, books, trinkets
- Warm eclectic clutter, no empty space
- Personal, lived-in, collected
- Comfort in abundance

- 英文别名：more is more decor, maximal cozy
- 上游所列来源：Cozy maximalist embrace of visible stuff.
- 上游参考例：Cluttercore home tours.（识别线索，不表示已实看或获资产授权）
- 易混风格：[maximalism](maximalism.md)、[grandmillennial](grandmillennial.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#e8d9c0",
    "surface": "#fff8ec",
    "surface-strong": "#f4e8d0",
    "border": "#2b1d14",
    "text": "#2b1d14",
    "text-muted": "#5c4632",
    "primary": "#b23a48",
    "accent": "#d99a2b",
    "teal": "#2f6f6a",
    "forest": "#4c7a5e"
  },
  "radius": {
    "sm": "8px",
    "md": "14px",
    "lg": "22px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "2px 2px 0 var(--color-border), 5px 5px 0 rgba(43,29,20,0.15)",
    "md": "3px 3px 0 var(--color-border), 8px 8px 0 rgba(43,29,20,0.15), 12px 12px 0 rgba(43,29,20,0.08)",
    "lg": "4px 4px 0 var(--color-border), 11px 11px 0 rgba(43,29,20,0.16), 18px 18px 0 rgba(43,29,20,0.08)"
  },
  "font": {
    "sans": "'Nunito', 'Poppins', system-ui, sans-serif",
    "display": "'Fraunces', 'DM Serif Display', Georgia, serif",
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
    "standard": "cubic-bezier(0.22, 1, 0.36, 1)",
    "sticker-tilt": "rotate(-4deg)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The stacked-shelf shadow: instead of a single soft blur, every raised surface casts a literal multi-layer offset shadow (`--shadow-md`, `--shadow-lg`) — three hard-edged copies stepping back at increasing distance — the way a pile of books or trinkets reads as depth on a crowded shelf. Each card borrows a different accent from a mismatched curio palette (terracotta primary, ochre, teal, forest) so a page of cards reads like a cabinet of collected objects, not a single branded set, and small badges tilt (`--ease-sticker-tilt`) like stickers pressed onto a journal.



### Defining traits

- Densely layered objects, books, trinkets
- Warm eclectic clutter, no empty space
- Personal, lived-in, collected
- Comfort in abundance

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- With this much visual density, keep body text blocks on a calm, single-color `--color-surface` card — never let paragraph text sit directly on the busy `--color-bg` or overlap another card's shadow stack.
- Rotating badges/tooltips (`--ease-sticker-tilt`) must stay under ~5deg and never apply to body copy — small rotated text quickly becomes unreadable for low-vision users.
- The stacked hard-edge shadows are decorative, not a state signal — hover/active/focus must still change color or add an outline, not rely on shadow depth alone (shadow depth is hard for low-vision users to distinguish).



### Do

- ✅ Vary accent color per card/badge so the page reads as a personal collection, not a template.
- ✅ Keep the stacked-shadow recipe consistent (same offsets, same opacity steps) across every component so the "shelf" material feels unified.
- ✅ Leave a calm reading surface inside every dense card — clutter lives at the edges, not under body text.

### Don't

- ❌ Use a single soft blurred shadow — it undercuts the hard, layered-object read that defines this style.
- ❌ Let every card share the exact same accent color — that's maximalism's uniform loudness, not cluttercore's collected variety.
- ❌ Leave large areas of flat empty space — this style is explicitly anti-minimal.

### Don't confuse this with…

*Commonly confused neighbors:* maximalism, grandmillennial.
