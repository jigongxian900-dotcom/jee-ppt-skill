# Ant Design

Slug：`ant-design`｜分类：扁平与平台系统｜上游年代：2015–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/ant-design.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dense, component-rich enterprise UI
- Blue primary, subtle shadows, 6px radius default
- Comprehensive form/table components
- Pragmatic, information-heavy

- 英文别名：antd
- 上游所列来源：Ant Group / Alibaba (Chinese enterprise ecosystem).
- 上游参考例：Alibaba enterprise consoles; many admin panels.（识别线索，不表示已实看或获资产授权）
- 易混风格：[carbon-design](carbon-design.md)、[material-design](material-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f5f5f5",
    "surface": "#ffffff",
    "surface-strong": "#fafafa",
    "border": "#d9d9d9",
    "text": "#1f1f1f",
    "text-muted": "#595959",
    "primary": "#1677ff",
    "accent": "#13c2c2"
  },
  "radius": {
    "sm": "4px",
    "md": "6px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.05)",
    "md": "0 2px 8px rgba(0,0,0,0.08)",
    "lg": "0 6px 16px rgba(0,0,0,0.1)"
  },
  "font": {
    "sans": "-apple-system, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif",
    "display": "-apple-system, 'Segoe UI', sans-serif",
    "mono": "'SFMono-Regular', Consolas, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.8125rem",
    "base": "0.875rem",
    "lg": "1rem",
    "xl": "1.25rem",
    "2xl": "1.5rem",
    "3xl": "2rem",
    "4xl": "2.5rem",
    "5xl": "3.25rem"
  },
  "space": {
    "1": "4px",
    "2": "8px",
    "3": "12px",
    "4": "16px",
    "6": "20px",
    "8": "24px",
    "12": "32px",
    "16": "48px",
    "24": "64px"
  },
  "ease": {
    "standard": "cubic-bezier(0.645, 0.045, 0.355, 1)"
  },
  "extra": {
    "focus-ring": "0 0 0 3px rgba(22,119,255,0.16)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A dense, blue-primary (`#1677ff`) enterprise UI where every interactive control gets the same soft `--radius-md` (6px) corner and the same layered `--shadow-sm/md/lg` triplet, and every focusable field grows a diffuse `--focus-ring` halo (`rgba(22,119,255,0.16)`) rather than a hard outline. The whole system reads as "many small components, one consistent corner radius and one consistent focus glow," which is what lets antd apps pack dozens of controls per screen without feeling chaotic.



### Defining traits

- Dense, component-rich enterprise UI
- Blue primary, subtle shadows, 6px radius default
- Comprehensive form/table components
- Pragmatic, information-heavy

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- At antd's dense information scale, `--text-sm` (0.8125rem) and `--text-base` (0.875rem) are genuinely small — verify body copy still clears 4.5:1 against `--color-surface` with 当前工程的对应校验, especially `--color-text-muted` used for secondary labels in tables/forms.
- Don't let the diffuse `--focus-ring` glow substitute for keyboard focus visibility on non-form controls (menu items, table rows) — pair it with a visible outline or background shift.
- In data-dense tables, keep enough row padding (`--space-2`/`--space-3`) that hover/selection states remain distinguishable from the `--grid` zebra pattern, not just a 1px color shift.



### Do

- ✅ Use `--radius-md` (6px) as the default corner everywhere — buttons, inputs, cards, dropdowns.
- ✅ Reserve the diffuse `--focus-ring` for form-field focus specifically, not general hover states.
- ✅ Pack information densely but keep a consistent `--space-2`–`--space-4` rhythm between elements.

### Don't

- ❌ Mix in large, loose spacing from a marketing-site aesthetic — antd is deliberately dense.
- ❌ Swap the blue `--color-primary` for a low-saturation neutral — the saturated blue is core to the brand recognition.
- ❌ Drop the `--focus-ring` glow in favor of a hard 1px outline; it changes the system's signature feel.

### Don't confuse this with…

*Commonly confused neighbors:* carbon-design, material-design.

vs carbon-design: Carbon is zero-radius and sharp-cornered with underline-based active states; antd rounds everything to 6px and uses a glow-based focus ring. vs material-design: Material's hierarchy comes from elevation shadows and ripple feedback; antd's hierarchy comes from density, consistent radius, and the blue focus glow, with much flatter shadows.
