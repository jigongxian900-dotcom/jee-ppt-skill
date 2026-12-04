# Voxel Art

Slug：`voxel`｜分类：纹理、材料与渲染｜上游年代：2010s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/voxel.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Cubic 3D 'pixels' build objects
- Blocky charming forms
- Bright toy-like palettes
- Isometric voxel scenes

- 英文别名：voxel, 3D pixel
- 上游所列来源：3D cubes as pixels (MagicaVoxel, Minecraft-adjacent).
- 上游参考例：Minecraft; MagicaVoxel dioramas.（识别线索，不表示已实看或获资产授权）
- 易混风格：[pixel-art](pixel-art.md)、[low-poly](low-poly.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#a8e0f0",
    "surface": "#ffffff",
    "surface-strong": "#eef7fb",
    "border": "#16324a",
    "text": "#16324a",
    "text-muted": "#3b5a72",
    "primary": "#ff6b3d",
    "accent": "#2fbf71",
    "yellow": "#ffc93c"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "sm": "3px 3px 0 var(--color-border)",
    "md": "5px 5px 0 var(--color-border)",
    "lg": "8px 8px 0 var(--color-border)"
  },
  "font": {
    "sans": "'Space Grotesk', 'Segoe UI', sans-serif",
    "display": "'Press Start 2P', 'Space Grotesk', monospace",
    "mono": "'VT323', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.375rem",
    "2xl": "1.75rem",
    "3xl": "2.25rem",
    "4xl": "2.75rem",
    "5xl": "3.5rem"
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
    "standard": "steps(4, end)"
  },
  "extra": {
    "voxel-top": "linear-gradient(180deg, rgba(255,255,255,0.55) 0 30%, transparent 30%)",
    "voxel-side": "4px solid var(--color-border)",
    "pixel-notch": "8px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every surface is built as a cube: zero border-radius everywhere, a lighter `--voxel-top` gradient band standing in for the lit top face, a thick `--voxel-side` border for the shaded side face, and a hard, unblurred offset shadow for depth. The `--pixel-notch` (8px) sets the grid unit every cube-like shape snaps to, so buttons, chips, and icons all feel cut from the same blocky material.



### Defining traits

- Cubic 3D 'pixels' build objects
- Blocky charming forms
- Bright toy-like palettes
- Isometric voxel scenes

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- All motion should use `steps()` easing per the tokens, which reads as blocky/staccato — respect `prefers-reduced-motion` by collapsing multi-step animations (toggle slide, loading fill) to a single instant state change.
- Zero border-radius plus thick dark borders on bright toy-like fills is high-contrast by default, but double-check `--color-primary` (`#ff6b3d`) text-on-fill combinations with 当前工程的对应校验 since orange-on-orange-family accents are common in this palette.
- Keep dense text off cube "side" faces (`--voxel-side` border areas) — those are visual framing, not a text zone.



### Do

- ✅ Snap every dimension (padding, gaps, sizes) to multiples of `--pixel-notch`.
- ✅ Keep border-radius at 0 everywhere — rounding breaks the voxel illusion instantly.
- ✅ Use `steps()` easing for all motion, not smooth cubic-bezier curves.

### Don't

- ❌ Round any corner, ever, in this style.
- ❌ Smooth-ease a transition — it must feel like discrete block-steps.
- ❌ Skip the top-highlight band on primary interactive cubes — it's what sells "3D," not just "square."

### Don't confuse this with…

*Commonly confused neighbors:* pixel-art, low-poly.
