# Solarpunk

Slug：`solarpunk`｜分类：复古未来主义｜上游年代：2008–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/solarpunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Lush greenery fused with clean technology
- Warm sunlit palette: greens, gold, sky blue, terracotta
- Art-Nouveau-influenced organic linework
- Hopeful, sustainable, community-centered

- 英文别名：eco-futurism
- 上游所列来源：Emerged online ~2008 as optimistic counter to cyberpunk.
- 上游参考例：Solarpunk art collections; 'Chobani' Solarpunk ad (2021).（识别线索，不表示已实看或获资产授权）
- 易混风格：[frutiger-aero](frutiger-aero.md)、[art-nouveau](art-nouveau.md)、[cottagecore](cottagecore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f5f9e8",
    "surface": "#ffffff",
    "text": "#1f3a2e",
    "text-muted": "#4f6f5f",
    "primary": "#2f9e6e",
    "accent": "#f4b23e",
    "leaf": "#6cbf6c",
    "sky": "#8fd0e6",
    "clay": "#d98a5c"
  },
  "radius": {
    "sm": "10px",
    "md": "20px",
    "lg": "32px",
    "pill": "999px"
  },
  "shadow": {
    "soft": "0 8px 24px rgba(47,158,110,0.15)"
  },
  "blur": {},
  "font": {
    "sans": "'Quicksand', 'Nunito', system-ui, sans-serif",
    "display": "'Fraunces', 'Quicksand', serif",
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
    "standard": "cubic-bezier(0.34, 1.2, 0.64, 1)"
  },
  "extra": {
    "foliage": "radial-gradient(circle at 20% 10%, rgba(108,191,108,0.25), transparent 40%)",
    "art-nouveau-line": "2px solid #2f9e6e"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Optimistic eco-future: lush greenery fused with clean tech, warm sunlit greens/gold/sky/terracotta, Art-Nouveau-influenced organic linework. Hopeful and community-centered.



### Defining traits

- Lush greenery fused with clean technology
- Warm sunlit palette: greens, gold, sky blue, terracotta
- Art-Nouveau-influenced organic linework
- Hopeful, sustainable, community-centered

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Warm light palettes can go low-contrast — darken green/gold text on light backgrounds and verify.
- Keep organic decoration from crowding text.
- Ensure nature imagery has proper alt/decorative handling.



### Do

- ✅ Blend greenery with clean technology.
- ✅ Use warm sunlit greens/gold/sky/terracotta.
- ✅ Add Art-Nouveau organic linework.

### Don't

- ❌ Make it dark/dystopian (that's cyberpunk's opposite by design).
- ❌ Use cold industrial grays.
- ❌ Forget the hopeful, human tone.

### Don't confuse this with…

*Commonly confused neighbors:* frutiger-aero, art-nouveau, cottagecore.

vs cottagecore: solarpunk keeps visible *technology* (solar, clean energy) integrated with nature; cottagecore is pre-industrial rural nostalgia. vs Frutiger Aero: Aero is glossy corporate 2000s tech; solarpunk is organic and hopeful-future.
