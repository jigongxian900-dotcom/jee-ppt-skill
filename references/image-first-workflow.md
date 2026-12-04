# 从整页设计到可编辑交付

给新稿或整套改版确定一种能贯穿各页的画面，再用 HTML 和原生 PowerPoint 对象保留关键关系。同页复刻已经有明确参考时，直接使用该图定位标题、主角、图表和文字净区。

## 1. 用一张最有代表性的内页定调

写清读者要得出的判断，准备真实上屏文字、图表原值和证据。选视觉主角，安排材料、光向、字形和读序。准备多个风格时，候选共用同样的事实和文案，通过构图、媒介和读序产生区别。需要一次看多类页面时，为每种风格准备一张 16:9 的 3×2 总览，用同一组代表页比较。

把整页构图编成生图请求。用已有蓝图中的实际句子填写以下键。

| 键 | 要写的内容 |
| --- | --- |
| `takeaway` | 这一页帮助观众得出的结论 |
| `scene` | 主体、动作或主要证据在画面中的位置 |
| `reading` | 第一眼看到哪里，如何读到证据和判断 |
| `style` | 本套媒介、底色、光向、字形和强调色 |
| `on_slide` | 逐条填写实际要出现的文字 |
| `reading_mode` | 投屏用 `presentation`，经营自读等用途用 `report` |
| `chart` | 有复杂图表时写 `question`、`form`、`encoding`、`hierarchy`、`labels` 和 `check`。把真值、尺度与直标放进对应字段 |

```sh
python scripts/compile_slide_prompt.py --brief slide.json --out image-prompt.txt
```

用可用的生图工具发出该请求。按顺序附上实际参考图，在 `reference_roles` 说明各图用于认主体、定风格还是保留证据。选定母图后用 `--deck-style deck-style.json` 复用，其中包含 `style`、`master_image` 和可选 `background_image`。续页蓝图填 `shot`，按本页内容换镜头和构图。只参考材质色板时用 `--style-only`，并以 `swatch_image` 指定色板。

提示词编译器会追加本地保存的 Oil Slide [设计基线](styles/oil-slide-upstream/references/design-baseline.txt)。完整提示词方法及画风参见 [Oil Slide 上游](https://github.com/oil-oil/oil-slide/tree/main/oil-slide/references) 和 [MIT 许可](styles/oil-slide-upstream/LICENSE)。保存实际生成且选中的画面，逐字核对文案，并按原值检查图形位置与几何比例。

## 2. 拆层并制作

用选中的画面校对主体和文字框的实际大小、基线、裁切、遮挡和净区。光影与底纹做无字底面；保留产品照片、实验图和真截图的身份与比例。文字、表格、图表和连线在 HTML 主稿建立相应对象，导出 PPTX 时保留可编辑层。按实际图和工作簿确认更新数据的效果。

参考图同时含纹理和密集表格时，可以调用已安装的 SlideMuse 单页离线后端。按 [SlideMuse 还原说明](https://github.com/helloo1568/slidemuse/blob/main/references/editable-backend.md) 准备 `page_request.json` 和 `manifest.json`。核对无字底图，将标题与正文、合并单元格和逐格样式写入清单，再运行编译与校验。

```sh
python scripts/rebuild_with_slidemuse.py --slidemuse "path/to/slidemuse" --page "work/pages/page_001" --output "work/rebuilt.pptx"
```

常规 HTML 与 PPTX 可以由现有本地构建工具独立生成。

## 3. 同尺寸复核字形与编辑

并看选中的图、浏览器和 PowerPoint 实渲。标题按实际可见笔画校准字面、粗细、行距、错位和遮挡关系。纹理或笔势决定画面的标题可保留为透明、可替换的独立图层。直接改字的版本沿同一构图用活字重排。在实际背景检查透明边缘、色温和残留旧字，正文保留原生文字。

放到半宽看重点和读序，原尺寸核对字形、读数和图表比例。对可编辑成稿，在桌面 PowerPoint 副本里改一个文字元素或代表单元格，保存重开。按实际对象交代是可改字、可改图形、可编辑数据还是可换图片。
