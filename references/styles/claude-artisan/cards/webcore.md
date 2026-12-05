# Webcore / Old Web

Slug：`webcore`｜分类：亚文化与情绪｜上游年代：2019–present (evokes 1997–2005)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/webcore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- GeoCities clutter, tiled backgrounds, GIFs
- Guestbooks, hit counters, 'under construction'
- Comic Sans, marquee, bevel buttons
- DIY, chaotic, nostalgic

- 英文别名：oldweb, internetcore, Web 1.0
- 上游所列来源：Nostalgia for early personal internet.
- 上游参考例：GeoCities/Angelfire pages; Neocities revival.（识别线索，不表示已实看或获资产授权）
- 易混风格：[y2k-futurism](y2k-futurism.md)、[kidcore](kidcore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ff00ff",
    "surface": "#c0c0c0",
    "surface-strong": "#e0e0e0",
    "border": "#000080",
    "text": "#000000",
    "text-muted": "#333366",
    "primary": "#0000ff",
    "accent": "#00ff00",
    "link-visited": "#800080"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "sm": "inset -1px -1px 0 #808080, inset 1px 1px 0 #ffffff",
    "md": "inset -2px -2px 0 #808080, inset 2px 2px 0 #ffffff",
    "lg": "4px 4px 0 #000000"
  },
  "font": {
    "sans": "'Comic Sans MS', 'Comic Neue', cursive",
    "display": "'Comic Sans MS', 'Impact', cursive",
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
    "standard": "linear"
  },
  "extra": {
    "tile-bg": "repeating-conic-gradient(#ff00ff 0% 25%, #cc00cc 0% 50%) 0 0/24px 24px",
    "bevel-outset": "2px outset #c0c0c0",
    "bevel-inset": "2px inset #c0c0c0"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Windows-95-era chrome: `--radius-*` is 0 everywhere, and every raised surface gets a beveled inset/outset border (`--bevel-outset`, `--bevel-inset`, `--shadow-sm`/`--shadow-md` as inset highlight+shadow pairs) instead of a soft drop shadow. Sit it all on a tiled magenta `--tile-bg` conic gradient — the digital equivalent of a GeoCities background GIF.



### Defining traits

- GeoCities clutter, tiled backgrounds, GIFs
- Guestbooks, hit counters, 'under construction'
- Comic Sans, marquee, bevel buttons
- DIY, chaotic, nostalgic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The magenta `--tile-bg` background must never sit directly behind body text — always place text on the solid `--color-surface`/`--color-surface-strong` gray, verified with 当前工程的对应校验.
- Comic Sans and Impact are fine for short display text but hurt long-form legibility — cap body copy length and keep `--font-mono`/system fallbacks in the stack.
- Blinking/marquee effects are a seizure and distraction risk — gate every one behind `prefers-reduced-motion` and cap blink rate well under 3Hz, or replace with a static "NEW" badge.



### Do

- ✅ Use real bevel borders (inset/outset) on every raised or pressed surface — this is the load-bearing signature move.
- ✅ Keep radius at 0 everywhere; rounded corners instantly break the illusion.
- ✅ Lean into period-accurate link colors (blue unvisited, purple visited).

### Don't

- ❌ Add drop shadows or blur — 90s web chrome only knew hard bevels and solid offset shadows.
- ❌ Overuse blinking/marquee text past a novelty accent — it becomes unusable and inaccessible fast.
- ❌ Smooth the palette into modern flat colors — the saturated magenta/lime/navy clash is the point.

### Don't confuse this with…

*Commonly confused neighbors:* y2k-futurism, kidcore.

vs y2k-futurism: y2k-futurism is chrome/holographic/optimistic-future; webcore is flat, beveled, and deliberately amateur-DIY. vs kidcore: kidcore is bright and toy-like but modern/rounded; webcore is specifically period browser chrome (bevels, hit counters, guestbooks).
