# Stonepunk

Slug：`stonepunk`｜分类：复古未来主义｜上游年代：2000s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/stonepunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Stone, bone, wood 'technology'
- Earthy, rough, primitive materials
- Cave-painting motifs
- Anachronistic prehistoric tech

- 英文别名：prehistoric punk
- 上游所列来源：Punk genre using stone-age technology.
- 上游参考例：The Flintstones; The Croods.（识别线索，不表示已实看或获资产授权）
- 易混风格：[steampunk](steampunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#d8c9a8",
    "surface": "#cabb96",
    "surface-strong": "#b8a67d",
    "border": "#7a6242",
    "text": "#2c2013",
    "text-muted": "#52422b",
    "primary": "#8a3b1f",
    "accent": "#4a6b4a",
    "ochre": "#b5772b",
    "char": "#2c2013"
  },
  "radius": {
    "sm": "2px",
    "md": "5px",
    "lg": "9px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 3px rgba(44,32,19,0.35)",
    "md": "0 5px 10px rgba(44,32,19,0.4)",
    "lg": "0 12px 22px rgba(44,32,19,0.45)",
    "carve": "inset 0 2px 3px rgba(44,32,19,0.4), inset 0 -1px 0 rgba(255,247,224,0.15)"
  },
  "font": {
    "sans": "'Rockwell', 'Roboto Slab', Georgia, serif",
    "display": "'Rock Salt', 'Kalam', 'Rockwell', serif",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "daub-texture": "repeating-linear-gradient(115deg, rgba(44,32,19,0.06) 0px, rgba(44,32,19,0.06) 2px, transparent 2px, transparent 6px)",
    "char-mark": "linear-gradient(180deg, rgba(44,32,19,0.08), transparent 60%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A carved-stone surface: `--shadow-carve`'s inset shadow reads like a chiseled recess in limestone, finished with a `--daub-texture` diagonal hatch (cave-tool scratch marks) and the occasional `--char-mark` soot smudge fading from a burnt edge. Every surface looks hand-carved out of rock or daubed with ochre pigment — nothing is smooth, printed, or machined.



### Defining traits

- Stone, bone, wood 'technology'
- Earthy, rough, primitive materials
- Cave-painting motifs
- Anachronistic prehistoric tech

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The palette is entirely earth-toned (tan/ochre/umber) with low hue separation — verify `--color-primary` and `--color-accent` against `--color-bg` with 当前工程的对应校验 since warm-on-warm combinations often under-perform on contrast.
- Keep the `--daub-texture` hatch and `--char-mark` smudge at low opacity behind text-bearing areas — texture must never compete with `--color-text` for legibility.
- `--font-display` (Rock Salt / Kalam, a handwritten cave-scrawl face) should stay to short headlines only; body copy must use `--font-sans` (Rockwell/Roboto Slab) for readability.



### Do

- ✅ Carve every raised surface with the inset `--shadow-carve` rather than a normal drop shadow.
- ✅ Keep corners rough and slightly irregular (`--radius-sm`/`--radius-md`), never crisp or uniform.
- ✅ Use ochre/char accents sparingly, like actual pigment marks on stone.

### Don't

- ❌ Introduce metal, glass, or glossy finishes — stonepunk technology is stone, bone, and wood only.
- ❌ Use a cool or desaturated palette — warmth (tan/ochre/umber) is essential to the "sun-baked earth" feel.
- ❌ Overuse the handwritten display font for long text — it's a cave-scrawl accent, not a body face.

### Don't confuse this with…

*Commonly confused neighbors:* steampunk.

vs steampunk: steampunk is Victorian-industrial (brass, steam, gears); stonepunk is prehistoric (stone, bone, wood, ochre pigment) with no metal or steam technology at all.
