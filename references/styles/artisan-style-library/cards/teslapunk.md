# Teslapunk

Slug：`teslapunk`｜分类：复古未来主义｜上游年代：1890s–1920s (imagined future, revival ongoing)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/teslapunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Crackling blue-white arc-lightning motifs
- Polished copper and brass coil detailing
- Deep midnight-blue backgrounds
- Glowing filament/vacuum-tube light sources; wireless-electrical-future optimism

- 英文别名：electropunk, wireless-age retrofuturism, arc-light futurism
- 上游所列来源：Retrofuturist genre built around Nikola Tesla-era electrical imagining — the turn-of-the-century dream of a 'wireless electrical future' powered by high-voltage coils, arc lightning, and wireless power transmission (Wardenclyffe Tower, the Tesla coil).
- 上游参考例：Tesla's Colorado Springs and Wardenclyffe experiments; period illustrations of induction coils and arc-lightning demonstrations.（识别线索，不表示已实看或获资产授权）
- 易混风格：[atompunk](atompunk.md)、[dieselpunk](dieselpunk.md)、[clockpunk](clockpunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#060b1a",
    "surface": "#0d1830",
    "surface-2": "#142544",
    "text": "#eaf4ff",
    "text-muted": "#9fb8d9",
    "primary": "#4fd8ff",
    "accent": "#d98a3d",
    "brass": "#c9a24b",
    "copper": "#a8622f"
  },
  "radius": {
    "sm": "3px",
    "md": "10px",
    "lg": "22px",
    "pill": "999px"
  },
  "shadow": {
    "arc": "0 0 22px rgba(79,216,255,0.45), 0 8px 22px rgba(0,0,0,0.5)",
    "brass": "0 4px 12px rgba(201,162,75,0.25), inset 0 1px 0 rgba(255,255,255,0.15)"
  },
  "blur": {
    "arc": "12px"
  },
  "font": {
    "sans": "'Cormorant', 'EB Garamond', system-ui, serif",
    "display": "'Cinzel', 'Cormorant', serif",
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
    "standard": "cubic-bezier(0.2, 0.8, 0.3, 1)"
  },
  "extra": {
    "arc-gradient": "radial-gradient(circle at 50% 0%, rgba(79,216,255,0.35), transparent 55%)",
    "brass-trim": "linear-gradient(180deg, #e7c47a 0%, #c9a24b 45%, #8a6a2c 100%)",
    "bg-image": "radial-gradient(140% 100% at 50% -10%, #142544 0%, #060b1a 60%, #030612 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A crackling blue-white arc-lightning glow — feathered, electric, alive — radiating from polished copper and brass coil forms against a deep midnight-blue ground, lit by warm glowing filament/vacuum-tube lamps: turn-of-the-century optimism about a wireless electrical future, not a dieselpunk engine or a clockpunk gear.



### Defining traits

- Crackling blue-white arc-lightning motifs
- Polished copper and brass coil detailing
- Deep midnight-blue backgrounds
- Glowing filament/vacuum-tube light sources; wireless-electrical-future optimism

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text` (#eaf4ff) on `--color-bg` (#060b1a) is pale blue-white on near-black midnight blue — passes AA with a very wide margin; verify with 当前工程的对应校验.
- `--color-text-muted` (#9fb8d9) stays readable against `--color-surface`/`--color-surface-2` — re-check if either surface tone is lightened.
- Arc-glow shadows must never substitute for text contrast — keep body text on the flat `--color-text` value and reserve the glow for decoration around shapes, not behind text.
- The brass/copper accents are for trim and borders, not body text — dark brass on midnight blue fails AA for small text, so reserve brass tones for headings, borders, and large display type only.
- Pulsing/crackling arc animations must respect `prefers-reduced-motion` — fall back to a static glow.
- Keep focus rings a solid arc-blue outline with real offset; the ambient glow is not a substitute for a visible focus indicator.



### Do

- ✅ Keep the ground deep midnight blue-black — never atompunk's clean optimistic pastel, never dieselpunk's grimy brown.
- ✅ Feather every arc-lightning glow (blur, radial gradient) — it should crackle, not sit as a hard neon line.
- ✅ Trim structural edges (card tops, coil-like toggles) in the brass/copper gradient — that's the "polished apparatus" signature.

### Don't

- ❌ Reach for nuclear/atomic iconography (atom diagrams, radiation trefoils) — that's atompunk's 1950s language, not Tesla-era electricity.
- ❌ Add exposed gears, cogs, or clockwork trim — that's clockpunk's mechanism, not this one's induction coils and arcs.
- ❌ Use grimy brown/rust industrial texture or riveted iron plating — that's dieselpunk's engine-driven aesthetic, not wireless electricity's cleaner arc-light glow.

### Don't confuse this with…

*Commonly confused neighbors:* atompunk, dieselpunk, clockpunk.
