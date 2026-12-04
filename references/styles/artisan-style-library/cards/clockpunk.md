# Clockpunk

Slug：`clockpunk`｜分类：复古未来主义｜上游年代：2000s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/clockpunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Clockwork gears, springs, brass automata
- Da Vinci-style sketches and mechanisms
- Renaissance materials: wood, brass
- Analog pre-steam mechanical fantasy

- 英文别名：Renaissance punk, da Vinci punk
- 上游所列来源：Punk genre set in Renaissance-era clockwork tech.
- 上游参考例：Assassin's Creed (Leonardo's machines).（识别线索，不表示已实看或获资产授权）
- 易混风格：[steampunk](steampunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#3b2b1a",
    "surface": "#4f3a24",
    "surface-strong": "#61472c",
    "border": "#b08d4f",
    "text": "#f2e6cc",
    "text-muted": "#cbb489",
    "primary": "#b08d4f",
    "accent": "#7a9e7e"
  },
  "radius": {
    "sm": "2px",
    "md": "6px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.4)",
    "md": "0 6px 16px rgba(0,0,0,0.45)",
    "lg": "0 14px 32px rgba(0,0,0,0.5)"
  },
  "font": {
    "sans": "'Cormorant Garamond', Georgia, serif",
    "display": "'Cormorant Garamond', 'Trajan Pro', Georgia, serif",
    "mono": "'Courier Prime', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  },
  "extra": {
    "brass-gradient": "linear-gradient(180deg, #d8b968 0%, #b08d4f 45%, #8a6a35 100%)",
    "gear-ring": "3px dashed var(--color-primary)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A brass-gradient (`--brass-gradient`) gear ring — a dashed circular border in `--color-primary` (`--gear-ring`) — wraps the important surfaces like a cog visible mid-turn, set against warm walnut-and-parchment tones. Every raised panel reads as a hand-machined mechanism: brass edge, wood-toned body, no straight industrial steel.



### Defining traits

- Clockwork gears, springs, brass automata
- Da Vinci-style sketches and mechanisms
- Renaissance materials: wood, brass
- Analog pre-steam mechanical fantasy

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text-muted` (aged parchment tan) on `--color-surface`/`--color-surface-strong` needs verification with 当前工程的对应校验 — Renaissance-era muted palettes can drift below body-text contrast.
- If gear rotation or ticking animation is used, honor `prefers-reduced-motion` with a static gear-ring fallback.
- The `--gear-ring` dashed border is decorative, not a focus indicator — pair focus-visible with a solid, higher-contrast outline distinct from the constant dashed brass ring.



### Do

- ✅ Use the brass gradient consistently for all metallic accents — no flat gold fills.
- ✅ Frame emphasis elements with the dashed gear-ring rather than a plain border.
- ✅ Keep the palette warm and analog: wood, brass, parchment — no cool grays or plastics.

### Don't

- ❌ Introduce chrome, steel, or steam-pipe imagery — that's steampunk's Victorian-industrial register, not this one.
- ❌ Use crisp sans-serif display type — the serif/Renaissance letterforms are load-bearing for the era.
- ❌ Make surfaces flat and matte with no brass sheen — the metal must catch light.

### Don't confuse this with…

*Commonly confused neighbors:* steampunk.

vs steampunk: steampunk is Victorian-industrial (steam, iron, rivets, coal smoke); clockpunk is Renaissance-era (brass, wood, hand-cranked gears, da Vinci sketches) with no steam or industrial grime.
