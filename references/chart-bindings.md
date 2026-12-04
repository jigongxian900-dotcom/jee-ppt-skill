# 通用原生图表绑定：Excel数值、图表缓存、正文和形状

本模块把上一轮按国家、页号和固定对象写死的刷新逻辑，改成可声明的表达式和稳定对象引用。它不判断因果，不自动改写业务观点，也不是PowerPoint后台自动事件。

## 输入与运行

在源deck中加入`bindings`（兼容`chart_bindings`），使用`schema: slide-master/chart-bindings/v1`。先计算源JSON的绑定，再由内部引擎正常制作。构建后附加绑定元数据和page_id：

```python
from chart_bindings import apply_initial_bindings, attach_bindings, refresh_pptx
bound = apply_initial_bindings(deck)
build_native_pptx(bound, "deck.pptx")
attach_bindings("deck.pptx", deck=bound)
```

实际Excel改数、保存并关闭后，执行显式刷新：

```powershell
python scripts/chart_bindings.py deck.pptx --out deck-refreshed.pptx --report refresh-report.json
```

也可通过`--bindings bindings.json`提供外部绑定。默认从PPTX内置元数据读取，不依赖固定目录或独立源JSON。输入文件不覆盖；同一路径会失败。

## 可复用声明

下面的收入数据只是合成样例，单位由调用者的内容契约说明。模块不内置国家、业务类型、页号或经营公式：

```json
{
  "schema": "slide-master/chart-bindings/v1",
  "charts": {
    "revenue": {
      "page_id": "revenue-overview",
      "chart_component_id": "recurring-revenue"
    }
  },
  "bindings": [
    {
      "id": "sum",
      "target": {"page_id": "revenue-overview", "shape_name": "revenue-sum"},
      "property": "text",
      "template": "实际收入 {value:,.1f} 万元",
      "value": {"op": "sum", "chart": "revenue", "series": "实际"}
    },
    {
      "id": "gap",
      "target": {"page_id": "revenue-overview", "shape_name": "revenue-gap"},
      "property": "text",
      "template": "距目标尚差 {value:,.1f} 万元",
      "value": {
        "op": "difference",
        "args": [
          {"op": "sum", "chart": "revenue", "series": "目标"},
          {"op": "sum", "chart": "revenue", "series": "实际"}
        ]
      }
    },
    {
      "id": "progress",
      "target": {"page_id": "revenue-overview", "shape_name": "progress-fill"},
      "property": "width",
      "base_shape": {"page_id": "revenue-overview", "shape_name": "progress-track"},
      "range": [0, 1],
      "value": {
        "op": "ratio",
        "args": [
          {"op": "sum", "chart": "revenue", "series": "实际"},
          {"op": "sum", "chart": "revenue", "series": "目标"}
        ]
      }
    }
  ]
}
```

`chart_component_id`与`shape_name`对图表引用等效。chart形状名来自组件ID，文字/形状名来自原生primitive的ID。全稿唯一形状名可省page_id；重复ID必须给page_id。attach时将源页面ID写入稳定页面名称，后续调换页序不影响查找。

## 表达式

表达式仅有固定操作，不执行Python、JavaScript或`eval`。

- `sum/mean/last/min/max/count`：`chart`、`series`。series可为名称或从0开始的索引。
- `value`：还需`category`，可为类别名称或从0开始的索引。
- `cell`：读取某图表嵌入工作簿的`cell: C4`，可加`sheet`。只在实际工作簿刷新中可用；源JSON初始计算没有单元格，须用类别选择。
- `difference/add/multiply/ratio/percent_change`：两个`args`。percent_change＝(当前值/基准值−1)×100。
- `gt/ge/lt/le/eq/ne`：两个`args`，返回布尔值。
- `if`：`test`、`then`、`else`，只计算被选择的分支。条件文案由作者明确声明，不由模块猜测。
- 数字、字符串、布尔值是字面量。没有值、NaN、无穷值、未知操作都失败。

文本可使用`template`和`fields`，例如`"fields": {"actual": {...}, "goal": {...}}`配合`"template": "实际{actual:.1f} / 目标{goal:.1f}"`。模板只允许命名字段和数字格式，拒绝属性访问、下标访问和嵌套格式。

宽度值是比例。必须提供`base_width`（画布px）或`base_shape`，避免每次刷新在已改变的宽度上重复缩放。默认允许范围0—1，可显式设置其他范围；超范围要复核，不能静默截成100%。

## 缺失与审核

0是有效值。None不是0。聚合遇缺失默认`review_required`；只有显式`missing: skip`才跳过缺失。全部缺失仍要求复核。分母0、固定轴域越界、公式没有Excel重算缓存、混合字样需要重设计时，刷新停止且不写出半成品。CLI退出码3表示需复核，2表示声明或输入错误。

不根据“增长”自动宣称“改善”。条件文案应按业务方向声明。例如响应时间更短是否达标，需由绑定条件和业务口径共同决定。

## 保真与边界

1. 读取嵌入xlsx的实际单元格。缓存与单元格矛盾时，以工作簿为本次刷新输入。
2. 使用原生图表`replace_data`刷新缓存，保留图表对象、颜色、轴域、绘图区、线型和样式。
3. 恢复原始工作簿字节，保留其中的公式、格式和非图表单元格；不以重新生成的简化工作簿覆盖原源。
4. 更新整块绑定文字时，保留统一的字体、字号、颜色、粗体、斜体和段落属性。多个不同字样且文本变化时要求复核，避免静默把强调关系抹平。
5. 页面重排依赖稳定page_id，不能靠幻灯片序号推断业务对象。
6. `chart_binding_receipt`提供派生结果，但审查必须调用`initial_binding_receipt(deck)`重新计算，不能信输入自报的回执。无绑定时，输入伪造回执不构成证据。

当前只支持通过明确单元格范围引用的类别图表：柱、条、折线、面积、饼与环。XY/scatter、多层类别、不一致类别源、外部工作簿、没有Excel公式缓存的公式重算不在本模块范围，明确失败。它不能自动增删页面或为任意数据范围重设计版式。工作簿公式应先在Excel实际重算。

单元测试验证两个不同合成业务与多图、换页序、工作簿/cache一致、样式、异常处理和输入不变。真实Office渲染、实际Excel编辑和审美评阅仍须由交付任务独立完成。


## 类目柱图的语义点填色

`property: "chart_point_fill"` 使用 `target: {"chart": "sales", "series": "实际", "category": "大客户"}` 定位已声明图表、唯一系列名和唯一类别名。`value` 复用既有表达式，可用 `if` 与比较返回 `#RRGGBB`；不接受颜色名称或透明度。文字判断与颜色需各声明绑定并使用一致条件，不自动理解自然语言判断。

首次绑定写入源图表 `spec.point_colors`；显式刷新从内嵌 Excel 取数、更新缓存，再更新对应原生点填色。支持 bar/column，包括其堆积形式；不支持组合图、折线、饼图、散点、矢量瀑布。不得将缺失观测当零。未知或重名系列/类别、缺失点、非法颜色、非支持图型均失败且不写输出。仅选中点填色改变，未选点与数量几何不因颜色绑定改变。仍不是 Office 自动事件；必须运行 refresh 并复核实际画面。

## 显式刷新保护（2026-11-12）

refresh_pptx(..., expected_source_sha256=调用者已检查的源文件哈希)可拒绝旧版本请求；不传则不能识别调用者的陈旧认知。输出必须是不存在的新路径，保存为同目录临时文件、验证可重开并复查源哈希后提交副本。原源文件及已有输出不覆盖；返回requires_visual_review=True，必须重新看最终画面。

property="notes" 的 target 严格为 {"page_id":"稳定页面ID"}，用同样的value/template/fields计算。该绑定替换该页整段演讲者备注正文，不推断或保留正文内未声明段落；其他未绑定页面的备注不变。不要将此当作自动查找相关备注。

review_checks为 [{"test":封闭布尔表达式,"reason":"需重审原因"}]；True触发BindingReviewRequired且不写输出，非布尔测试拒绝。边界由作者明确指定，不能自动发现所有风险。刷新成功只证明显式绑定与包结构完成，不等于语义、布局或审美放行。


CLI 的 --report 也必须使用不存在的新路径，且不得与显式或默认 PPTX 输出重合。已有文件（含输入硬链接）和符号链接会在刷新前拒绝，报告使用独占创建。若刷新成功后报告创建失败，返回非零并在标准输出保留 refresh_result，不能把已有 PPTX 当作未生成而盲目重试。此保护不等于所有命令行工具均已完成路径审计。

## 可选保样式缓存刷新（2026-11-16）
`--preserve-chart-style` / `refresh_pptx(..., preserve_chart_style=True)` 仅更新已有类别图表的数据缓存叶子，保留图表中其他 XML 语义、原引用公式、数值格式及完整内嵌工作簿。系列/点数量必须不变，缓存须存在且有效；范围扩张、缺失缓存、多级类别、XY 等不支持情形拒绝并要求复核，不静默退回重建。默认路径不变。这里不是整个 PPTX 字节级保真或任意旧图表编辑，也不自动刷新未声明文字。显式 chart_point_fill 绑定仍可按作者意图改变点样式。

新 PPTX 使用同目录临时文件验证后，以硬链接独占发布，随后清理临时名称；竞争出现的已有输出不会被替换。不支持此文件系统操作时安全失败，没有覆盖/复制回退。真实部署需相应本地文件权限。报告和最终文件都必须使用新路径。
