# Anti-Design

Slug：`anti-design`｜分类：粗野主义与反设计｜上游年代：2016–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/anti-design.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Deliberate rule-breaking: clashing type, misalignment
- Default/system styling embraced
- Rejects visual hierarchy conventions
- Provocative, expressive, DIY

- 英文别名：ugly design, undesign
- 上游所列来源：Reaction against polished 'design-by-committee' minimalism.
- 上游参考例：Balenciaga site experiments; art/fashion microsites.（识别线索，不表示已实看或获资产授权）
- 易混风格：[brutalism](brutalism.md)、[dadaist-web](dadaist-web.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffe600",
    "surface": "#ff00ff",
    "surface-strong": "#00ffff",
    "border": "#000000",
    "text": "#000000",
    "text-muted": "#1a1a1a",
    "primary": "#0000ff",
    "accent": "#ff0000"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "sm": "3px 3px 0 #ff0000",
    "md": "5px 5px 0 #0000ff, -3px -3px 0 #00ffff",
    "lg": "8px 8px 0 #ff0000, -5px -5px 0 #0000ff"
  },
  "font": {
    "sans": "'Times New Roman', Times, serif",
    "display": "'Comic Sans MS', 'Chalkboard SE', cursive",
    "mono": "'Courier New', monospace"
  },
  "text": {
    "xs": "0.7rem",
    "sm": "0.9rem",
    "base": "1rem",
    "lg": "1.2rem",
    "xl": "1.6rem",
    "2xl": "2.1rem",
    "3xl": "2.8rem",
    "4xl": "3.6rem",
    "5xl": "4.8rem"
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
    "standard": "steps(1)"
  },
  "extra": {
    "tilt-a": "rotate(-1.6deg)",
    "tilt-b": "rotate(1.1deg)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Clashing, oversaturated color pairs (`--color-bg` yellow against `--color-surface` magenta and `--color-surface-strong` cyan) with zero-radius everything and hard offset "sticker" shadows (`--shadow-sm/md/lg` are solid-color offsets, no blur) that deliberately fight for attention; add small random rotations (`--extra-tilt-a/b`) to break grid alignment on purpose.



### Defining traits

- Deliberate rule-breaking: clashing type, misalignment
- Default/system styling embraced
- Rejects visual hierarchy conventions
- Provocative, expressive, DIY

### Accessibility corrections (required)

- The palette is intentionally clashing (yellow/magenta/cyan) — run every text/background pair through 当前工程的对应校验 anyway; "ugly on purpose" must still not mean illegible, so nudge `--color-text` weight/size up rather than softening the palette.
- `steps(1)` transitions plus rotation can trigger motion discomfort — provide a `prefers-reduced-motion` path that keeps color/position but removes snap-transform jumps.
- Rotated (`--tilt-a/b`) text blocks hurt screen-reader-adjacent low-vision users; cap rotation at ~2deg and never rotate body copy, only card/sticker containers.



### Do

- ✅ Let default/system UI quirks (underlined links, system fonts) show through instead of overriding everything.
- ✅ Vary tilt and shadow direction per element so nothing feels templated.
- ✅ Keep actual body copy legible even while chrome is chaotic.

### Don't

- ❌ Soften the clashing palette "for taste" — the clash is the point.
- ❌ Add rounded corners or soft shadows anywhere — that reintroduces the polish this style rejects.
- ❌ Rotate primary body text blocks past ~2deg — decoration should not cost readability.

### Don't confuse this with…

*Commonly confused neighbors:* brutalism, dadaist-web.
