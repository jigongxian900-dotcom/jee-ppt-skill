# Retro Americana / Diner

Slug：`americana-diner`｜分类：亚文化与情绪｜上游年代：1950s revival

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/americana-diner.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Chrome, red vinyl, checkerboard floors
- Neon signage, script + bold slab type
- Cherry red, cream, turquoise
- Nostalgic, wholesome, kitsch

- 英文别名：diner, 50s Americana, rockabilly
- 上游所列来源：Nostalgic 1950s US diner/roadside culture.
- 上游参考例：50s diners; Route 66 signage; Coca-Cola retro.（识别线索，不表示已实看或获资产授权）
- 易混风格：[googie](googie.md)、[streamline-moderne](streamline-moderne.md)、[pop-art](pop-art.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fdf6e3",
    "surface": "#ffffff",
    "surface-strong": "#fff8ea",
    "border": "#1a1a1a",
    "text": "#1a1a1a",
    "text-muted": "#5c5346",
    "primary": "#d62828",
    "accent": "#1fb6b0",
    "chrome": "#c9ccd1"
  },
  "radius": {
    "sm": "4px",
    "md": "10px",
    "lg": "18px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 0 rgba(26,26,26,0.9)",
    "md": "0 4px 0 rgba(26,26,26,0.9)",
    "lg": "0 8px 0 rgba(26,26,26,0.9)",
    "neon": "0 0 6px rgba(31,182,176,0.7), 0 0 16px rgba(31,182,176,0.4)"
  },
  "font": {
    "sans": "'Helvetica Neue', Arial, sans-serif",
    "display": "'Pacifico', 'Brush Script MT', cursive",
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)"
  },
  "extra": {
    "checker": "repeating-linear-gradient(45deg, #1a1a1a 0 10px, #fdf6e3 10px 20px)",
    "chrome-edge": "linear-gradient(180deg, #f4f4f4, #b8bcc2 50%, #f4f4f4)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A hard offset "chip" shadow (`0 4px 0 rgba(26,26,26,0.9)`, no blur) under every raised surface, like a laminate counter edge, combined with a black checkerboard strip (`--checker`) as a section divider and neon teal glow (`--shadow-neon`) on accents. It reads as chrome diner signage, not a soft SaaS card.



### Defining traits

- Chrome, red vinyl, checkerboard floors
- Neon signage, script + bold slab type
- Cherry red, cream, turquoise
- Nostalgic, wholesome, kitsch

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Neon teal glow (`--shadow-neon`) is decorative only — never rely on it as the sole focus indicator; pair with a solid, high-contrast outline for focus-visible states.
- Script display font (`--font-display`) must be limited to short labels/headlines; verify body copy stays in `--font-sans` at readable weight/size.
- The full-bleed `--checker` pattern behind text fails contrast easily — keep it to thin strips or low-opacity texture, never directly behind paragraph text.



### Do

- ✅ Use hard offset shadows (no blur) consistently — it's what separates this from generic flat design.
- ✅ Reserve neon-teal glow for accents/badges/CTAs, not entire surfaces.
- ✅ Keep the checkerboard motif thin and structural (strips, borders) rather than a full background fill.

### Don't

- ❌ Soften the hard shadows into blurred drop-shadows — that kills the diner-signage feel.
- ❌ Set body paragraphs in the cursive display font.
- ❌ Mix in cool minimalist grays — commit to cream, cherry-red, chrome, and teal.

### Don't confuse this with…

*Commonly confused neighbors:* googie, streamline-moderne, pop-art.
