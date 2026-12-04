# 图表语义、科学表达与组合判断

读取时机：高级图表、多维组合、地图、分布或需审查数量编码时。以下为独立整理的通用判断；图型清单不是能力上限。

## 数量编码

数据进入制图前保留观察单位、定义、期间、范围、单位、分母、聚合和缺失规则及来源。计算勾稽、语义可比、推断可靠分别核验；算对合计不代表因果成立。继承上游锁定指标，不将加权店均擅自替换为中位数。
变化率、指数与增量应能找回基数/水平量；未识别与其他桶不默默删除。聚合比例展开为点阵时标每点含义，不能为合成点制造个体记录。
按投影扫读或独立阅读决定密度与标签。比较少量有区别的候选即可；跨页同构可降低学习成本，不为图型多样性破坏比较。交互图转静态页须将关键证据直接呈现。

精确比较优先位置与长度。面积适合粗读规模，允许使用但须让数值对应面积，气泡半径应正比于数值平方根。颜色通常区分类别或编码有序/发散数值，不同时承担冲突语义。柱/条数值轴从零起；时间趋势可按阅读任务设置非零轴，但清楚呈现尺度，不夸大差异。

Top N保留其他或说明覆盖率；缺失值与零分开，时间缺失断线。分组图是否适合取决于量纲、类别、比较目的和可读性，不以“能否相加”作为唯一准入条件。类别与系列数量是拥挤诊断因素，不设跨场景硬阈值。

## 按问题选择

| 阅读问题 | 候选表达 | 必须保护的含义 |
|---|---|---|
| 两期差异 | 哑铃、坡度、分组条形 | 两端值、单位；名次与数值轴区分 |
| 长期节奏 | 折线、柱线、共享时间轴子图 | 间隔、缺失、完整期间/截至日；平滑不能隐藏异常 |
| 总量与构成 | 堆叠、100%堆叠＋总量、树图 | 份额升不代表绝对量增；中间堆叠层不宜精确比差 |
| 分布和异常 | 点图、直方、箱线、小提琴 | 需要观察对象或合法分布摘要；均值不能伪造分布 |
| 关联与群体 | 散点、气泡、相关矩阵 | 观察对象一致；相关不代表因果；KPI热力图不是相关矩阵 |
| 集中度 | 降序条形＋累计比例 | 真实累计贡献，不强凑80%；负贡献需另行处理 |
| 多维画像 | 平行坐标、雷达、小多图 | 方向、归一化和顺序固定；雷达面积不能直接排名 |
| 空间差异 | 比率分级设色、绝对量气泡地图 | 地理键、边界、分级方法；跨期用共同色阶 |
| 优先级 | 有阈值的矩阵＋资源/行动说明 | 排名不自动等于优先级；阈值须有依据 |

## 分布与科研表达

- 图面注明样本单位和n；独立样本、重复测量、队列不能混称。小样本展示人数和分母，不机械禁止百分比。
- 箱线给出四分位和须线定义；直方说明分箱；密度的概率来自曲线下面积，高度不是人数。小提琴宽度编码密度，须明确归一化方式。
- 误差条区分SD、SE、CI及其计算方法；没有观测数据或可用摘要不虚构误差。对数轴不能直接放零/负数，也不能隐去这些观察。
- 统计显著不等于实际重要；报告效应量、区间和方法。没有测试不加星号；多重比较、配对和缺失处理依实际分析说明。
- 科研图导出检查字号、线宽、图例、色觉可读性、期刊尺寸及矢量/位图要求。运行成功不能替代实际排版检查。

## 组合的必要性

每个子图须回答主张中的不同部分，共同解释规模、变化、结构、分布或机制。两个独立图更清楚时不强拼双轴。
双轴分别标单位和系列，轴域按数据与基准确定，不人为调整成同步；交点不表示数值相等。小多图的尺度、排序和身份一致，独立尺度必须明确声明。
跨期汇总分布只能比较份额，不能画成个体迁移桑基；漏斗要求同一队列、顺序、窗口和去重口径。成本缺失不能从收入推断利润。

## 来源与使用边界

主要输入为用户提供《Leon图表系列-经营分析学习笔记.md》（2026-10-28，Ep01–Ep10转述）；本次读取笔记，没有再次独立核验原85张图。原笔记已保留在任务目录；业务应用是独立延伸。
结合本地huashu-excel与图表技能调研作方法比较。没有复制外部代码或模板；未把外部文档中的固定数量、字体、颜色或小样本禁令提升为通用规则。当前工具路由见[多领域工具选择](multi-domain-routing.md)。

## 2026-11-06 原生图表组件能力与输入契约

本技能的原生图表组件分为两类：

- **Office原生数据图表**：`line`、`bar`、`column`、`pie`、`doughnut`、`area`、`scatter`。由PowerPoint chart对象承载，嵌入工作簿；是否可编辑数据必须单独通过Office保存/关闭/重开/缓存/渲染测试。当前统一保守声明 `data_editable=false`、`source_regenerable=true`，除非任务级回执证明数据编辑闭环。
- **原生矢量形状图**：`waterfall`、`dumbbell`、`bullet`、`combo`、`distribution`、`bump`、`gantt`、`radar`、`heatmap`、`funnel`、`pareto`、`sankey`、`treemap`、`butterfly`、`gauge`、`histogram`、`bubble`、`matrix2x2`、`progress`、`sunburst`、`stacked`、`calendar_heat`、`candlestick`、`parallel`、`violin`、`ridgeline`、`jitter`、`stream`、`pictorial`、`spectrum`、`waffle`、`chord`。由可选中、可移动、可改色的文本框、矩形、线和圆点构成；不是Excel图表，`data_editable=false`，但 `shape_editable=true`、`source_regenerable=true`。

### 专项输入规则

| 图型 | 必需输入 | 内置语义保护 |
|---|---|---|
| waterfall | `data.start`、`data.changes[{name,value}]`、可选`data.end` | 校验起点+增减项=终点；正负项按累计位置浮动，绘制连接线与零基线 |
| dumbbell | `categories`、恰好2组等长`series[].values` | 共享数值轴、两端点和连接线；缺失任一端则该类不连线 |
| bullet | `data.rows[{name,actual,target,ranges}]` | 每行实际、目标和最多3个升序绩效区间；轴域必须覆盖全部值 |
| combo | `categories`、`axes.left/right{min,max,unit}`、`series[{name,kind,axis,values}]` | 每组序列必须明确映射左/右轴和line/bar；双轴范围必须显式给定且覆盖数据 |
| bump | `data.categories`、`data.items[{name,ranks[]}]` | 排名轨迹图：每个对象一条折线随类目迁移；秩越低越靠上；缺失秩断线不连；用于看名次升降与交叉 |
| gantt | `data.columns[]`、`data.tasks[{name,start,span,label,color?}]` | 甘特图：start 为起始列索引、span 为跨度；严格校验 start≥0、span≥1、start+span≤列数 |
| radar | `data.axes[]`、`data.series[{name,values[]}]` | 雷达图：至少 3 轴，每组序列每轴一值；`axis_max` 正数；用于多维对比 |
| heatmap | `data.columns[]`、`data.rows[{name,values[]}]` | 热力图：每行每列一值；`value_min/max` 定义色阶；缺失值留白 |
| funnel | `data.stages[{name,value}]` | 漏斗图：至少 2 级；值必须**非递增**；每级标注环比转化率 |
| pareto | `data.items[{name,value}]` | 帕累托图：自动降序，柱+累计折线，含 80% 参考线；值须有限非负 |
| sankey | `data.nodes[]`、`data.links[{source,target,value}]`、可选`data.columns` | 桑基图：流量守恒的可视化；link 必须引用已声明节点且值为正；用于流向与分流归因 |
| treemap | `data.items[{name,value}]` | 树图/矩形树：按面积占比切块，自动降序；值须为正；用于构成占比 |
| butterfly | `data.categories[]`、`data.left/right{name,values[]}` | 蝶形图：两数据集绕中轴对称，共享类目；两侧长度须匹配类目 |
| gauge | `data.value`、`data.min`、`data.max`、可选`data.label` | 仪表盘：单值半环；值必须在 min–max 内；用于达成率 |
| histogram | `data.bins[{label,count}]` | 直方图：连续分箱频数；count 须非负；用于分布形态 |
| bubble | `data.points[{x,y,size,label?}]` | 气泡图：x/y/size 三变量；轴域须覆盖数据；用于相关性+规模 |
| matrix2x2 | `data.quadrants[4]`、`data.items[{name,x,y}]` | 2×2 矩阵：恰好四个象限标签；坐标 0–1 归一化；用于定位分类 |
| progress | `data.rows[{name,value,color?}]`、可选`data.max/unit` | 进度条：目标完成度；值自动裁剪到 0–max |
| sunburst | `data.rings[[{name,value}]]` | 旭日图：多层环形，内层到外层；至少两环；用于层级构成 |
| stacked | `data.categories[]`、`data.series[{name,values[]}]` | 堆叠柱：总量+构成；每序列须匹配类目；用于结构变化 |
| calendar_heat | `data.days[{week,day,value}]`、可选`data.weeks` | 日历热力：整年 52 周×7 天；缺失日留白 |
| candlestick | `data.candles[{open,high,low,close,label?}]` | K线：严格校验 low≤min(o,c)≤max(o,c)≤high；涨红跌绿 |
| parallel | `data.axes[]`、`data.items[{name,values[]}]`、`data.ranges` | 平行坐标：同一实体跨 ≥3 连续维度；须匹配轴数 |
| violin | `data.groups[{name,samples[]}]` | 小提琴：分组连续分布轮廓+中位数 |
| ridgeline | `data.groups[{name,samples[]}]` | 脊线图：≥2 组分布形状堆叠比较 |
| jitter | `data.groups[{name,values[]}]` | 抖动条：几百点逐条分布，确定性伪随机偏移 |
| stream | `data.categories[]`、`data.series[]` | 流带图：≥2 系列构成随连续时间变化，同时看总量 |
| pictorial | `data.items[{name,value}]`、`data.unit_value` | 象形条：一个符号=固定数量；单位须为正 |
| spectrum | `data.items[{name,value}]`、`data.scale{min,max,left_label,right_label}` | 双极量表：两端都是合法位置；用于品牌/态度定位 |
| waffle | `data.items[{name,value}]` | 华夫图：100 格点阵，占比的饼图替代 |
| chord | `data.nodes[]`、`data.matrix[][]` | 弦图：方阵流量，节点间关系强度 |
| distribution | `data.stats[{name,whisker_low,q1,median,q3,whisker_high,outliers}]` | 必须提供观测摘要；严格校验whisker_low≤Q1≤median≤Q3≤whisker_high；异常值须在须线之外；须线规则由数据来源明确，不允许从均值虚构分布 |

### 质量审计

每次 `scripts/build.py` 会自动生成 `chart-quality.json`。它检查支持的图型、输入结构、瀑布勾稽、双轴定义、分布统计顺序、网格线策略、单系列冗余图例、系列颜色对比、标签边界/重叠风险和图框比例。错误阻止构建；警告进入报告并需要人工处置。静态检查不能代替PowerPoint实际渲染和盲评。

本版七图基准覆盖趋势折线、排序横条、瀑布、哑铃、子弹、双轴组合、箱线摘要。它验证代表性能力，不代表所有专业图表类型都已支持。

### 箱线摘要统计字段（v0.15）

`distribution` 的每组输入字段为 `whisker_low`、`q1`、`median`、`q3`、`whisker_high` 和 `outliers`。必须满足 `whisker_low ≤ q1 ≤ median ≤ q3 ≤ whisker_high`；异常值必须是有限数值，且位于须线边界之外。须线的业务/统计规则必须由数据提供方说明；若采用1.5IQR规则，必须明确写出，不能仅因图型是箱线图就擅自假定。异常值仍计入样本量时，样本量定义要注明。

## 制作前的显式语义检查

沿用`chart_select.py`声明：`denominator_known:false/null`阻止确定份额图；仅有待核比率改为带限定表格。实际/目标`comparison_compatible:false`或`multiple_units:true`不做进度/完成率，未知兼容性为conditional，不当成已验证。

直接制作图表时可在`spec.semantic_contract`声明`task`、`denominator_known`、`whole_defined`、`components_disjoint`、`comparison_compatible`、`multiple_units`、`normalized`。`chart_quality.py`阻断明确否定的份额/目标条件，null或缺条件警告；普通绝对值堆积不误套100%构成规则。未声明合同保持兼容，但不代表语义通过。此检查不读取原始业务来自动判口径，也不识别任意primitives矩形是否代表数量。


### 拥挤气泡的可选分布总览与明细
需要精确坐标但直接气泡/标签拥挤时，可显式设置 bubble 的 `detail_view: true`；不是所有气泡图的默认模板。调用 `risk_detail.specs(spec)` 后必须输出返回的**全部**图页，不能只取第一页；每页保持完整总览，仅高亮本页明细。多页输入未显式指定 `detail_page` 时拒绝生成。
输入须声明有限、覆盖数据的 x_min/x_max/y_min/y_max，points 提供 x/y/size/label；缺坐标留明细、不伪造坐标，负/非有限大小拒绝。普通 bubble 也拒绝轴域漏点。
稀疏情形以面积编码大小；发生重叠或零大小时改为固定点，图中明确红/灰含义及大小退回明细。重合点只提供分布总览，**不是逐对象诊断定位**；需要逐对象识别时另做局部放大、分面或交互，不宣称此回退已满足。
默认使用已安装微软雅黑真实字宽决定行高与分页，不固定对象上限、不缩小字体、不静默漏行。过小画布、过长不可断词/数值明确失败。当前真实 HTML/Office 复验为1600×900的三组合成数据六页；其他画布仅策略测试，不等同全部视觉验收。输出为原生形状/文字，不是Excel数据图表。


## Optional butterfly numeric labels

`show_value_labels` is boolean and defaults to `false`, preserving existing output. Set `true` to label original signed values while bar length remains absolute magnitude. This mode requires at least 76 px plot height per row and applies conservative category, header, and value width checks. On refusal, paginate or increase chart height; explicitly rescale units or use a detail table for long values. No automatic pagination or universal font-width guarantee. Actual HTML and Office render review remains required.

Waterfall uses aligned numeric ticks and a visible zero baseline. Explicit axis limits remain unchanged; automatic limits expand to aligned tick boundaries.


## 显式期间比较校验（可选）

真实经营快照可能同时包含MTD实际、整月目标与整月历史。新增 `semantic_contract.period_comparison` 可声明 `basis` 为 `like_for_like` / `target_attainment` / `separate_context`，`current` 与 `reference` 各含 ISO `start`、`end`、`coverage`（full/partial）。正式 chart_quality 会检查声明：同比总量窗口天数需一致；目标达成的实际窗口须位于完整目标窗口内。不同长度的单日均值等标准化率不由此模块自动认证，应另行核验。未声明时保留旧行为，不冒称自动识别MTD。

例：2026-10-01..26 对 2025-10-01..26 为 like_for_like；2026-10-01..26 实际对10-01..31整月目标为 target_attainment。当前26日MTD不能当作可比总量对9月整月。separate_context仅表示分开呈现，不给可比性背书。等天数也不能证明币种、门店集合或分母一致；原始过滤、来源哈希和实际读图仍需核验。

边界补充：like_for_like为狭义等天数总量合同，因此闰年二月同比或30/31天整月比较也会标记不满足该合同；这不是通用同比环比合法性判定。full为调用者声明，不核自然月完整性。

## 可选长标签证据分页规划（2026-11-16）

需要保留长标签原文及每个对象时，可显式调用`scripts/evidence_pagination.py`的`paginate(rows, label_width=590, font_size=26, body_height=480, domain_max=200)`。rows含稳定唯一source_id、完整label及显式value；未知必须写None，不等于0。仅适用于单个共同尺度上的非负一维证据，负值、超域、重复ID、放不下的完整行等明确拒绝，不自动缩字或漏行。复用现有text_layout真实字体测量，返回行高、分页、原始顺序、缺值ID与共同域；函数不写文件、不自动插入页面。

调用方必须输出全部分页并用同一比例尺绘图；总览按指标含义汇总，不能把时长/比率机械求和。图形可用本Skill原生文字/形状编译，数据变化须从源重建；不是Excel自动联动。此工具解决保全拆页，不是把任意长资料塞进单页。微软雅黑安装及实际Office读图仍需验证；其他字体/画布/资料未因此自动通过。默认引擎不调用此辅助。
