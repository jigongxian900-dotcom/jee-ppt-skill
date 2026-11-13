# 原生图表与嵌入Excel

`column/bar/line/area/pie/doughnut/scatter`由内部native_pptx输出原生PowerPoint图表并附嵌入工作簿。`waterfall`可显式选下述原生路线；默认瀑布及progress等语义矢量图仍是形状，不能混称Excel联动。

## 保留设计控制权

- `legend`：显示/隐藏图例。
- `value_min/value_max/value_major_unit/number_format`：轴域、主刻度和数字格式。
- `data_labels/data_label_size/data_label_number_format/data_label_position`：按实际图型配置。导入堆积柱的`outEnd`会被Office拒开；可用`ctr`加逐点偏移，逐点明确数字格式与`show*`，不能靠隐式继承。其它图型不据此禁用外置标签。
- `data_label_points: {"实际": ["1月", "10月"]}`：仅显示指定系列/类别的原生数值标签，其余隐藏；省略则保留既有全开/全关行为。未知系列/类别、缺失值及scatter选择拒绝；需实看Office确认显示。
- 饼/环的 `colors` 按类别顺序着色，可明确区分已完成与尚余目标；不把配色含义交给默认数组。
- `gap_width/overlap`：柱间距和系列重叠。
- `line_width/marker_size`：折线与标记，marker_size=0隐藏。
- `plot_area:{x,y,w,h}`：相对图框的内绘图区，0—1范围。图框须给外置原生标签留空间，偏移可能被边缘钳制；外部连接线按实际Office绘图区核对，不只按声明坐标放置。
- `category_label_position:low/high/next_to_axis`：月份或类别标签在图的低端、高端或轴旁；正负柱图可将月份移到负值下方，避免零线数据标签黏连。
- `transparent_background`：默认透明。图框和绘图区不遮挡整页设计。

字形、颜色、尺寸、间距与轴域仍是设计责任。为可编辑而回退默认主题、固定图例和拥挤数据标签，不算完成。

## 三层联动分别验收

1. 工作簿值：在实际Excel改数，保存关闭。
2. 图表值：PowerPoint缓存与图形需与工作簿一致。自动刷新失败时，在激活的工作簿上下文显式`SetSourceData('=Sheet1!$A$1:$C$13',2)`后Refresh，再保存关闭重开。
3. 关联文字与形状：图外同比、年度进度、大数和判断不属于Excel原生自动公式。必须提供明确刷新动作或移入原生数据标签；不能留下旧结论。刷新需保留文字字体、字号、字重与颜色。

原生图表值编辑与增删系列/月份不是同一个验收。固定轴域数据越界时需要重新设计，不能默默截断。测试副本与业务原值分开交付。

## 自生成原生瀑布（按需使用）

在已有waterfall spec设置 `native_waterfall: true`，继续使用`data.start/changes/end`；无需导入旧图。这是带透明基座的原生堆积柱，不是Office专用waterfall类型。默认矢量路线不变。SVG预览仍走矢量排版，原生PPT必须另看Office实图。

- 支持正/负贡献，起点与每个累计端点须非负，类别名称唯一且固定。可选end仅在初次生成对账；编辑后由新输入计算终值。轴从0开始，固定上界须容纳全部累计值，不能只检查单个贡献。
- `waterfall_colors`以`increase/decrease/total`声明语义色；`data_label_color`独立于轴文字。`value_decimals`控制金额精度。标签仅支持center或inside_end；薄柱需实看标签，不用默认浅/深色代替对比检查。不支持逐点色、逐点标签选择或通用colors数组。
- 嵌入Sheet1黄色F列是唯一输入：F2为起点，其后为各项贡献。最后一行F和B:E/G是公式。只改有限数值，不改类别、行数或公式。零贡献保留类别但无柱及金额标签；缺失值不是零，会拒绝刷新。
- 在实际Excel计算、保存关闭后运行`scripts/chart_bindings.py edited.pptx --out refreshed.pptx --report refresh.json`。即使没有图外绑定也校验图内契约；缺输入、旧/缺公式缓存、负累计、越轴或结构变化均在输出前拒绝。
- 图外文字复用[通用声明式绑定](chart-bindings.md)，使用`base/increase/decrease/total`系列；净变动可取total终点减起点。标题、判断需作者明确声明条件，不会自动推理或后台刷新。
- 这条路线暂不生成随数据联动的累计连接线。需要连续路径或更精细标签时，可保留矢量路线并声明源数据重建；不能把技术可编辑性当作视觉胜出。公式验证走本契约，现有audit_pptx对公式仍非完整核验。

三层联动以当前样稿的实际Excel修改、保存重开和Office读图为准。过去的定页刷新脚本不是通用能力证明；通用绑定也不承诺任意业务公式、任意PPT或自动Office事件。
