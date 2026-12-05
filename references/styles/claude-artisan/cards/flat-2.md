# Flat 2.0 / Semi-flat

Slug：`flat-2`｜分类：拟物与触感｜上游年代：2015–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/flat-2.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Flat foundation with subtle shadows and depth cues restored
- Long/ghost shadows, subtle gradients
- Clear affordances without skeuomorphic texture
- Layered card surfaces

- 英文别名：almost flat, flat design 2.0, semi-flat
- 上游所列来源：Google Material (2014) and industry reaction to pure flat's usability problems.
- 上游参考例：Google Material Design; most modern SaaS dashboards.（识别线索，不表示已实看或获资产授权）
- 易混风格：[flat-design](flat-design.md)、[material-design](material-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#eef1f6",
    "surface": "#ffffff",
    "surface-strong": "#f4f6fa",
    "border": "#dbe1ea",
    "text": "#1c2430",
    "text-muted": "#5a6472",
    "primary": "#3f6df0",
    "accent": "#ff7a45"
  },
  "radius": {
    "sm": "0 1px 2px rgba(28,36,48,0.06), 0 4px 8px rgba(28,36,48,0.06)",
    "md": "0 2px 4px rgba(28,36,48,0.07), 0 10px 24px rgba(28,36,48,0.10)",
    "lg": "0 4px 8px rgba(28,36,48,0.08), 0 24px 48px rgba(28,36,48,0.14)",
    "pill": "999px"
  },
  "font": {
    "sans": "'Roboto', 'Google Sans', system-ui, sans-serif",
    "display": "'Roboto', system-ui, sans-serif",
    "mono": "'Roboto Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)",
    "entrance": "cubic-bezier(0, 0, 0.2, 1)",
    "lift-hover": "translateY(-2px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Restore just enough elevation to make hit targets legible again: a flat, saturated color foundation gets layered "paper" cards that lift on a soft multi-stop shadow (`--radius-sm/md/lg` here are actually layered box-shadow stacks, not corner radii) — no bevels, no gradients on the surface itself, just stacked ambient + directional shadow to imply z-order.



### Defining traits

- Flat foundation with subtle shadows and depth cues restored
- Long/ghost shadows, subtle gradients
- Clear affordances without skeuomorphic texture
- Layered card surfaces

### Accessibility corrections (required)

- Shadow-only depth cues can be invisible to low-vision users — always pair elevation changes with a visible border or fill change, never shadow alone.
- Keep `--color-text` on `--color-surface` (not `--color-bg`) for body copy; verify with 当前工程的对应校验.
- Respect `prefers-reduced-motion` for the `--lift-hover` translate — swap to an opacity/shadow-only transition.



### Do

- ✅ Use shadow tiers consistently to encode z-order (sm = resting, md = card, lg = modal).
- ✅ Keep corner radius modest and uniform (`--radius-card`) so the flat foundation still reads as one system.
- ✅ Reserve `--color-accent` for one clear call-to-action per view.

### Don't

- ❌ Add gradients or bevels to surfaces — that's skeuomorphism, not this.
- ❌ Stack more than 3 elevation tiers in a single view.
- ❌ Rely on shadow alone to signal a clickable element — add a hover fill or lift too.

### Don't confuse this with…

*Commonly confused neighbors:* flat-design, material-design.
