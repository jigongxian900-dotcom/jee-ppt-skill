# Zen / Wabi-Sabi / Ma

Slug：`zen-wabisabi`｜分类：极简、编辑与有机｜上游年代：Traditional Japanese → modern

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/zen-wabisabi.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Embraces imperfection, age, asymmetry
- Generous negative space ('ma')
- Muted natural, earthen tones
- Calm, contemplative, handmade

- 英文别名：wabi-sabi, ma, Japanese minimalism
- 上游所列来源：Japanese aesthetics of imperfection (wabi-sabi) and negative space (ma).
- 上游参考例：Traditional tea-ceremony aesthetics; MUJI.（识别线索，不表示已实看或获资产授权）
- 易混风格：[japandi](japandi.md)、[minimalism](minimalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f2ede4",
    "surface": "#e9e1d2",
    "surface-strong": "#ded2ba",
    "border": "#c9bea9",
    "text": "#33302a",
    "text-muted": "#71685c",
    "primary": "#7a4f36",
    "accent": "#566349",
    "ink": "#4a4740"
  },
  "radius": {
    "sm": "3px",
    "md": "10px",
    "lg": "18px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(51, 48, 42, 0.08)",
    "md": "0 3px 10px rgba(51, 48, 42, 0.10)",
    "lg": "0 6px 20px rgba(51, 48, 42, 0.12)",
    "none": "none"
  },
  "font": {
    "sans": "'Shippori Mincho', 'Noto Serif JP', 'Iowan Old Style', Georgia, serif",
    "display": "'Shippori Mincho', serif",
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
    "1": "6px",
    "2": "12px",
    "3": "18px",
    "4": "28px",
    "6": "40px",
    "8": "56px",
    "12": "80px",
    "16": "112px",
    "24": "160px"
  },
  "ease": {
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)",
    "entrance": "cubic-bezier(0, 0, 0.2, 1)",
    "exit": "cubic-bezier(0.4, 0, 1, 1)",
    "organic-radius": "22px 6px 26px 4px / 14px 20px 8px 24px",
    "organic-radius-inverse": "6px 22px 4px 26px / 20px 14px 24px 8px",
    "hairline-crack": "1px solid var(--color-border)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Layout is built around `ma` — deliberate, oversized negative space using a stretched spacing scale (`--space-4` is 28px here, not 16px; `--space-24` reaches 160px) so single elements sit alone in a field of quiet. Container edges use `--organic-radius`/`--organic-radius-inverse` — asymmetric, hand-imperfect corner values instead of a uniform radius — and elevation is nearly absent (`--shadow-none` exists as a token, used more than the sm/md/lg set) because depth here comes from spacing and tone, not shadow.



### Defining traits

- Embraces imperfection, age, asymmetry
- Generous negative space ('ma')
- Muted natural, earthen tones
- Calm, contemplative, handmade

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text-muted` (#71685c) on `--color-surface` (#e9e1d2) is a deliberately quiet pairing — verify it clears 4.5:1 for body copy and reserve anything lower-contrast for decorative labels only.
- The near-absence of borders/shadows (`--shadow-none`) means focus states need an explicit, visible treatment — use a solid 2px `--color-primary` outline; don't rely on ambient elevation cues that don't exist here.
- Slow multi-second animations (the breathing loading dot, fade-only transitions) must still complete or be replaceable with a static state under `prefers-reduced-motion: reduce`.



### Do

- ✅ Let single elements occupy generous empty space — resist the instinct to fill the viewport.
- ✅ Vary corner treatments slightly (`--organic-radius` vs `--organic-radius-inverse`) between sibling containers.
- ✅ Keep motion slow and fade-based, never bouncy or snappy.

### Don't

- ❌ Add shadows or borders to compensate for "flatness" — the calm comes from restraint, not more chrome.
- ❌ Pack UI density up to fill whitespace; density is the opposite of `ma`.
- ❌ Use pure black or pure white — every surface here is a warm, aged neutral.

### Don't confuse this with…

*Commonly confused neighbors:* japandi, minimalism.
