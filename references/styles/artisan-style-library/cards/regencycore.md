# Regencycore

Slug：`regencycore`｜分类：亚文化与情绪｜上游年代：2020–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/regencycore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Pastel florals, empire silhouettes, pearls
- Ornate script, gilt frames
- Soft romantic period palette
- Aristocratic, dreamy, floral

- 英文别名：Bridgerton aesthetic, Regency
- 上游所列来源：Regency-era romance revival (Bridgerton, 2020).
- 上游参考例：Netflix 'Bridgerton'.（识别线索，不表示已实看或获资产授权）
- 易混风格：[coquette](coquette.md)、[baroque-rococo](baroque-rococo.md)、[grandmillennial](grandmillennial.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fbeef0",
    "surface": "#fffaf6",
    "surface-strong": "#f6e0e4",
    "border": "#e3b8c2",
    "text": "#4a2c3a",
    "text-muted": "#8a6274",
    "primary": "#c1436a",
    "accent": "#c9a35c",
    "sage": "#8fa583"
  },
  "radius": {
    "sm": "8px",
    "md": "16px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(193, 67, 106, 0.10)",
    "md": "0 8px 20px rgba(193, 67, 106, 0.14)",
    "lg": "0 18px 36px rgba(193, 67, 106, 0.16)"
  },
  "font": {
    "sans": "'Cormorant Garamond', Georgia, serif",
    "display": "'Great Vibes', 'Snell Roundhand', cursive",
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
    "gilt-frame": "1px solid var(--color-accent)",
    "gilt-outer": "2px solid var(--color-border)",
    "floral-wash": "radial-gradient(120% 100% at 100% 0%, rgba(201,163,92,0.14), transparent 55%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A double gilt frame — a 1px inner `--gilt-frame` line in `--color-accent` plus a 2px outer `--gilt-outer` line in `--color-border` — wraps every card and panel like a miniature portrait frame, with a soft floral radial wash (`--floral-wash`) bleeding from one corner and a script display face (`--font-display`) for headings.



### Defining traits

- Pastel florals, empire silhouettes, pearls
- Ornate script, gilt frames
- Soft romantic period palette
- Aristocratic, dreamy, floral

### Accessibility corrections (required)

- Script display font (`--font-display`) must never carry body copy or long labels — restrict it to short headings/titles; verify legibility separately from `--font-sans` body text.
- `--color-text-muted` (#8a6274) on `--color-bg` (#fbeef0) needs a 当前工程的对应校验 pass — dusty rose-on-pink pairings often sit right at the AA edge.
- Gilt frame lines are thin (1-2px) and decorative — ensure focus-visible states use a thicker, higher-contrast solid outline distinct from the frame.



### Do

- ✅ Frame every card/modal with the double gilt-line motif for a consistent "portrait" feel.
- ✅ Reserve the script `--font-display` for short, ornamental headings only.
- ✅ Let the floral wash gradient bleed from a consistent corner across all surfaces.

### Don't

- ❌ Don't set body paragraphs in the script font — it becomes illegible at length.
- ❌ Don't skip the gilt frame on any card-like surface; an unframed card looks unfinished, not minimal.
- ❌ Don't push saturation past dusty pastel — regencycore stays soft, not neon-bright.

### Don't confuse this with…

*Commonly confused neighbors:* coquette, baroque-rococo, grandmillennial.
