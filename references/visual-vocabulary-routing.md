# 从阅读任务到图表，再到真实参考

FT Visual Vocabulary提供九类分析任务；本文件和 `chart_select.py` 把它转成本Skill自己的选图辅助。不是复制海报，也不是把海报的示例数当成已实现能力。用户给的两张中文图是参考来源；与当前英文README的数量或术语不一致时保留差异，不拼接成所谓官方统一目录。

## 使用顺序

1. 写清本页要回答的问题、对象、期间、单位、分母、样本和比较基准。
2. 对照 `assets/visual-vocabulary.json` 的偏差、相关性、排名、分布、时间变化、规模、部分与整体、地理空间、流动。一个图型可服务多个问题，九类不是互斥分类。
3. 用 `scripts/chart_select.py brief.json --out chart-decision.json` 形成候选、理由、被否方案和前置条件。脚本只核声明的元信息，不自动证明底层数据真实；`conditional` 必须补证据或保留限制。
4. 用现有 `inspiration_search.py` 搜具体参考。`--reuse code` 仅返回已登记开放代码许可的来源；默认reference不授予资产使用权；`--reuse assets` 无匹配时不得推定全部免费。
5. 实际打开适合当前内容容量的作品/规格，写一个短观察：来源和页号、观察到的关系、如何转为本页设计、不能借什么。标题、图例、标注和留白都应服务问题，不复制品牌皮肤。
6. 再查本Skill内部实现。`registered_not_validated` 仅说明存在组件名；实际输入、渲染和编辑能力另验。语义合适但组件缺失时，保留设计方案并自定义实现或说明缺口，不能偷偷降成普通折线。

## 简报示例（合成数据）

```json
{"task":"rank_change","question":"产品名次为何变化？","period_count":12,"same_entities":true,"data_state":"synthetic"}
```

会优先提出bump而非营业额折线；但若要解释名次变化的营业额原因，需另保留数值证据。脚本输入task枚举见 `chart_select.TASK_FAMILY`；未知任务返回 `needs_design_judgment`，不限制开放构图。

## 必须阻止的假关系

- 没有原始样本或分位摘要，不从平均值画箱线/小提琴。
- 招商阶段为不同事件口径时，只展示阶段规模；只有同队列和嵌套阶段才能算转化。
- 只有期初/期末总量，没有源—目的记录，不推算桑基迁移。
- 增长贡献要先有可勾稽加法拆解；乘法驱动须披露顺序及交互分配。
- 地区数量比较不自动画地图；比率填色需核分母，总量优先比例符号；缺地理边界另标实现待补。
- 多量纲趋势优先对齐小多图，不能通过双轴调范围制造同步。
- 目标方向为越低越好、区间或零负目标时，不套单一达成率公式。

这些具体约束为本Skill原创应用，不称为FT逐字规则。

## 来源和复用边界

主要源：Financial-Times/chart-doctor 的 visual-vocabulary/README.md；ft-inter[private development evidence omitted]；Vega-Lite示例；Observable Plot facets。具体URL和阅读/许可范围维护在同一 `assets/inspiration-sources.json`，不再另造重复安装或运行时后端。

FT代码MIT与其内容权限分开；中文海报上的CC标识不自动授权整仓所有内容。Tableau Public是公开作品平台，不是统一开源素材库；只用公开/授权示例学习，不上传内部经营数据。主题代码开放也不代表字体、配图、Logo、示例数据全部可商用。

## 设计验收不是测试数

选图反例通过 → 真实数据规格 → 完整内容页 → 本Skill生产 → 实际渲染 → 阅读与编辑验证。不要把第一步通过汇报成整条链已完成。暂不新增大量风格页；先验证问题较明确的代表页，再决定是否推广。
