# Samsung One UI

Slug：`one-ui`｜分类：扁平与平台系统｜上游年代：2018–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/one-ui.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Large rounded content zones, reachable UI
- Bottom-weighted layouts for one-handed use
- Soft neutral surfaces, clear color
- Calm, spacious Android skin

- 英文别名：One UI, Samsung design
- 上游所列来源：Samsung, One UI (2018).
- 上游参考例：Samsung Galaxy phones.（识别线索，不表示已实看或获资产授权）
- 易混风格：[material-design-3](material-design-3.md)、[fluent-design-2](fluent-design-2.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f5f6f8",
    "surface": "#ffffff",
    "surface-strong": "#eef1f6",
    "border": "#e1e5ec",
    "text": "#1c1c1e",
    "text-muted": "#6b7079",
    "primary": "#1259e3",
    "accent": "#0091ff"
  },
  "radius": {
    "sm": "14px",
    "md": "20px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(28, 28, 30, 0.06)",
    "md": "0 6px 18px rgba(28, 28, 30, 0.08)",
    "lg": "0 16px 36px rgba(28, 28, 30, 0.1)"
  },
  "font": {
    "sans": "'SamsungOne', 'SF Pro', -apple-system, system-ui, sans-serif",
    "display": "'SamsungOne', -apple-system, system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.25, 0.1, 0.25, 1)"
  },
  "extra": {
    "reach-zone-radius": "32px",
    "bottom-safe-pad": "28px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Large, generously rounded content zones (`--radius-lg: 28px`, up to `--reach-zone-radius: 32px`) pushed toward the bottom of the screen, with a reserved `--bottom-safe-pad: 28px` so primary actions always sit in one-handed thumb reach. Surfaces are soft neutral grey/white with a single confident blue for interaction, never competing with content.



### Defining traits

- Large rounded content zones, reachable UI
- Bottom-weighted layouts for one-handed use
- Soft neutral surfaces, clear color
- Calm, spacious Android skin

### Accessibility corrections (required)

- Bottom-weighted layouts must still keep top-of-screen content reachable and readable — don't sacrifice upper-screen contrast/legibility just because primary actions live low.
- Verify `--color-text-muted` (#6b7079) against `--color-surface-strong` (#eef1f6) with 当前工程的对应校验, since One UI's soft neutral-on-neutral palette can read lower contrast than it looks.
- Touch targets in the reach zone should be no smaller than 44×44px, consistent with the platform's own one-handed-use rationale — treat this as a hard floor, not a suggestion.



### Do

- ✅ Push primary actions and key content toward the bottom third of the viewport on mobile.
- ✅ Use large, consistent radii (`--radius-lg`/`--reach-zone-radius`) across all major content zones.
- ✅ Keep the palette to soft neutrals plus one confident blue — avoid introducing competing accent hues.

### Don't

- ❌ Don't place primary CTAs at the very top of a mobile layout — it defeats the reachability premise.
- ❌ Don't mix in sharp corners; every zone-level surface should share the same rounded language.
- ❌ Don't add heavy shadows or high-contrast borders — One UI stays soft and low-contrast between surfaces.

### Don't confuse this with…

*Commonly confused neighbors:* material-design-3, fluent-design-2.
