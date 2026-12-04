# Skeuomorphism

Slug：`skeuomorphism`｜分类：拟物与触感｜上游年代：1980s–2013 (peak iOS 2007–2012)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/skeuomorphism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Digital objects mimic real materials (leather, felt, brushed metal, paper)
- Literal metaphors: notepad, bookshelf, calculator keys
- Rich gradients, bevels, drop shadows and highlights for depth
- Realistic affordances signaling how to interact

- 英文别名：skeuo, realistic UI, textured UI
- 上游所列来源：Apple; term from Greek 'skeuos' (vessel). Popularized by early iOS/Mac OS X under Scott Forstall.
- 上游参考例：Apple iOS 6 Notes (yellow legal pad), Find My Friends (leather), GarageBand wood.（识别线索，不表示已实看或获资产授权）
- 易混风格：[neumorphism](neumorphism.md)、[claymorphism](claymorphism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#d9c7a8",
    "surface": "#f3ead2",
    "surface-2": "#e8dcc0",
    "text": "#2d2416",
    "text-muted": "#6b5d43",
    "primary": "#3a7d44",
    "accent": "#b23b2e",
    "stitch": "#8a7856"
  },
  "radius": {
    "sm": "6px",
    "md": "10px",
    "lg": "14px",
    "pill": "999px"
  },
  "shadow": {
    "raised": "0 1px 0 rgba(255,255,255,0.6) inset, 0 2px 4px rgba(0,0,0,0.35), 0 6px 12px rgba(0,0,0,0.25)",
    "pressed": "inset 0 2px 6px rgba(0,0,0,0.45)",
    "bevel": "inset 0 1px 0 rgba(255,255,255,0.55), inset 0 -2px 3px rgba(0,0,0,0.25)"
  },
  "blur": {},
  "font": {
    "sans": "'Helvetica Neue', 'Lucida Grande', system-ui, sans-serif",
    "display": "Georgia, 'Times New Roman', serif",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "leather": "linear-gradient(#f3ead2, #e2d3b0)",
    "gloss": "linear-gradient(180deg, rgba(255,255,255,0.6) 0%, rgba(255,255,255,0.05) 50%, rgba(0,0,0,0.06) 51%, rgba(0,0,0,0.14) 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Digital objects mimic real materials and real controls: leather, felt, brushed metal, paper, with literal metaphors (notepad, shelf) and physical affordances (bevels, gloss, stitching, shadows).



### Defining traits

- Digital objects mimic real materials (leather, felt, brushed metal, paper)
- Literal metaphors: notepad, bookshelf, calculator keys
- Rich gradients, bevels, drop shadows and highlights for depth
- Realistic affordances signaling how to interact

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Heavy textures reduce text contrast — keep type on clean areas and verify against the busiest background patch.
- Don't let gloss/reflection highlights wash out label text.
- Ensure the 'realistic' affordance still has a real focus state and isn't only communicated by texture.



### Do

- ✅ Use texture and metaphor consistently (one material world).
- ✅ Make affordances match real-world interaction (push, slide, flip).
- ✅ Reserve for playful/nostalgic or hardware-adjacent products.

### Don't

- ❌ Over-texture every surface — it gets noisy and dated fast.
- ❌ Mix incompatible metaphors (leather + neon glass) randomly.
- ❌ Use for information-dense productivity apps.

### Don't confuse this with…

*Commonly confused neighbors:* neumorphism, claymorphism.
