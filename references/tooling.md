# Slide Master 工具运行与内部生产链

## 独立生产原则

所有生产决策和流程由 `slide-master/SKILL.md` 负责。运行时不得调用、导入或路由到其他 PPT Skill。普通运行库（Python、python-pptx、Pillow、浏览器、PowerPoint/Office）是实现工具，不是外部 Skill 后端。

## 当前内部入口

| 任务 | 命令/工具 | 结果 |
|---|---|---|
| 只读检查输入与运行库 | `<python> scripts/preflight.py input.json --out runtime.json` | schema与内部运行环境状态 |
| 生成HTML/SVG | `<python> scripts/build.py input.json --out output` | source.json、scenes.json、page-*.svg、index.html、Scene v1与chart-quality.json |
| 生成原生可编辑PPTX | `<python> scripts/build.py input.json --out output --pptx` | 上述文件及slide-master-samples.pptx |
| Scene v1校验 | `<python> scripts/validate_scene.py scene.json` | 已声明的page/object/source/dependency校验 |
| 变更影响 | `<python> scripts/scene_impact.py scene.json --changed source-id` | 已登记依赖的影响对象/页面 |
| 图表质量审计 | `<python> scripts/chart_quality.py source.json --out chart-quality.json` | 图表语义、结构和部分布局风险检查 |
| PPTX结构/工作簿核验 | `<python> scripts/audit_pptx.py deck.pptx` | 包结构、支持的图表缓存与内嵌工作簿核验 |
| 交付证据核对 | `<python> scripts/delivery_check.py ...` | 按回执与文件哈希检查交付状态 |
| 项目阶段门禁（可选） | `<python> scripts/workflow_gate.py project.json --phase production|review|export` | 内容冻结、设计版本、页面评审、Owner批准与并行计划结构检查 |

## 运行环境

- 本机已验证环境：Python 3.12.13、python-pptx 1.0.2、Pillow；Microsoft PowerPoint 16.0可用于实际渲染/编辑验证。
- 跨机器必须重新探测Python、python-pptx、Pillow、中文字体、浏览器和Office能力；不得假定环境一致。
- 运行库缺失时明确标记unavailable；不自动安装、不恢复已归档的 `open-pptd-chart-pipeline` 或 `open-pptd`。

## 原生编辑边界

- `primitives` 支持text、rect、dot、path等明确实现的对象；文本和形状可原生选中编辑。
- `kpi` 由本技能编译成文本/形状；修改文本不会自动重算几何，需同步修改或从源数据重建。
- Office原生 `chart` 支持类型以 `native_pptx.py` 明确实现者为准；支持时嵌入工作簿。必须验证缓存、工作簿、Office保存重开与重新渲染；未通过时将 `data_editable=false`，仅保留 `source_regenerable=true`。
- `waterfall` 默认与 `dumbbell`、`bullet`、`combo`、`distribution` 一样为可编辑形状图，不是Excel图表。仅显式启用 `native_waterfall` 且满足支持条件、通过实际编辑验证时，输出带工作簿的堆积柱模拟瀑布；范围与显式刷新见 `native-excel-charts.md`。
- `table_chart` 当前作为原生PowerPoint表格输出，不得称为原生数据图表。
- SVG/HTML与PPTX共享源数据和场景契约，但不承诺跨格式自动双向同步。
- 图片对象只可作为图片替换/裁切；不得把整页图片称为文字或图表可编辑。

## 图表视觉默认值

- `chart.spec.gridlines` 默认 `none`；显式 `subtle` 才显示3条低对比水平辅助线，`major` 才显示主要水平网格线；未知值fail closed。
- 原生图表默认关闭次网格线、分类网格线和装饰性轴刻度短线，保留必要轴线与刻度标签。
- 静态图表审计不能代替PowerPoint实际渲染和独立视觉评审。

## 风格与字体

- 文本对象可声明 `font`、`italic`、`bold`、`align`；PPTX和SVG/HTML渲染器均保留这些属性。
- 原生图表可声明字体、轴/图例颜色与字号，适配浅色和深色页面；颜色对比检查不能完全模拟透明、渐变和复杂底图。
- 六类原生风格实测证据见 [private development evidence omitted]；尚未覆盖所有摄影/生图路线与长篇整本节奏。

## 项目治理边界

`workflow_gate.py` 是可选的阶段证据校验器，不执行审批、不生成渲染、不启动Agent、不评分审美。真实视觉检查、Office操作和Owner批准仍需独立执行，并通过 `delivery_check.py` 绑定最终文件哈希。

## 历史说明

旧 `open-pptd-chart-pipeline`／`open-pptd` 命令、输入契约与样例只作历史研究，已按用户决定归档，绝不恢复。早期 `build.py` 曾调用旧编译器；现已改为slide-master内部编译器与原生PPTX writer。历史产物不能证明当前版本功能，所有交付须绑定本次文件哈希并重新验证。
