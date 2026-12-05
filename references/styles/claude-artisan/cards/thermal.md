# Thermal / Infrared

Slug：`thermal`｜分类：纹理、材料与渲染｜上游年代：2020s aesthetic use

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/thermal.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Heat-map gradient (black-purple-red-yellow-white)
- Glowing edges, body-heat blobs
- Sci-fi surveillance vibe
- High-tech, eerie

- 英文别名：heatmap aesthetic, thermal cam
- 上游所列来源：Thermal-camera color mapping as style.
- 上游参考例：Sci-fi/security UI motifs; experimental fashion.（识别线索，不表示已实看或获资产授权）
- 易混风格：[holographic](holographic.md)、[cyberpunk](cyberpunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0a0014",
    "surface": "#1a0a2e",
    "surface-strong": "#26123f",
    "border": "#5b1a6b",
    "text": "#f5f0e8",
    "text-muted": "#c9a8d9",
    "primary": "#ff6a1a",
    "accent": "#ffd23f",
    "heat-cold": "#3a0ca3"
  },
  "radius": {
    "sm": "4px",
    "md": "8px",
    "lg": "14px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 8px rgba(255,106,26,0.25)",
    "md": "0 0 24px rgba(255,106,26,0.35)",
    "lg": "0 0 48px rgba(255,106,26,0.45)"
  },
  "font": {
    "sans": "'Rajdhani', 'Barlow Condensed', system-ui, sans-serif",
    "display": "'Rajdhani', 'Oswald', sans-serif",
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
    "heat-ramp": "linear-gradient(90deg, #0a0014 0%, #3a0ca3 30%, #ff1a4a 55%, #ff6a1a 75%, #ffd23f 90%, #fff8e7 100%)",
    "heat-glow-edge": "linear-gradient(90deg, var(--color-heat-cold), var(--color-primary), var(--color-accent))"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every state and every emphasis surface is mapped onto the same black→purple→red→orange→yellow→white heat ramp (`--heat-ramp`) instead of a conventional color palette, and interactive/active elements get a soft radial glow (`--shadow-md`/`--shadow-lg` using `rgba(255,106,26,…)`) that mimics an infrared bloom around a warm body against a cold background.



### Defining traits

- Heat-map gradient (black-purple-red-yellow-white)
- Glowing edges, body-heat blobs
- Sci-fi surveillance vibe
- High-tech, eerie

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Never encode meaning by hue alone on the heat ramp — purple-vs-red-vs-yellow distinctions fail for color-blind users, so pair heat-mapped values with a label, icon, or numeric readout.
- Glow-heavy `--shadow-md`/`--shadow-lg` effects can bloom over adjacent text; keep body copy on flat `--color-surface` panels away from the glow radius.
- The condensed `--font-sans` (Rajdhani/Barlow Condensed) is legible at display sizes but tightens at small sizes — bump tracking or size for body text and verify contrast of `--color-text-muted` on `--color-bg`.



### Do

- ✅ Map data/state to the full `--heat-ramp`, not just two colors.
- ✅ Keep the base UI cold/dark so warm accents read as genuinely "hot".
- ✅ Pair every heat-mapped color cue with a text/numeric fallback.

### Don't

- ❌ Use the heat ramp as decoration on everything — reserve it for meaningful emphasis or data.
- ❌ Let glow blur spill across body text.
- ❌ Mix in unrelated saturated hues (blues/greens) outside the ramp.

### Don't confuse this with…

*Commonly confused neighbors:* holographic, cyberpunk.
