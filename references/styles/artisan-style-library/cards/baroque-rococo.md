# Baroque / Rococo

Slug：`baroque-rococo`｜分类：历史平面设计｜上游年代：1600–1780

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/baroque-rococo.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Lavish ornament, scrollwork, gilding
- Dramatic light/shadow (Baroque) or pastel frivolity (Rococo)
- Curved cartouches and flourishes
- Opulent, theatrical, aristocratic

- 英文别名：baroque, rococo, ornate classical
- 上游所列来源：European Baroque (17th c.) and Rococo (18th c.).
- 上游参考例：Versailles interiors; Fragonard paintings.（识别线索，不表示已实看或获资产授权）
- 易混风格：[victorian](victorian.md)、[grandmillennial](grandmillennial.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#2a1116",
    "surface": "#3a1a20",
    "surface-strong": "#4a232b",
    "border": "#c9a24b",
    "text": "#f3e6d0",
    "text-muted": "#d8bfa0",
    "primary": "#8c1c2b",
    "accent": "#c9a24b"
  },
  "radius": {
    "sm": "6px",
    "md": "14px",
    "lg": "34px 8px 34px 8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(0,0,0,0.4)",
    "md": "0 10px 24px rgba(0,0,0,0.5)",
    "lg": "0 22px 48px rgba(0,0,0,0.6)",
    "inset-gilt": "inset 0 0 0 1px rgba(201,162,75,0.5)"
  },
  "font": {
    "sans": "'Cormorant Garamond', 'EB Garamond', Georgia, serif",
    "display": "'Cinzel Decorative', 'Playfair Display', Georgia, serif",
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
    "gilt-frame": "3px double var(--color-accent)",
    "gilt-glow": "linear-gradient(180deg, rgba(201,162,75,0.18), transparent 40%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A gilded double-line border (`--gilt-frame: 3px double var(--color-accent)`) with a soft top-down gold glow (`--gilt-glow`) behind it — the CSS equivalent of gilt molding catching candlelight on a dark aristocratic wall panel. Radii are asymmetric cartouche curves (`--radius-lg: 34px 8px 34px 8px`) rather than uniform rounding, echoing carved scrollwork frames. The palette stays dark and saturated (deep wine `--color-bg`, crimson `--color-primary`) for the Baroque half of the name; if a project wants the lighter Rococo mood, swap `--color-bg`/`--color-surface` toward pastel while keeping the gilt-frame device untouched — the ornament is what carries the era, not the value of the background.



### Defining traits

- Lavish ornament, scrollwork, gilding
- Dramatic light/shadow (Baroque) or pastel frivolity (Rococo)
- Curved cartouches and flourishes
- Opulent, theatrical, aristocratic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Gold-on-dark-wine (`--color-accent` on `--color-bg`/`--color-surface`) is a decorative border color, not a body text color — body copy stays on `--color-text` (near-white) for contrast; verify with 当前工程的对应校验 before using gold for any text larger than a label.
- The dramatic Baroque chiaroscuro shadows (`--shadow-lg`) can make dark-on-dark text nearly invisible at the shadow's edge — keep a minimum-contrast floor and don't let card content bleed past its padded safe area.
- Asymmetric cartouche radii (`--radius-lg`) can visually clip corner content (icons, close buttons) — inset interactive elements enough that the curve never crosses a tap target.
- If adapting toward the lighter Rococo palette (pastels), re-run 当前工程的对应校验 — pastel-on-pastel is a common Rococo failure mode even though the gilt-frame border stays legible.



### Do

- ✅ Pair `--gilt-frame` with `--gilt-glow` every time — the border alone reads flat without the light wash behind it.
- ✅ Reserve the asymmetric cartouche radius (`--radius-lg`) for hero cards/modals, not small controls.
- ✅ Keep body text on `--color-text`, saving gold for borders, glows, and short labels.

### Don't

- ❌ Use a single solid border where `double` gilt-frame is called for — the double line is what reads as molding.
- ❌ Apply the asymmetric cartouche radius uniformly to every button — it's a hero-surface device, not a default.
- ❌ Flatten the shadows to a single soft blur — Baroque needs the layered `--shadow-lg` + `--shadow-inset-gilt` for its theatrical depth.

### Don't confuse this with…

*Commonly confused neighbors:* victorian, grandmillennial.
