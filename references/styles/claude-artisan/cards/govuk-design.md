# GOV.UK Design System

Slug：`govuk-design`｜分类：扁平与平台系统｜上游年代：2012–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/govuk-design.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Radically clear, task-focused, accessible
- Transport/GDS typeface, black on white
- No decoration; content and usability only
- Rigorous WCAG compliance

- 英文别名：GDS, GOV.UK
- 上游所列来源：UK Government Digital Service.
- 上游参考例：gov.uk.（识别线索，不表示已实看或获资产授权）
- 易混风格：[uswds](uswds.md)、[minimalism](minimalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#f3f2f1",
    "surface-strong": "#ebeae9",
    "border": "#0b0c0c",
    "text": "#0b0c0c",
    "text-muted": "#505a5f",
    "primary": "#00703c",
    "accent": "#1d70b8",
    "focus": "#ffdd00",
    "error": "#d4351c"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "sm": "0 2px 0 #002d18",
    "md": "0 2px 0 #002d18",
    "lg": "0 2px 0 #002d18"
  },
  "font": {
    "sans": "'GDS Transport', 'Helvetica Neue', Arial, sans-serif",
    "display": "'GDS Transport', 'Helvetica Neue', Arial, sans-serif",
    "mono": "'GDS Transport Mono', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1.1875rem",
    "lg": "1.375rem",
    "xl": "1.75rem",
    "2xl": "2rem",
    "3xl": "2.5rem",
    "4xl": "3rem",
    "5xl": "3.75rem"
  },
  "space": {
    "1": "5px",
    "2": "10px",
    "3": "15px",
    "4": "20px",
    "6": "30px",
    "8": "40px",
    "12": "50px",
    "16": "60px",
    "24": "80px"
  },
  "ease": {
    "standard": "ease-in-out",
    "focus-ring": "3px solid var(--color-focus)",
    "focus-shadow": "0 0 0 3px #0b0c0c"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Radical clarity through subtraction: zero border-radius, black text on white, a single 2px bottom `--shadow-sm` rule under buttons to convey "press me" without any gradient, and a loud yellow `--color-focus` outline that is impossible to miss. GDS earns its trust by refusing every decorative impulse — the interface disappears so the task doesn't.



### Defining traits

- Radically clear, task-focused, accessible
- Transport/GDS typeface, black on white
- No decoration; content and usability only
- Rigorous WCAG compliance

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The yellow `--color-focus` outline must always pair with the black `--focus-shadow` — yellow alone fails contrast against light backgrounds.
- Never substitute a custom-styled toggle/switch for a native checkbox — GDS patterns are chosen because they're proven accessible, not for visual novelty.
- Error messages must appear both as a page-level summary and inline next to the field, per GDS error-summary pattern.



### Do

- ✅ Keep every corner square — zero radius is a deliberate accessibility/trust signal, not an oversight.
- ✅ Use the black-on-white default and reserve color for links, primary actions, and status only.
- ✅ Write in plain, direct, second-person language matching the visual restraint.

### Don't

- ❌ Add rounded corners, gradients, or shadows beyond the 2px button shadow.
- ❌ Replace native form controls with custom-styled equivalents.
- ❌ Use a modal/dialog where a full page transition would serve the task better.

### Don't confuse this with…

*Commonly confused neighbors:* uswds, minimalism.
