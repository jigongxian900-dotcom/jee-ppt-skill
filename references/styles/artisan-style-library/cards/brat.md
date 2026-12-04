# Brat

Slug：`brat`｜分类：亚文化与情绪｜上游年代：2024–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/brat.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Single toxic lime-green (#8ACE00-ish) field
- Low-res stretched Arial-style text
- Deliberately blunt and lo-fi
- Confrontational, cool, ironic

- 英文别名：brat green, Charli XCX green
- 上游所列来源：Charli XCX 'Brat' album (2024).
- 上游参考例：Charli XCX 'Brat' album cover and campaign.（识别线索，不表示已实看或获资产授权）
- 易混风格：[anti-design](anti-design.md)、[minimalism](minimalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#8ace00",
    "surface": "#97d611",
    "surface-strong": "#a4e022",
    "border": "#111111",
    "text": "#0e0e0e",
    "text-muted": "#2c2c2c",
    "primary": "#0e0e0e",
    "accent": "#ffffff"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "sm": "none",
    "md": "none",
    "lg": "none"
  },
  "font": {
    "sans": "Arial, 'Helvetica Neue', sans-serif",
    "display": "Arial, 'Helvetica Neue', sans-serif",
    "mono": "'Courier New', monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.375rem",
    "2xl": "1.75rem",
    "3xl": "2.25rem",
    "4xl": "3.25rem",
    "5xl": "4.5rem"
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
    "blur": "blur(0.4px)",
    "stretch": "scaleX(1.12)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

One flat, toxic lime-green field (`--color-bg: #8ace00`), zero shadows, zero radius, and low-res stretched Arial text (`--stretch: scaleX(1.12)`) blurred by less than half a pixel (`--blur: blur(0.4px)`) to fake a compressed-JPEG, screenshot-of-a-screenshot look. The confrontation is the point: the UI refuses every normal polish cue.



### Defining traits

- Single toxic lime-green (#8ACE00-ish) field
- Low-res stretched Arial-style text
- Deliberately blunt and lo-fi
- Confrontational, cool, ironic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Black text on the lime `--color-bg` is actually a strong-contrast pairing — verify it anyway with 当前工程的对应校验, and never lighten `--color-text` toward gray for "style," since the whole point of the palette is stark black-on-green.
- The `--blur: blur(0.4px)` lo-fi filter must be applied to decorative/display text only, never to body copy, form labels, or anything a screen-reader-adjacent sighted user needs to read quickly.
- `--stretch: scaleX(1.12)` distorts letterforms — apply it to short display headlines only; never to paragraph text or interactive control labels, where it slows reading and can misalign click targets if applied to the whole element including its hit area.



### Do

- ✅ Keep every surface completely flat — no radius, no shadow, no gradient, anywhere.
- ✅ Use only black, white, and the single lime-green field — resist adding a "safe" accent color.
- ✅ Apply the sub-pixel blur/stretch combo only to large display type, sparingly.

### Don't

- ❌ Add rounded corners or drop shadows "for polish" — it directly contradicts the aesthetic.
- ❌ Introduce a second accent color beyond black/white/lime.
- ❌ Blur or stretch body copy, buttons, or form labels — distortion is a display-type-only trick.

### Don't confuse this with…

*Commonly confused neighbors:* anti-design, minimalism.
