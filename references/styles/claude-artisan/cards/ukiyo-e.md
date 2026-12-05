# Ukiyo-e

Slug：`ukiyo-e`｜分类：历史平面设计｜上游年代：1603–1868

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/ukiyo-e.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Flat areas of color with bold outlines
- Woodblock print texture and registration
- Nature, waves, Mt Fuji, everyday life
- Asymmetric balance, negative space

- 英文别名：Japanese woodblock, floating world
- 上游所列来源：Edo-period Japan (Hokusai, Hiroshige).
- 上游参考例：Hokusai 'Great Wave off Kanagawa'.（识别线索，不表示已实看或获资产授权）
- 易混风格：[japandi](japandi.md)、[comic](comic.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#eee3c8",
    "surface": "#f6ecd2",
    "surface-strong": "#e6d7ac",
    "border": "#1c1a15",
    "text": "#1c1a15",
    "text-muted": "#4a4736",
    "primary": "#1d4e89",
    "accent": "#b23a2e",
    "wave": "#2f6f8f"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "2px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "2px 2px 0 rgba(28,26,21,0.15)",
    "md": "4px 4px 0 rgba(28,26,21,0.18)",
    "lg": "6px 6px 0 rgba(28,26,21,0.22)"
  },
  "font": {
    "sans": "'Zen Old Mincho', 'Noto Serif JP', 'Georgia', serif",
    "display": "'Zen Old Mincho', 'Shippori Mincho', serif",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)",
    "keyline": "2.5px solid var(--color-border)",
    "seal-stamp": "var(--color-accent)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A bold, flat black key-line (`--keyline: 2.5px solid var(--color-border)`) wraps every surface with no soft shadow underneath it — the woodblock registration line that held each flat color area in place. A small vermillion "seal" square, echoing the artist's chop mark, appears in a corner of the nav and every card. Color stays in flat, unmodulated fields (indigo `--color-primary`, ochre `--color-bg`, vermillion `--color-accent`) rather than gradients, and layout leans on generous negative space rather than dense grids, in keeping with ukiyo-e's asymmetric compositional balance.



### Defining traits

- Flat areas of color with bold outlines
- Woodblock print texture and registration
- Nature, waves, Mt Fuji, everyday life
- Asymmetric balance, negative space

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Flat color-on-color fields (indigo text on ochre, vermillion on cream) can sit right at the contrast edge — verify every combination with 当前工程的对应校验, not just the darkest text color.
- Generous negative space is core to the aesthetic, but don't let it push primary actions below the fold or out of a predictable reading order — asymmetry should guide the eye, not hide controls.
- The seal-stamp accent must never be the *only* signal for state (e.g. "new" or "selected") — pair it with text or an icon for colorblind users.



### Do

- ✅ Keep every color area flat — no gradients, no soft shadows, only the hard keyline.
- ✅ Reserve vermillion (`--seal-stamp`) for small accent marks, never large fills.
- ✅ Let compositions breathe with asymmetric negative space rather than centered symmetry.

### Don't

- ❌ Blur the `--keyline` border or its offset shadow — both must stay crisp and flat.
- ❌ Fill large areas with the accent vermillion — it belongs on stamps and small badges only.
- ❌ Center every layout symmetrically — it fights the style's asymmetric-balance trait.

### Don't confuse this with…

*Commonly confused neighbors:* japandi, comic.
