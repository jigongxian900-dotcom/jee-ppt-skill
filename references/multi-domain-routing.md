# 多领域内容与视觉路由

本文件路由的是 **slide-master 内部的方法和表达形式**，不是外部Skill。无论是经营分析、培训、提案、发布、科研、技术演示还是路演，需求理解、叙事、页面设计、制作和验收都由slide-master负责。

先按[场景制作方法](scenario-playbooks.md)判断观众需要理解、判断或完成什么；再按输入证据、表达目的、输出格式与编辑要求选择内部表达模块。不同领域使用不同内容组织，不把经营分析模板套到教学或发布稿。

| 任务 | slide-master内部方法 | 制作与验收 |
|---|---|---|
| Excel/经营数据分析 | `reading-analysis.md`、`advanced-analysis.md`、`chart-semantics.md` | 本技能检查字段/粒度、计算、图表、来源和结论 |
| 图表信息设计 | `05-图表与逻辑图形.md`、`chart-composition.md`、`chart-semantics.md` | 本技能先确定语义，再用内部SVG/原生PPTX图表或形状表达；未支持图型fail closed |
| 科研图与不确定性 | `chart-semantics.md`、`logical-diagrams.md` | 显示样本、误差、区间和统计边界；按对象声明编辑能力 |
| 逻辑关系与流程 | `logical-diagrams.md`、`05-图表与逻辑图形.md` | 检查节点、边端点、方向、状态、分支、返回路径和边界 |
| 产品发布/路演 | `visual-launch.md`、`scenario-playbooks.md` | 本技能编排ImageGen图片视觉稿与原生文字/形状重建，分别验收像素与对象层 |
| 培训/课程 | `scenario-playbooks.md`、`04-叙事与幽灵稿.md` | 本技能组织目标、示范、练习、反馈、备注和课后工具 |
| HTML阅读/交互 | `interactive-report.md`、`style-routing.md` | 本技能生成自包含HTML/SVG并在浏览器验证实际交互与静态导出 |
| 原生PPTX | `01-分层与可编辑.md`、`scripts/native_pptx.py` | 本技能输出原生文本、形状、表格及支持的原生图表，并执行Office实测 |

## 不支持时的处理

本技能必须诚实声明当前内部实现的图型和对象边界。不能因为某个上游Skill有现成能力，就把它写成运行时路由。若内部实现暂不支持某种图型，可改用语义等价且受支持的原生形状/图表、输出图片视觉稿（前提是用户接受该编辑层级），或明确说明该对象无法交付；不得偷偷转交外部Skill。

外部技能、图表库、真实案例只在研发阶段作为离线研究材料。来源、许可证、提炼内容与是否已由本技能实现，统一登记在[source-register.md](source-register.md)。
