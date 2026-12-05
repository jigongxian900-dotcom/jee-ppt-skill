# Halftone

Slug：`halftone`｜分类：纹理、材料与渲染｜上游年代：Print heritage

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/halftone.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dot grids simulate tone via dot size
- Comic/newsprint texture
- Bold with CMYK registration feel
- Retro print nostalgia

- 英文别名：dot pattern, Ben-Day dots
- 上游所列来源：Newspaper/comic printing technique as aesthetic.
- 上游参考例：Comic books; Roy Lichtenstein; retro posters.（识别线索，不表示已实看或获资产授权）
- 易混风格：[pop-art](pop-art.md)、[risograph](risograph.md)、[comic](comic.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fdf6e8",
    "surface": "#ffffff",
    "surface-strong": "#fff2c9",
    "border": "#16130f",
    "text": "#16130f",
    "text-muted": "#4d463a",
    "primary": "#e0263b",
    "accent": "#1f6fd6",
    "yellow": "#f6c93b"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "3px 3px 0 var(--color-border)",
    "md": "5px 5px 0 var(--color-border)",
    "lg": "8px 8px 0 var(--color-border)"
  },
  "font": {
    "sans": "'Archivo Black', 'Helvetica Neue', sans-serif",
    "display": "'Bangers', 'Anton', 'Archivo Black', sans-serif",
    "mono": "'Courier New', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.9rem",
    "base": "1rem",
    "lg": "1.15rem",
    "xl": "1.5rem",
    "2xl": "2rem",
    "3xl": "2.75rem",
    "4xl": "3.75rem",
    "5xl": "5.25rem"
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)",
    "dot-grid": "radial-gradient(var(--color-primary) 32%, transparent 34%) 0 0/10px 10px",
    "dot-grid-blue": "radial-gradient(var(--color-accent) 32%, transparent 34%) 0 0/8px 8px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Tone is simulated with a repeating radial-gradient dot grid — `radial-gradient(var(--color-primary) 32%, transparent 34%) 0 0/10px 10px` — laid over flat color fields, exactly mimicking a CMYK printing screen where dot size, not opacity, carries the tone. A second offset dot grid in `--color-accent` at a slightly different scale (`8px`) simulates a mis-registered ink plate, the classic "almost aligned" comic-print look. Hard black outlines (`--color-border`) and flat offset shadows finish the printed-page illusion.



### Defining traits

- Dot grids simulate tone via dot size
- Comic/newsprint texture
- Bold with CMYK registration feel
- Retro print nostalgia

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Never place body text directly over a `--dot-grid` fill — the alternating dot/gap pattern destroys character recognition; keep all text on flat `--color-surface`.
- The two-plate registration trick (offset red/blue dot grids) can trigger visual discomfort at large scale or in motion — keep it static and confined to decorative panels, not full backgrounds behind interactive content.
- Respect `prefers-reduced-motion` for the ink-fill loading sweep; fall back to a static filled bar.



### Do

- ✅ Keep dot grids confined to background/decorative panels, never under body copy.
- ✅ Pair every filled shape with a thick black outline for that "printed line art" read.
- ✅ Use the offset dual-dot-grid trick sparingly, as a signature accent, not everywhere.

### Don't

- ❌ Put text on top of an active dot pattern.
- ❌ Round corners heavily — halftone reads as print, and print panels are square-ish.
- ❌ Use soft drop shadows — shadows here must be hard, flat offsets only.

### Don't confuse this with…

*Commonly confused neighbors:* pop-art, risograph, comic.
