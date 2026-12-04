# Dark Mode

Slug：`dark-mode`｜分类：极简、编辑与有机｜上游年代：2018–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/dark-mode.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dark neutral backgrounds (#0d0d12-ish, not pure black)
- Desaturated accent colors to avoid vibration
- Elevation via lighter surfaces, not shadow
- Reduced eye strain, OLED-friendly

- 英文别名：dark theme, night mode
- 上游所列来源：Mainstreamed by iOS/Android/macOS dark themes (2018–2019).
- 上游参考例：System dark modes; Linear; developer tools.（识别线索，不表示已实看或获资产授权）
- 易混风格：[minimalism](minimalism.md)、[bento-grid](bento-grid.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0c0c10",
    "surface": "#16161c",
    "surface-strong": "#1e1e26",
    "border": "rgba(255,255,255,0.09)",
    "text": "#e8e8ec",
    "text-muted": "#9a9aa5",
    "primary": "#7c9cff",
    "accent": "#7fd9c4"
  },
  "radius": {
    "sm": "0 1px 2px rgba(0,0,0,0.4)",
    "md": "0 4px 10px rgba(0,0,0,0.45)",
    "lg": "0 12px 28px rgba(0,0,0,0.5)",
    "pill": "999px"
  },
  "font": {
    "sans": "'Inter', -apple-system, system-ui, sans-serif",
    "display": "'Inter', system-ui, sans-serif",
    "mono": "'JetBrains Mono', ui-monospace, monospace"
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
    "elevation-0": "var(--color-bg)",
    "elevation-1": "var(--color-surface)",
    "elevation-2": "var(--color-surface-strong)",
    "elevation-3": "#26262f"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Elevation is communicated by *tint*, not shadow: a four-step `--elevation-0` through `--elevation-3` scale where each level is a progressively lighter flat white-tint overlay on near-black (`--color-bg` #0c0c10 → `--elevation-3` #26262f), so a raised card is simply a lighter gray rectangle, never a dark box with a black drop shadow. Accent colors (`--color-primary` #7c9cff, `--color-accent` #7fd9c4) are deliberately desaturated pastels — never neon-bright — so nothing vibrates against the dark field, and no surface ever touches pure `#000000`.



### Defining traits

- Dark neutral backgrounds (#0d0d12-ish, not pure black)
- Desaturated accent colors to avoid vibration
- Elevation via lighter surfaces, not shadow
- Reduced eye strain, OLED-friendly

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Body text contrast still needs explicit verification — `--color-text` (#e8e8ec) on `--elevation-0`/`--elevation-1` should exceed 7:1 for comfort at night, and `--color-text-muted` (#9a9aa5) must be checked separately since it's the one most likely to fail on `--elevation-3`.
- Never drop pure black (`#000000`) or pure white (`#ffffff`) into the palette — both cause halation/eye strain against this near-black system; stick to the token set.
- Desaturated accents (`--color-primary`, `--color-accent`) can still fail contrast for small text even though they look "muted enough" — verify explicitly rather than assuming desaturation equals accessible.



### Do

- ✅ Use the `--elevation-0..3` scale consistently for stacking order — never mix elevation-tint with a heavy drop shadow on the same surface.
- ✅ Keep saturated color reserved for primary actions and status; everything else stays in the gray elevation scale.
- ✅ Test every screen at both this dark theme and a light counterpart if the product ships both — dark mode is not just "invert the colors."

### Don't

- ❌ Reuse light-mode shadow values as-is; dark surfaces need much lower shadow opacity or none at all.
- ❌ Use saturated neon accent colors — they vibrate uncomfortably against near-black and undermine the "reduced eye strain" premise.
- ❌ Let borders/dividers use solid opaque grays; keep them as low-opacity white (`rgba(255,255,255,0.09)`) so they scale with any elevation beneath them.

### Don't confuse this with…

*Commonly confused neighbors:* minimalism, bento-grid.
