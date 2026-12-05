# Goblincore

Slug：`goblincore`｜分类：亚文化与情绪｜上游年代：2019–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/goblincore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Mushrooms, moss, frogs, snails, shiny trinkets
- Muddy greens and browns
- Chaotic natural collecting
- Anti-perfection, whimsical

- 英文别名：gremlincore
- 上游所列来源：Earthy 'ugly-cute' nature subculture.
- 上游参考例：Goblincore Tumblr/TikTok.（识别线索，不表示已实看或获资产授权）
- 易混风格：[cottagecore](cottagecore.md)、[fairycore](fairycore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#3a3222",
    "surface": "#4a4128",
    "surface-strong": "#574c2e",
    "border": "#6b5c34",
    "text": "#f1ead2",
    "text-muted": "#c9bd97",
    "primary": "#7c9a4a",
    "accent": "#d4a72c",
    "moss": "#556b2f"
  },
  "radius": {
    "sm": "6px",
    "md": "40% 60% 55% 45% / 45% 40% 60% 55%",
    "lg": "55% 45% 40% 60% / 50% 55% 45% 50%",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(20,17,8,0.35)",
    "md": "0 8px 20px rgba(20,17,8,0.4)",
    "lg": "0 16px 36px rgba(20,17,8,0.45)"
  },
  "font": {
    "sans": "'Atkinson Hyperlegible', 'Nunito', system-ui, sans-serif",
    "display": "'Fredericka the Great', 'Amatic SC', 'Georgia', serif",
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
    "standard": "cubic-bezier(0.34, 1.4, 0.64, 1)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Organic, lumpy, unpolished shapes: `--radius-md`/`--radius-lg` use asymmetric elliptical values (`40% 60% 55% 45% / …`), never a clean rounded rectangle, so every surface looks like a mushroom cap or a smooth river stone. Dark moss/soil surfaces (`--color-bg`, `--color-moss`) with a hand-scrawled `--font-display` for headings complete the "found treasure in the dirt" feel.



### Defining traits

- Mushrooms, moss, frogs, snails, shiny trinkets
- Muddy greens and browns
- Chaotic natural collecting
- Anti-perfection, whimsical

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The dark moss/soil palette needs cream `--color-text` at full opacity for body copy — check `--color-text-muted` against `--color-surface` and `--color-surface-strong` for 4.5:1.
- Asymmetric blob radii can visually swallow small tap targets — keep the actual hit area rectangular/generous even when the visible shape is irregular.
- Any "breathing"/pulsing blob loader must respect `prefers-reduced-motion` and fall back to a static shape.



### Do

- ✅ Use the asymmetric elliptical radius formula consistently — it's the one thing that makes this read as goblincore and not just "dark green theme."
- ✅ Keep the palette muddy and desaturated; let gold accents be the only "shiny" note.
- ✅ Lean into intentional visual imperfection (slight rotation, uneven spacing) in moderation.

### Don't

- ❌ Round every corner uniformly — that collapses the style into generic neumorphism/claymorphism.
- ❌ Clean the palette up into bright, cheerful greens — it should feel earthy and a little grimy.
- ❌ Overdo the "chaotic" framing to the point of harming usability — the anti-perfection is aesthetic, not functional.

### Don't confuse this with…

*Commonly confused neighbors:* cottagecore, fairycore.

vs cottagecore: cottagecore is tidy, floral, and domestic; goblincore is muddy, chaotic, and collects "ugly-cute" trinkets rather than baking bread. vs fairycore: fairycore is ethereal and sparkly with pastel glow; goblincore is grounded, dark, and earthy with no shimmer.
