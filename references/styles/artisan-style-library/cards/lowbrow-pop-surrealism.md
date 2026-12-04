# Lowbrow / Pop Surrealism

Slug：`lowbrow-pop-surrealism`｜分类：亚文化与情绪｜上游年代：Late 20th century–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/lowbrow-pop-surrealism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Hyper-detailed cartoon-surrealist illustration with glossy airbrushed rendering
- Playful-but-unsettling juxtapositions (cute rendering, uncanny subject)
- Candy-bright palette against a dark or muted ground
- Kustom-kulture/hot-rod-adjacent thick black linework (keyline)

- 英文别名：pop surrealism, lowbrow art, kustom-kulture illustration, cartoon surrealism
- 上游所列来源：Late-20th-century Southern California gallery art movement (the Robert Williams / Mark Ryden circle) fusing hot-rod kustom-kulture linework, underground comix, and cartoon-surrealist illustration into fine-art gallery painting.
- 上游参考例：Robert Williams' 'Juxtapoz'-era hot-rod paintings; Mark Ryden's candy-bright porcelain-doll surrealism.（识别线索，不表示已实看或获资产授权）
- 易混风格：[pop-art](pop-art.md)、[psychedelic](psychedelic.md)、[dreamcore](dreamcore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#17151f",
    "surface": "#201c2c",
    "surface-2": "#2c2740",
    "text": "#f4eefc",
    "text-muted": "#b8aed0",
    "primary": "#ff5fa2",
    "accent": "#4fd8e0",
    "gold": "#ffcc33",
    "lineweight": "#0e0c14"
  },
  "radius": {
    "sm": "6px",
    "md": "16px",
    "lg": "32px",
    "pill": "999px"
  },
  "shadow": {
    "glossy": "0 10px 30px rgba(255,95,162,0.25), 0 2px 0 #0e0c14",
    "glossy-sm": "0 4px 14px rgba(79,216,224,0.25), 0 1px 0 #0e0c14"
  },
  "blur": {},
  "font": {
    "sans": "'Baloo 2', 'Nunito', system-ui, sans-serif",
    "display": "'Bungee', 'Baloo 2', 'Arial Rounded MT Bold', sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.4, 0.3, 1)"
  },
  "extra": {
    "candy-sheen": "radial-gradient(60% 45% at 30% 20%, rgba(255,255,255,0.35), transparent 60%)",
    "keyline-outline": "0 0 0 3px #0e0c14",
    "bg-image": "radial-gradient(120% 90% at 80% -10%, #2c2740 0%, #17151f 55%, #0e0c14 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A hyper-detailed cartoon subject rendered with glossy airbrushed sheen, wrapped in a thick black kustom-kulture keyline, sitting in candy-bright colors that pop hard against a dark or muted ground — the juxtaposition of "cute" rendering technique against a subtly unsettling subject is the whole point.



### Defining traits

- Hyper-detailed cartoon-surrealist illustration with glossy airbrushed rendering
- Playful-but-unsettling juxtapositions (cute rendering, uncanny subject)
- Candy-bright palette against a dark or muted ground
- Kustom-kulture/hot-rod-adjacent thick black linework (keyline)

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text` (#f4eefc) on `--color-bg` (#17151f) is near-white on deep plum-black — passes AA with a wide margin; verify with 当前工程的对应校验.
- `--color-text-muted` (#b8aed0) stays readable against both `--color-surface` and `--color-surface-2` — re-check if either surface tone is lightened.
- Dark-ink (`--color-lineweight`) labels on the bright primary/accent/gold fills are intentional and pass AA; never swap in light text on those same bright fills.
- The `--candy-sheen` highlight is decorative gloss only — keep it confined to the upper-left of a shape and never let it wash over body text.
- Overshoot "boing" animations on hover/modal-entrance must respect `prefers-reduced-motion` — fall back to a plain fade/scale without the bounce.
- Keep focus rings a solid gold outline with real offset; the keyline outline is structural, not a focus indicator.



### Do

- ✅ Wrap every raised surface in the thick black keyline — it's what makes flat candy color read as "painted," not flat-design.
- ✅ Keep the ground dark or muted so candy-bright fills pop; never put lowbrow color on a bright white ground.
- ✅ Let one detail per composition feel slightly uncanny — cute rendering, unsettling content is the joke.

### Don't

- ❌ Drop the keyline outline — without it this collapses into generic flat illustration or corporate-memphis blobbing.
- ❌ Play it entirely cute with no unsettling edge — that's just kawaii, not lowbrow/pop-surrealism.
- ❌ Use trippy warped 3D chrome type — that's acid-graphics' rave-flyer language, not this gallery-painting one.

### Don't confuse this with…

*Commonly confused neighbors:* pop-art, psychedelic, dreamcore.
