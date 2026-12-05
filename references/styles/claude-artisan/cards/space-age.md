# Space Age Pop

Slug：`space-age`｜分类：复古未来主义｜上游年代：1957–1972

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/space-age.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Sleek white + primary pops, molded plastic
- Spherical/pod forms, chrome
- Op-art and geometric patterns
- Astronaut-era optimism

- 英文别名：space age, 1960s futurism
- 上游所列来源：Space-race-era design optimism.
- 上游参考例：2001: A Space Odyssey interiors; Panton furniture.（识别线索，不表示已实看或获资产授权）
- 易混风格：[atompunk](atompunk.md)、[mid-century-modern](mid-century-modern.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f4f2ec",
    "surface": "#ffffff",
    "surface-strong": "#eceae2",
    "border": "#d8d4c6",
    "text": "#1c1b17",
    "text-muted": "#5a564a",
    "primary": "#e8542a",
    "accent": "#2f8fd4",
    "chrome": "#c7ccd1",
    "sun": "#f2b705"
  },
  "radius": {
    "sm": "12px",
    "md": "24px",
    "lg": "48px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(28,27,23,0.10)",
    "md": "0 8px 20px rgba(28,27,23,0.14)",
    "lg": "0 18px 40px rgba(28,27,23,0.18)",
    "chrome": "inset 0 1px 0 rgba(255,255,255,0.8), inset 0 -6px 10px rgba(0,0,0,0.08)"
  },
  "font": {
    "sans": "'Century Gothic', 'Poppins', 'Futura', system-ui, sans-serif",
    "display": "'Cooper Black', 'Baloo 2', 'Poppins', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.2, 0.64, 1)",
    "entrance": "cubic-bezier(0, 0, 0, 1)",
    "exit": "cubic-bezier(0.3, 0, 1, 1)"
  },
  "extra": {
    "starburst": "repeating-conic-gradient(from 0deg, var(--color-sun) 0deg 8deg, transparent 8deg 20deg)",
    "chrome-gradient": "linear-gradient(135deg, #fdfdfd, #c7ccd1 45%, #fdfdfd 55%, #a9afb5)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Molded-plastic pod geometry: very large, evenly-rounded radii (`--radius-lg: 48px`) on every raised surface so panels read as injection-molded pods, finished with a `--shadow-chrome` inset highlight/shadow pair that simulates curved plastic catching light. A rotating `--starburst` sun-burst pattern and `--chrome-gradient` trims give hero moments an "op-art meets astronaut" polish.



### Defining traits

- Sleek white + primary pops, molded plastic
- Spherical/pod forms, chrome
- Op-art and geometric patterns
- Astronaut-era optimism

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--shadow-chrome`'s inset highlight can wash out text placed directly on it — keep text on the flat center of the surface, never near the inset edges.
- `--color-sun` (gold/yellow) on `--color-bg` (cream) is a common contrast failure for body text — reserve it for large starburst accents and icons, not text.
- Respect `prefers-reduced-motion` for the rotating starburst loader; swap to a static chrome progress bar.



### Do

- ✅ Keep radii large and even (pod-like) rather than sharp — this is the core visual signature.
- ✅ Use `--shadow-chrome` consistently on every "molded" surface to sell the plastic material.
- ✅ Reserve the starburst pattern for hero/decorative zones, not dense content areas.

### Don't

- ❌ Mix in sharp, boxy corners — this breaks the molded-pod illusion.
- ❌ Place body text directly over the starburst pattern at full opacity.
- ❌ Use `--color-sun` as a body-text color.

### Don't confuse this with…

*Commonly confused neighbors:* atompunk, mid-century-modern.
