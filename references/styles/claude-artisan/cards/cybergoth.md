# Cybergoth

Slug：`cybergoth`｜分类：亚文化与情绪｜上游年代：1990s–2010s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/cybergoth.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Black + toxic neon (green, UV pink)
- Industrial, PVC, goggles, dreads
- Rave energy meets goth darkness
- Aggressive, futuristic

- 英文别名：cyber goth, rivethead-adjacent
- 上游所列来源：Goth + rave + industrial fusion.
- 上游参考例：Early-2000s industrial/rave scene.（识别线索，不表示已实看或获资产授权）
- 易混风格：[cyberpunk](cyberpunk.md)、[goth](goth.md)、[acid-graphics](acid-graphics.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#08070a",
    "surface": "#131018",
    "surface-strong": "#1c1724",
    "border": "#3a2f47",
    "text": "#f1e9ff",
    "text-muted": "#b9a9d6",
    "primary": "#b6ff1a",
    "accent": "#ff2fd0",
    "uv": "#33f0ff",
    "toxic-glow": "rgba(182, 255, 26, 0.35)"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 6px var(--color-toxic-glow)",
    "md": "0 0 16px var(--color-toxic-glow), 0 4px 12px rgba(0,0,0,0.6)",
    "lg": "0 0 32px var(--color-toxic-glow), 0 8px 24px rgba(0,0,0,0.7)"
  },
  "font": {
    "sans": "'Rubik', 'Eurostile', system-ui, sans-serif",
    "display": "'Orbitron', 'Rubik', sans-serif",
    "mono": "'Share Tech Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.7, 0, 0.3, 1)"
  },
  "extra": {
    "neon-edge": "1px solid var(--color-primary)",
    "hazard-stripe": "repeating-linear-gradient(45deg, var(--color-accent) 0 6px, transparent 6px 12px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A toxic acid-green `--neon-edge` outline (1px, saturated, always visible not just on hover) rings every interactive surface, radiating a `--color-toxic-glow` shadow instead of a soft drop shadow. A diagonal `--hazard-stripe` (UV pink repeating stripe) marks anything that needs industrial "caution" energy. Black stays the base, but instead of goth's restrained gold accent, this is aggressive, saturated, rave-lit neon.



### Defining traits

- Black + toxic neon (green, UV pink)
- Industrial, PVC, goggles, dreads
- Rave energy meets goth darkness
- Aggressive, futuristic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Acid-green `--color-primary` and UV-pink `--color-accent` on near-black pass contrast well for large text but should still be verified with 当前工程的对应校验 for smaller UI labels — glow effects can visually flatter a combination that measures poorly.
- The signature glow shadows (`--shadow-sm/md/lg`) are decorative, not a substitute for a real focus outline — pair every focus-visible state with a solid, high-contrast outline in addition to the glow.
- Rapid neon pulse/flicker motion (common in cybergoth references) is a photosensitivity risk — cap any flicker/strobe effect and provide a static fallback under `prefers-reduced-motion`.



### Do

- ✅ Keep the neon glow reserved for interactive/active elements so it reads as energy, not wallpaper.
- ✅ Use `--hazard-stripe` sparingly as a warning/accent motif, not a general background texture.
- ✅ Pair the acid-green primary with UV-pink and cyan accents for the full toxic-rave palette — don't collapse to one neon color.

### Don't

- ❌ Soften the neon glow into a gentle pastel — the aggression is the point.
- ❌ Use smooth, gentle easing curves — cybergoth motion should feel mechanical/industrial, not bouncy or soft.
- ❌ Rely on glow alone for focus indication — always add a solid outline too.

### Don't confuse this with…

*Commonly confused neighbors:* cyberpunk, goth, acid-graphics.
