# Traumacore

Slug：`traumacore`｜分类：亚文化与情绪｜上游年代：2020–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/traumacore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Childlike imagery (stickers, pastel) + heavy text
- Faded nostalgic photos
- Juxtaposition of innocence and distress
- Emotionally raw

- 英文别名：traumcore
- 上游所列来源：Bittersweet childhood-nostalgia-with-pain aesthetic.
- 上游参考例：Traumacore edits (sensitive-content subculture).（识别线索，不表示已实看或获资产授权）
- 易混风格：[weirdcore](weirdcore.md)、[kidcore](kidcore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f5e1ea",
    "surface": "#fdf3f7",
    "surface-strong": "#efd0de",
    "border": "#1a1a1a",
    "text": "#1a1a1a",
    "text-muted": "#6b5560",
    "primary": "#ff4d6d",
    "accent": "#9ec9e8",
    "sticker": "#fff27a"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "2px 2px 0 #1a1a1a",
    "md": "4px 4px 0 #1a1a1a",
    "lg": "6px 6px 0 #1a1a1a"
  },
  "font": {
    "sans": "'Comic Neue', 'Chalkboard', 'Comic Sans MS', sans-serif",
    "display": "'Permanent Marker', 'Caveat', cursive",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)",
    "scrawl-border": "3px solid #1a1a1a",
    "faded-photo": "sepia(0.15) contrast(0.92) brightness(1.04) saturate(1.1)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A hard, hand-scrawled black `--scrawl-border` ring on soft candy-pastel surfaces, paired with a hard-offset black `--shadow-*` (no blur, pure offset like a sticker peeling off paper) — the deliberate collision of childlike softness and a harsh, marker-drawn edge is the whole style. A `--faded-photo` filter (sepia + desaturation) sits over any imagery to suggest an old, worn snapshot re-surfacing.



### Defining traits

- Childlike imagery (stickers, pastel) + heavy text
- Faded nostalgic photos
- Juxtaposition of innocence and distress
- Emotionally raw

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- This aesthetic intentionally handles emotionally sensitive subject matter — never use it for content warnings, crisis resources, or safety-critical flows where a scrawled/faded treatment could undercut clarity or trivialize distress; keep those flows on a plain, calm system UI.
- `--color-text` (#1a1a1a) on `--color-bg` pastel passes contrast, but keep hand-lettered `--font-display` script to short labels only — never body copy, since scrawl/cursive fonts fail legibility at small sizes.
- The hard-offset `--shadow-*` values have no blur and can look like a stray artifact to screen users relying on high-contrast mode; ensure focus-visible states still get a real, unambiguous outline in addition to the shadow.



### Do

- ✅ Pair every soft pastel surface with the same hard black `--scrawl-border` for the signature contrast.
- ✅ Apply `--faded-photo` consistently to any photographic imagery so it reads as one aged collection.
- ✅ Keep hand-drawn/script type to short accents — headers, stickers, stamps.

### Don't

- ❌ Use this style for actual crisis-support or safety-critical UI — its emotional register is wrong for those contexts.
- ❌ Smooth out the hard-offset shadows into soft blurred ones — that erases the "sticker" signature.
- ❌ Set long body paragraphs in the scrawl/marker display font.

### Don't confuse this with…

*Commonly confused neighbors:* weirdcore, kidcore.
