# 原生源片段导入

当源 PPTX 已有准确的复杂流图、排名或原生图表，而逐流数据不足以重建时，使用 `scripts/native_fragment.py` 的 `import_fragment`。它复制源 OOXML 对象及独立的依赖，不生成截图，也不声称补齐源数据。

```python
from native_fragment import import_fragment

receipt = import_fragment(target_slide, {
    'source_pptx': 'D:/absolute/source.pptx',
    'source_page': 51,
    'shape_paths': ['7', '8', '25', '26'],
    'box': [80, 160, 1100, 480],
    'name_prefix': 'migration--',
})
```

`source_page` 从 1 开始。所有坐标使用 96 dpi 像素。`box` 为目标区域，使用居中的等比 contain；目标比例不同会保留空白，不能拉伸图形。

通过`build.py`或`produce.py`构建时，片段`source_pptx`的相对路径与图片路径一样，相对输入JSON目录解析。直接调用`import_fragment`的相对路径仍相对调用进程；可移交的制作源包应包含原生来源和预览素材，不依赖作者机器的绝对路径。

选择器三选一：

- `shape_names`：非空、唯一的顶层对象名称列表。源页重名时明确拒绝，改用索引。
- `shape_paths`：从 0 开始的顶层索引字符串列表。`3/1` 等子项路径当前明确拒绝；选择顶层 group 会完整保留其嵌套对象。
- `source_box: [x,y,w,h]`：仅选择 xfrm 矩形完全包含在窗口内的顶层对象，同时保留窗口内的空白。其他选择器按所选对象的 xfrm union 映射。

可选 `mapping_box: [x,y,w,h]` 独立于选择器，只改变源映射窗口与留白，不会增减选中对象。它必须包含所有选中对象的原 xfrm 边界。未提供时仍使用上述原选择范围；后续文字调整不重新计算选择 bbox。

## 指定文字调整

仅在需要放大或重排准确源标签时，传入 `text_overrides`。键为源页内唯一、且被选中的原生对象名称；目标对象必须直接包含 `p:txBody`。不存在、重名、未选择、非原生文本或未知字段均拒绝，且不写入目标 slide。

```python
spec['mapping_box'] = [28.8, 225.6, 916.8, 412.8]
spec['text_overrides'] = {
    'rank_label_01': {
        'font_size_pt': 10.5, 'font': 'Microsoft YaHei',
        'x': 32, 'y': 250, 'w': 130, 'h': 26,
        'align': 'right', 'vertical_anchor': 'center',
        'color': '#1E271B',
    },
}
```

所有字段均可省略，空字典保持默认。字号以源对象 pt 设置，再由外层 group 等比放大；坐标和尺寸为源页 96 dpi 像素，修改 `p:spPr/a:xfrm`，不修改外层 group。数字须有限；字号和宽高须为正，坐标允许零。仅允许 `left/center/right` 与 `top/center/bottom`。`color` 必须为 `#RRGGBB`；未显式指定时保留各 run 的原颜色和粗体。

字号、字体和颜色更新覆盖所有 `a:rPr`、`a:defRPr` 与 `a:endParaRPr`；指定字体时同时设置 Latin 和 East Asian 字体。指定字号时明确关闭该文本框的自动缩字，不会为塞入框内静默减小字体。调用者仍须检查实际文字溢出。

调整后的文本框必须完全位于原映射窗口或显式 `mapping_box` 内，否则拒绝并要求扩大映射窗口；不会静默裁掉。当前仅允许顶层文本对象修改几何，嵌套 group 内文本可调整字号、字体、颜色和对齐，修改其几何会明确拒绝。此限制避免把 group 内部局部坐标误当源页坐标。

回执新增 `text_overrides_applied`，逐项记录原名称、调整字段、前后几何及自动缩字状态；`original_geometry_preserved_except_declared_overrides` 表明只有已声明的文本框几何可变。其他对象 XML、所有 `custGeom` 和自由曲线控制点保持原导入结果。

导入器增加一层 `p:grpSp`，通过 `off/ext/chOff/chExt` 映射源坐标。内部 freeform 路径、Bezier 控制点、已有嵌套 group 与对象相对位置保持原 XML。边界依据 xfrm，不是包含旋转、线宽与阴影的视觉外沿。

## 复制与隔离

每次调用建立新的 clone 上下文。源 chart、内嵌 workbook、图片及支持的 XML 依赖递归复制到目标包；独立调用间不共享这些对象。分配无冲突 partname、新 rId 与所有嵌套对象的 shape id。所选对象间的连接点引用同步改写；连接到未选择对象时拒绝。

源对象的显式属性和文字原样保留。形状的 theme scheme color、显式字体标记与可解析的 fill/line/effect style reference 转成源主题属性；chart 缺少独立 themeOverride 时附上源主题 override。不会复制源母版或布局。源文字未显式给出的字号、字体等默认属性仍可能继承目标默认值，必须通过实际 Office 渲染检查。

依赖白名单在脚本 `ALLOWED`。外部关系、未知关系、placeholder 的母版/布局继承、缺失关系、重复 shape id、二进制对象带依赖等情况均明确报 `FragmentImportError`。失败不自动改用图片。所有支持范围检查在目标 slide 插入对象之前执行。

## 回执与验收

返回 JSON 可序列化回执，包含源路径/页码/哈希、对象名称与索引、shape id 映射、依赖列表、映射范围、等比缩放和编辑边界。调用者负责保存回执、保存目标 PPTX，并重新打开。原生 chart 工厂类型在重开时由 content type 恢复；不要以保存前的通用 Part 类型推断图表不可编辑。

执行 `scripts/test_native_fragment.py -v` 检查：

- chart cache 与内嵌 workbook 数值一致，保存重开后可读取；
- 图片、chart 与 workbook 多次导入独立，单次修改不会串改；
- 嵌套 group、freeform 与 cubic Bezier 控制点保持；
- shape id 唯一、无外部关系、源文件哈希不变；
- 不支持的关系或子项路径原子拒绝。

测试采用合成 fixture，不代替真实源检查。实际生产还需比较源和目标的 chart cache/workbook、保留原文与自由曲线，并在 PowerPoint 做打开、渲染、编辑、保存和重开。源图表若原本缓存与 workbook 不一致，本导入器会保留原状，应报告该源问题，不能冒称已校正。

HTML 预览可另用源片段截图；PPTX 层必须调用此导入器生成原生对象。源几何保留不等于获得了逐流业务数据。Sankey 或排名保留为可编辑图形时，应标明“源原生图形保留”，不能标成“基于逐流数据重建”。
