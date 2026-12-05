# Chrome / Liquid Metal

Slug：`chrome-metal`｜分类：纹理、材料与渲染｜上游年代：1990s & 2020s revival

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/chrome-metal.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Reflective mirror-metal surfaces and type
- Environment-map reflections, gradients top-light
- Cold silver/steel with rainbow edge
- Heavy, premium, futuristic

- 英文别名：liquid metal, metallic, chrome type
- 上游所列来源：90s 3D chrome + Y2K revival (2020s).
- 上游参考例：90s metal logos; 2020s chrome typography trend.（识别线索，不表示已实看或获资产授权）
- 易混风格：[holographic](holographic.md)、[y2k-futurism](y2k-futurism.md)、[chromecore](chromecore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#1c1e22",
    "surface": "#2a2d33",
    "surface-strong": "#383c44",
    "border": "#6b727e",
    "text": "#f1f3f5",
    "text-muted": "#b7bec8",
    "primary": "#c7cdd6",
    "accent": "#7dd3fc"
  },
  "radius": {
    "sm": "4px",
    "md": "8px",
    "lg": "14px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.5)",
    "md": "0 6px 16px rgba(0,0,0,0.5)",
    "lg": "0 14px 32px rgba(0,0,0,0.55)"
  },
  "font": {
    "sans": "'Helvetica Neue', Arial, system-ui, sans-serif",
    "display": "'Helvetica Neue', Arial, system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  },
  "extra": {
    "chrome-gradient": "linear-gradient(180deg, #f4f6f8 0%, #c7cdd6 18%, #6b727e 48%, #9aa1ab 62%, #eef1f4 100%)",
    "rainbow-edge": "linear-gradient(90deg, #ff8fab, #ffd97d, #7dd3fc, #b794f6)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A five-stop vertical gradient — bright highlight, mid-steel, dark trough, secondary highlight, bright highlight again — standing in for an environment-map reflection, applied as `background: var(--chrome-gradient)` with `background-clip: text` on display type and as a fill on raised surfaces. A thin `rainbow-edge` gradient traces one edge to fake a prismatic reflection off the metal. The illusion only works if the gradient bands repeat identically everywhere metal appears — one static "light source" for the whole UI.



### Defining traits

- Reflective mirror-metal surfaces and type
- Environment-map reflections, gradients top-light
- Cold silver/steel with rainbow edge
- Heavy, premium, futuristic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `background-clip: text` chrome type has wildly variable contrast band-to-band — never use it for body copy or anything below display/headline size; verify the darkest gradient stop against its surface with 当前工程的对应校验.
- Metal gradients read as decoration to screen readers — always pair chrome text with a real, unstyled text alternative in the accessibility tree (don't rely on the gradient text as the only content).
- Disabled states must desaturate the gradient toward flat gray, not just dim opacity, or they read as "still shiny/active."



### Do

- ✅ Keep the gradient light-source direction (top-light) identical on every chrome surface.
- ✅ Reserve chrome fill for chrome/frame elements (buttons, headers, badges), not text blocks.
- ✅ Use the rainbow edge sparingly, as a 1-2px accent, never as a fill.

### Don't

- ❌ Apply `background-clip: text` chrome to paragraph copy.
- ❌ Mix multiple light-source angles across surfaces — it breaks the "one material" illusion.
- ❌ Skip the flat unstyled text fallback for chrome headlines.

### Don't confuse this with…

*Commonly confused neighbors:* holographic, y2k-futurism, chromecore.
