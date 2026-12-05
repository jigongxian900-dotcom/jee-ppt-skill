# Cyber Sigilism

Slug：`cyber-sigilism`｜分类：亚文化与情绪｜上游年代：2020s-present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/cyber-sigilism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Chrome ink on near-black grounds
- Spined, thorned linework and circular seals
- Tight ornamental density framed by generous dark space

- 英文别名：cybersigilism, digital sigil
- 上游所列来源：A contemporary digital subculture blending medieval-signature forms, cybernetic line work, distressed metal, and dark fashion graphics.
- 上游参考例：Contemporary fashion graphics and music visual identities using chrome sigils and cybernetic ornament.（识别线索，不表示已实看或获资产授权）
- 易混风格：[cybergoth](cybergoth.md)、[goth](goth.md)、[chromecore](chromecore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0e0e12",
    "surface": "#17171d",
    "surface-2": "#282832",
    "text": "#ececf2",
    "text-muted": "#aaaab8",
    "primary": "#d6d8e4",
    "accent": "#b068ff",
    "chrome": "#7d8495"
  },
  "radius": {
    "sm": "0",
    "md": "2px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "metal": "0 0 0 1px #7d8495, 0 12px 30px rgba(0,0,0,.45)",
    "sigil": "0 0 22px rgba(176,104,255,.3)"
  },
  "blur": {},
  "font": {
    "sans": "Arial, Helvetica, sans-serif",
    "display": "Georgia, serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": ".75rem",
    "sm": ".875rem",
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
    "standard": "cubic-bezier(.22,.61,.36,1)"
  },
  "extra": {
    "sigil-grid": "conic-gradient(from 45deg, transparent 0 24%, rgba(214,216,228,.22) 25% 26%, transparent 27% 49%, rgba(176,104,255,.28) 50% 51%, transparent 52% 74%, rgba(214,216,228,.22) 75% 76%, transparent 77%)"
  }
}
```

## 上游风格机制与纠偏

### Signature system

Chrome ink on near-black grounds. Spined, thorned linework and circular seals. Tight ornamental density framed by generous dark space. The component library repeats this language across navigation, actions, fields, cards, and status rather than using it as a one-off hero decoration.

### Accessibility corrections

- Verify every body-text pairing with 当前工程的对应校验; this palette should not rely on texture, decoration, or saturation for legibility.
- Keep visible keyboard focus on every interactive element and retain it against the style's busiest background treatment.
- Respect `prefers-reduced-motion`; decorative movement must pause or collapse to a static state.
- Use semantic headings, buttons, form labels, and status text before applying any visual treatment.

### Do

- Repeat the signature move throughout relevant components so the style reads as a system.
- Use the starter theme as the first source for color, spacing, and interaction values.
- Keep body copy on the most stable surface in the palette.

### Do not

- Add unrelated gradients, glass, or soft shadows that conflict with the style's visual grammar.
- Turn every component into a decorative artifact; interaction and reading still lead.
- Remove focus, labels, or disabled-state clarity for the sake of the look.

### Distinguish from adjacent styles

Do not confuse Cyber Sigilism with cybergoth, goth, chromecore. Its defining difference is: chrome ink on near-black grounds.
