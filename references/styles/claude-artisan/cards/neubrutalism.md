# Neubrutalism

Slug：`neubrutalism`｜分类：粗野主义与反设计｜上游年代：2020–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/neubrutalism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Thick solid black borders and hard offset drop shadows (no blur)
- Loud, clashing saturated colors and flat fills
- Zero-to-chunky border-radius, bold grotesk type
- Playful, intentionally 'ugly-cute', high energy

- 英文别名：neo-brutalism, new brutalism UI
- 上游所列来源：Rose with Gumroad's 2021 redesign; heavily used by Figma community.
- 上游参考例：Gumroad (2021 redesign); Figma marketing; many indie SaaS.（识别线索，不表示已实看或获资产授权）
- 易混风格：[brutalism](brutalism.md)、[claymorphism](claymorphism.md)、[memphis-design](memphis-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fef6e4",
    "surface": "#ffffff",
    "surface-2": "#fde68a",
    "text": "#0a0a0a",
    "text-muted": "#3d3d3d",
    "primary": "#ffde00",
    "accent": "#ff5c00",
    "blue": "#3b82f6",
    "green": "#22c55e",
    "pink": "#ff5eb3",
    "border": "#0a0a0a"
  },
  "radius": {
    "sm": "0px",
    "md": "6px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "hard-sm": "3px 3px 0 #0a0a0a",
    "hard": "6px 6px 0 #0a0a0a",
    "hard-lg": "10px 10px 0 #0a0a0a",
    "hard-primary": "6px 6px 0 #ff5c00"
  },
  "blur": {},
  "font": {
    "sans": "'Space Grotesk', 'Archivo', system-ui, sans-serif",
    "display": "'Archivo Black', 'Space Grotesk', sans-serif",
    "mono": "'Space Mono', monospace"
  },
  "text": {
    "xs": "0.8rem",
    "sm": "0.95rem",
    "base": "1.05rem",
    "lg": "1.25rem",
    "xl": "1.6rem",
    "2xl": "2.1rem",
    "3xl": "2.8rem",
    "4xl": "3.8rem",
    "5xl": "5rem"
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
    "snap": "steps(1, end)"
  },
  "extra": {
    "border": "3px solid #0a0a0a",
    "border-thick": "4px solid #0a0a0a"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Thick solid black borders + a hard OFFSET drop shadow (no blur) that the element slides into on press. Loud, clashing, saturated flat fills. Apply the border+hard-shadow pair to every interactive surface.



### Defining traits

- Thick solid black borders and hard offset drop shadows (no blur)
- Loud, clashing saturated colors and flat fills
- Zero-to-chunky border-radius, bold grotesk type
- Playful, intentionally 'ugly-cute', high energy

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Loud saturated fills can crush text contrast — keep near-black text on light fills, white on dark, and verify with 当前工程的对应校验.
- Never rely on the hard shadow alone for focus — add a distinct focus outline in a contrasting color.
- Reduce the translate/snap motion under `prefers-reduced-motion`.



### Do

- ✅ Repeat the border weight and shadow offset system-wide.
- ✅ Use 3–5 clashing but intentional saturated colors.
- ✅ Pair a heavy display font with a clean grotesk body.

### Don't

- ❌ Blur the shadow — it must be a hard offset.
- ❌ Mix in soft/rounded/gradient elements.
- ❌ Let the loud fills drop text below 4.5:1.

### Don't confuse this with…

*Commonly confused neighbors:* brutalism, claymorphism, memphis-design.

vs claymorphism: neubrutalism is flat/bordered/hard-shadowed and loud; claymorphism is soft/puffy/pastel. vs memphis: Memphis is a 1980s *pattern* language (squiggles, confetti); neubrutalism is a border+shadow *UI* system.
