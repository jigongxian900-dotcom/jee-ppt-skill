# 技能维护与运行时独立性验收

> 本文件面向**修改本 Skill 的人**，不是做 PPT 的人。日常生产任务不必读。
> 内容原属 `SKILL.md` 主文件，2026-11-07 移入附录，以恢复主文件的设计判断浓度；实质规则一字未减。

## 何时读

- 修改 `SKILL.md`、rules、references、schemas、examples、scripts 之后。
- 排查"是否偷偷依赖了外部 PPT Skill"时。
- 发布新版本、跑回归时。

## 每次修改 Skill 后的验收清单

1. **调用关系**：检查 `SKILL.md`、rules、references、schemas、examples、scripts 的相互引用是否自洽，无断链。
2. **运行时独立性**：搜索运行时文件，不得有外部 PPT Skill 的必经路由、导入、命令或后端引用；外部来源只可保留在 `source-register.md` 的离线研究部分。
3. **回归测试**：混用 unittest 类与顶层测试函数，单跑 unittest discover 会漏掉函数式测试；逐个执行 `scripts/test_*.py` 并保存退出码，相关修改另跑定向回归。运行 `scripts/preflight.py`、`scripts/test_tools.py`、`scripts/test_advanced_charts.py`、`scripts/test_chart_quality.py`、`scripts/test_workflow_gate.py`、`scripts/test_validate_scene.py`、`scripts/test_impact_report.py` 和相关 PPTX 审计回归。
4. **冒烟样例**：至少用一个含原生图表和一个含逻辑图的样例，走通本技能内部生产路线。
5. **证据分离**：独立评审、Office 实测和用户审美接受分别记录；不得以测试数量或规则数量宣称市场领先。

## 运行时独立性硬规则

生产任务只执行本 Skill 的入口、规则、references、schemas、examples 和 scripts。不得调用、导入、依赖、handoff 或路由到任何其他 PPT Skill，包括 ppt-master、slide-maker、QIFEI、huashu-design、frontend-slides、codex-ppt、SlideMuse 等。它们只可在技能研发阶段离线阅读，方法经许可核对后由本 Skill 原创实现。

Python、python-pptx、Pillow、浏览器、PowerPoint/Office 和 ImageGen 是本 Skill 直接使用的通用实现工具，不是其他 Skill。

旧 `open-pptd-chart-pipeline` / `open-pptd` 链已归档，不恢复。原生 PPTX 当前由本 Skill 的 `scripts/engine.py` 与 `scripts/native_pptx.py` 负责；HTML/SVG 由本 Skill 的 `scripts/build.py` 负责；图表、Scene、交付审计由本 Skill 的 scripts 负责。未实现的功能必须明确 fail/not_run，不得偷偷转交其他 Skill。

## 版本沿革

完整版本记录以 [CHANGELOG.md](../CHANGELOG.md) 为准；下表为早期迁移历史快照，不能用于判断当前最新版本。

版本号写在 `SKILL.md` frontmatter 的 `metadata.version`。每次结构性改动在此登记，历史不删。

| 版本 | 日期 | 摘要 |
|---|---|---|
| 0.17.0 | 2026-11-07 | 重构 `SKILL.md` 信息层级：设计判断前置为主线，维护/验收内容移入本文件；纳管 git。规则实质未减。 |
| 0.16.0 | 2026-11-06 | 新增项目治理契约与 `workflow_gate.py`；任务模式拆分；QIFEI 静态对标。 |
| 0.15.1 | 2026-11-06 | 逐对象字体/斜体/对齐；暗色图表轴与图例对比度。 |
| 0.15.0 | 2026-11-06 | 原生语义矢量图扩展（瀑布/哑铃/子弹/双轴/箱线）；`chart_quality.py` 静态审计。 |
| 0.14.0 | 2026-11-05 | 图表视觉质量硬规则（默认无网格线、直接标签优先）。 |
| 0.13.0 | 2026-11-05 | 架构修正为独立端到端 Skill；内部 scene 编译器替代归档引擎适配器。 |
| 0.12.0 | 2026-11-05 | Scene v1 契约（schema/validator/impact）；契约卡与盲评协议。（2026-11-07 回填） |
| 0.11.1 | 2026-11-05 | 原生 scene 生产验证与可编辑视觉保留。（2026-11-07 回填） |
| 0.11.0 | 2026-11-05 | 统一场景设计与可编辑交接（scenario-playbooks、visual-to-editable）。（2026-11-07 回填） |
| 0.10.0 | 2026-11-05 | 首个工具链大版本（audit_pptx/build/delivery_check/engine/gates/preflight 等）。（2026-11-07 回填） |

> 0.9.x 及更早：仓库中无 CHANGELOG 记录，不追溯编造。

来源与许可记录见 [source-register.md](source-register.md)。技能升级对标见 [benchmark.md](benchmark.md)。
