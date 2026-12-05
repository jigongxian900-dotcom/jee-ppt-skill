# Terrazzo

Slug：`terrazzo`｜分类：纹理、材料与渲染｜上游年代：Ancient → 2018 revival

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/terrazzo.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Speckled chip pattern on solid ground
- Playful multicolor flecks
- Soft pastel or bold color chips
- Fresh, tactile, retro-modern

- 英文别名：speckled, confetti texture
- 上游所列来源：Venetian composite flooring; graphic revival ~2018.
- 上游参考例：2018-era brand patterns; interior design.（识别线索，不表示已实看或获资产授权）
- 易混风格：[memphis-design](memphis-design.md)、[risograph](risograph.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f7f3ec",
    "surface": "#ffffff",
    "surface-strong": "#efe8db",
    "border": "#e0d6c2",
    "text": "#221f1a",
    "text-muted": "#5c564a",
    "primary": "#e2574c",
    "accent": "#2f9e8f",
    "chip-a": "#f2b705",
    "chip-b": "#7c5cff",
    "chip-c": "#2f9e8f",
    "chip-d": "#e2574c"
  },
  "radius": {
    "sm": "8px",
    "md": "14px",
    "lg": "22px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(34,31,26,0.08)",
    "md": "0 6px 16px rgba(34,31,26,0.10)",
    "lg": "0 16px 36px rgba(34,31,26,0.14)"
  },
  "font": {
    "sans": "'Poppins', 'Nunito', system-ui, sans-serif",
    "display": "'Poppins', 'Fraunces', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.4, 0.64, 1)"
  },
  "extra": {
    "terrazzo-size": "140px 140px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A repeating speckled-chip background pattern (`--terrazzo-size: 140px 140px`) built from radial dots in `--color-chip-a/b/c/d`, applied at low density to large surfaces and full density to accent zones, over a warm off-white ground. Radii stay soft and organic; the chips do the visual work, so structure stays calm and rounded.



### Defining traits

- Speckled chip pattern on solid ground
- Playful multicolor flecks
- Soft pastel or bold color chips
- Fresh, tactile, retro-modern

### Accessibility corrections (required)

- Never place body text directly over the full-density chip pattern — keep text on flat `--color-surface` or `--color-bg`, patterns on background/decorative zones only.
- Check `--color-text-muted` (#5c564a) against `--color-bg` (#f7f3ec) with 当前工程的对应校验; muted warm greys can drift below AA on warm off-white grounds.
- Ensure chip colors used for status/category badges (`--color-chip-a/b/c/d`) aren't the sole differentiator — pair with a label or icon for colorblind users.



### Do

- ✅ Vary chip density deliberately: low for large backgrounds, full for accent bands.
- ✅ Keep the base ground warm and neutral so chip colors pop without competing.
- ✅ Use soft, generous radii throughout — terrazzo reads as tactile and rounded, not sharp.

### Don't

- ❌ Don't run the chip pattern behind paragraphs of body text.
- ❌ Don't use more than 4-5 chip colors at once — it turns into confetti noise instead of terrazzo.
- ❌ Don't apply hard, high-contrast drop shadows — this style stays soft and light.

### Don't confuse this with…

*Commonly confused neighbors:* memphis-design, risograph.
