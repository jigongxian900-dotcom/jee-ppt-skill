# Android Holo

Slug：`android-holo`｜分类：扁平与平台系统｜上游年代：2011–2014

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/android-holo.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Near-black backgrounds, minimal flat chrome
- Single glowing cyan/holo-blue accent for all interactive highlights
- Thin geometric condensed sans type, often uppercase labels
- Glow (not shadow) substitutes for elevation

- 英文别名：Holo, Honeycomb UI, Ice Cream Sandwich UI
- 上游所列来源：Google's Android 3.0 Honeycomb (2011); carried through Ice Cream Sandwich and Jelly Bean until Material Design replaced it in 2014.
- 上游参考例：Android 3.0-4.4 stock UI; Google Now on Jelly Bean; Holo Light/Dark system themes.（识别线索，不表示已实看或获资产授权）
- 易混风格：[material-design](material-design.md)、[material-design-3](material-design-3.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#000000",
    "surface": "#0c0f10",
    "surface-2": "#171b1c",
    "text": "#e8f7fa",
    "text-muted": "#8a9a9d",
    "primary": "#33b5e5",
    "primary-bright": "#8fdce8",
    "divider": "#2a2f30",
    "danger": "#ff4444"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "2px",
    "pill": "999px"
  },
  "shadow": {
    "glow": "0 0 8px rgba(51,181,229,0.55), 0 0 1px rgba(51,181,229,0.9)",
    "glow-strong": "0 0 16px rgba(51,181,229,0.75), 0 0 2px rgba(143,220,232,0.9)"
  },
  "blur": {},
  "font": {
    "sans": "'Roboto Condensed', 'Droid Sans', 'Helvetica Neue', Arial, sans-serif",
    "display": "'Roboto Condensed', 'Droid Sans', sans-serif",
    "mono": "'Droid Sans Mono', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.6875rem",
    "sm": "0.8125rem",
    "base": "0.9375rem",
    "lg": "1.0625rem",
    "xl": "1.25rem",
    "2xl": "1.5rem",
    "3xl": "2rem",
    "4xl": "2.75rem",
    "5xl": "3.5rem"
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
    "standard": "linear"
  },
  "extra": {
    "holo-underline": "linear-gradient(90deg, transparent, #33b5e5, transparent)",
    "bg-image": "none"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A near-black canvas with almost no chrome, lit by exactly one accent: the glowing cyan-blue "holo" highlight (`#33b5e5` family). Every interactive state — focus, selection, active tab, checked toggle, pressed button — expresses itself as that single glow, never as a tonal fill or a drop shadow. Elevation doesn't exist as a concept; hierarchy comes from thin dividers, uppercase micro-labels, and generous negative space.



### Defining traits

- Near-black backgrounds (`#000`–`#0c0f10`), almost no surface elevation
- A single glowing cyan/holo-blue accent for all interactive highlights
- Thin geometric condensed sans type (Roboto Condensed), often uppercase for labels
- Flat chrome: 1–2px hairline dividers instead of cards or shadows
- Glow (`box-shadow` with blur, zero spread darkness) substitutes for elevation

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Body text `#e8f7fa` on background `#000000` measures 19.12:1 — comfortably AA/AAA; verify with 当前工程的对应校验 before shipping any lighter substitution.
- The single accent color (`#33b5e5`) is relied on for every interactive state — never use color alone to convey it; pair the cyan glow with a border, underline, or icon change so colorblind users aren't dependent on hue.
- Glow shadows must not be the only focus indicator on non-text controls; keep a visible border/underline change alongside the glow so the state survives at low blur-rendering fidelity (some browsers/printers flatten box-shadow blur).
- Uppercase micro-labels reduce legibility for longer strings — keep uppercase to short single words/labels, never full sentences.



### Do

- ✅ Keep the palette to near-black + one cyan accent — resist adding a second "accent" color.
- ✅ Use hairline dividers and glow, never card shadows or filled tonal surfaces, to express structure.
- ✅ Keep type condensed, geometric, and often uppercase for labels/tabs.

### Don't

- ❌ Add tonal surface containers or elevation shadows — that's Material Design's vocabulary, not Holo's.
- ❌ Introduce a second saturated accent color — Holo is famously monochrome-plus-cyan.
- ❌ Use spring/bounce motion — Holo transitions are linear and instantaneous, not expressive easing.

### Don't confuse this with…

*Commonly confused neighbors:* material-design, material-design-3.
