# Material Design (M2)

Slug：`material-design`｜分类：扁平与平台系统｜上游年代：2014–2021

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/material-design.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Material metaphor: paper and ink with real elevation
- Consistent shadow/elevation system
- Bold color, meaningful motion, grid-based
- Floating action button, ripple feedback

- 英文别名：Material, Material 2
- 上游所列来源：Google, introduced 2014.
- 上游参考例：Android; Google apps (2014–2021).（识别线索，不表示已实看或获资产授权）
- 易混风格：[material-design-3](material-design-3.md)、[flat-2](flat-2.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fafafa",
    "surface": "#ffffff",
    "surface-strong": "#eeeeee",
    "border": "#e0e0e0",
    "text": "#212121",
    "text-muted": "#616161",
    "primary": "#6200ee",
    "accent": "#03dac6",
    "primary-variant": "#3700b3",
    "error": "#b00020"
  },
  "radius": {
    "sm": "4px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(0,0,0,0.20), 0 1px 1px rgba(0,0,0,0.14)",
    "md": "0 3px 6px rgba(0,0,0,0.16), 0 3px 6px rgba(0,0,0,0.23)",
    "lg": "0 10px 20px rgba(0,0,0,0.19), 0 6px 6px rgba(0,0,0,0.23)",
    "fab": "0 6px 10px rgba(0,0,0,0.14), 0 1px 18px rgba(0,0,0,0.12), 0 3px 5px rgba(0,0,0,0.20)"
  },
  "font": {
    "sans": "'Roboto', 'Segoe UI', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.4, 0.0, 0.2, 1)",
    "entrance": "cubic-bezier(0.0, 0.0, 0.2, 1)",
    "exit": "cubic-bezier(0.4, 0.0, 1, 1)",
    "ripple": "radial-gradient(circle, rgba(255,255,255,0.35) 10%, transparent 10.5%)",
    "elevation-1dp": "0 2px 1px -1px rgba(0,0,0,0.20), 0 1px 1px 0 rgba(0,0,0,0.14), 0 1px 3px 0 rgba(0,0,0,0.12)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The "paper and ink" metaphor: flat colored sheets of virtual paper that stack at discrete integer elevations, each level rendered with a matched umbra/penumbra/ambient shadow triplet (`--shadow-sm/md/lg`) rather than one soft blur. Touch feedback is a literal ripple — a circular `radial-gradient` (`--ease-ripple`) that expands from the tap point and fades — and a Floating Action Button pops one elevation level above everything else with `--shadow-fab`.



### Defining traits

- Material metaphor: paper and ink with real elevation
- Consistent shadow/elevation system
- Bold color, meaningful motion, grid-based
- Floating action button, ripple feedback

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The bright `--color-primary` (#6200ee) and `--color-accent` (#03dac6) were tuned for brand recognition, not always for text contrast — verify white-on-primary and dark-on-accent pairs with 当前工程的对应校验 before using them as text/background combinations.
- Ripple and elevation-lift are the primary affordance cues; ensure focus-visible also gets a persistent, non-animated outline so keyboard users aren't relying on a transient ripple that never fires for them.
- Respect `prefers-reduced-motion` for the ripple and elevation-lift transitions — swap to an instant color/shadow change rather than disabling the state cue entirely.



### Do

- ✅ Treat elevation as a discrete integer scale (`--shadow-sm/md/lg/fab`) — never invent an arbitrary blur between them.
- ✅ Trigger the ripple from the actual pointer/touch coordinate, not the element's center.
- ✅ Reserve the FAB and its `--shadow-fab` for the single most important action on a screen.

### Don't

- ❌ Mix soft ambient-only shadows in with the umbra/penumbra/ambient triplet — it breaks the "real light source" logic.
- ❌ Use more than one FAB per screen.
- ❌ Let a card's elevation change happen instantly — always animate it with `--ease-standard`.

### Don't confuse this with…

*Commonly confused neighbors:* material-design-3, flat-2.

vs material-design-3: M3 replaces literal paper/elevation shadows with tonal-color elevation (surfaces get *lighter*, not just shadowed) and dynamic color; M2 is the original shadow-driven, purple-and-teal Android look. vs flat-2: flat-2 keeps Material's flatness but drops the elevation/shadow and ripple system entirely.
