# Coquette

Slug：`coquette`｜分类：亚文化与情绪｜上游年代：2022–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/coquette.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Soft pinks, cream, lace, ribbon bows
- Delicate serif/script type
- Vintage romance, pearls, ballet
- Dainty, flirtatious, nostalgic

- 英文别名：coquettecore, balletcore-adjacent
- 上游所列来源：Hyper-feminine bows-and-lace aesthetic.
- 上游参考例：Coquette TikTok; Lana Del Rey-adjacent moodboards.（识别线索，不表示已实看或获资产授权）
- 易混风格：[barbiecore](barbiecore.md)、[light-academia](light-academia.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fdf1f3",
    "surface": "#fffafb",
    "surface-strong": "#fbe4e9",
    "border": "#e8b6c3",
    "text": "#5c2a37",
    "text-muted": "#8a5a67",
    "primary": "#d6486a",
    "accent": "#c98fae",
    "lace": "rgba(232, 182, 195, 0.55)"
  },
  "radius": {
    "sm": "8px",
    "md": "14px",
    "lg": "22px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(92, 42, 55, 0.10)",
    "md": "0 6px 18px rgba(92, 42, 55, 0.14)",
    "lg": "0 12px 30px rgba(92, 42, 55, 0.16)"
  },
  "font": {
    "sans": "'Poppins', system-ui, -apple-system, sans-serif",
    "display": "'Playfair Display', 'Cormorant Garamond', Georgia, serif",
    "script": "'Dancing Script', cursive",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)",
    "entrance": "cubic-bezier(0, 0, 0.2, 1)",
    "exit": "cubic-bezier(0.4, 0, 1, 1)"
  },
  "extra": {
    "lace-border": "2px dotted var(--color-border)",
    "ribbon-underline": "linear-gradient(90deg, var(--color-primary), var(--color-accent))"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A dotted "lace" border (`--lace-border: 2px dotted var(--color-border)`) rimming cards and inputs, paired with a rose-pink-to-mauve `--ribbon-underline` gradient that traces beneath headings like a satin ribbon, all set on a blush-cream field with a decorative script accent font reserved for flourish moments only.



### Defining traits

- Soft pinks, cream, lace, ribbon bows
- Delicate serif/script type
- Vintage romance, pearls, ballet
- Dainty, flirtatious, nostalgic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--font-script` (Dancing Script) must be reserved for short decorative flourishes only — never body copy, form labels, button text, or table headers, where it is genuinely hard to read.
- Blush-on-blush pairings (`--color-text-muted` on `--color-surface-strong`) need explicit verification with 当前工程的对应校验 — the palette is intentionally soft and can easily slip below 4.5:1.
- Dotted `--lace-border` at 2px can be too thin/faint as the sole focus indicator — pair focus states with a solid `--color-primary` outline in addition to the lace styling.



### Do

- ✅ Use the dotted lace border consistently on cards, inputs, and modals as the connective visual thread.
- ✅ Keep `--font-script` to logotype, section labels, or a single pull-quote per page.
- ✅ Let the ribbon-gradient underline mark "active/selected" state so it earns its decorative role functionally.

### Don't

- ❌ Set entire paragraphs or nav labels in script font.
- ❌ Overload every corner with bows/lace motifs — one or two well-placed details read as intentional, ten reads as clutter.
- ❌ Use harsh black shadows — every shadow should carry the warm rose-brown tint from `--color-text`.

### Don't confuse this with…

*Commonly confused neighbors:* barbiecore, light-academia.
