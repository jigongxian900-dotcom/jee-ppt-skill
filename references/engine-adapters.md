# Jee PPT 内部生产引擎与实现工具

Jee PPT 负责构思、事实核对、编辑方式和交付。它从本地 Oil Slide 模板编写整页生图提示词，再按需要建立 HTML 主稿和可编辑 PPTX。已有整页图同时有复杂底纹和密集表格时，可用已安装的 SlideMuse 还原这一页。

## 内部路线

| 路线 | 本技能入口 | 自身实现 | 当前边界 |
|---|---|---|---|
| 语义规划与页面契约 | `references/04-叙事与幽灵稿.md`、`schemas/scene.schema.json` | `scripts/validate_scene.py`、`scripts/scene_impact.py` | 校验显式声明，不自动发现遗漏的语义依赖 |
| 图片视觉稿 | `references/visual-launch.md`、`references/style-routing.md` | 当前会话ImageGen工具，由本技能编排提示词、对象与核对 | 图片是像素对象；文字、图表数据不因此可编辑 |
| SVG/HTML阅读稿 | `scripts/build.py`、`scripts/engine.py` | 本技能自己的SVG/HTML输出 | 基础图表支持`0`/`#,##0`、1–6位小数与`%`格式及显式主刻度；复杂Excel格式拒绝。高级图型、复杂文本排版与Office视觉不作等价保证 |
| 原生可编辑PPTX | `scripts/build.py`、`scripts/native_pptx.py` | 本技能自己的Python scene compiler + python-pptx | 仅支持脚本明确实现的primitives、KPI、基础原生图表、表格；不支持的图型必须fail closed |
| 纹理底图与密表还原 | [原版选图与还原](visual-to-editable.md#原版选图与还原)、`scripts/rebuild_with_slidemuse.py` | 调用已安装的 SlideMuse 离线后端，编译并核验准备好的单页 | 输出原生文字与表格。Office 实渲和可编辑范围另验 |
| 数据与图表校验 | `scripts/audit_pptx.py`、`scripts/verify_chart_svg.py` | 本技能自己的审计器 | 机器检查不证明来源真实、语义正确或审美合格 |
| 浏览器/Office验证 | `scripts/verify_browser.cjs`、`scripts/verify_office.ps1`与任务专用验证脚本 | 浏览器、Microsoft Office、PowerPoint COM | 只对实际运行环境和被测对象作结论；不擅自关闭用户应用 |
| 交付证据 | `scripts/delivery_check.py` | 本技能自己的文件哈希、回执和版本核对 | 缺失证据为not_run，旧回执不得继承到新文件 |

## 技术依赖

- 原生PPTX：Python 3.12+ 与 `python-pptx`；本机测试环境为python-pptx 1.0.2。跨机器须检查版本和字体。
- 图片处理/预览：Pillow；图片视觉稿直接使用当前会话可用的ImageGen工具。
- HTML：浏览器；交互能力必须在真实浏览器中验证。
- Office编辑与渲染：Windows PowerPoint / COM（仅当可用且能识别本次进程所有权）。
- 依赖库是通用实现技术，不是另一个PPT Skill；本技能直接维护输入契约、构建代码、测试和验收。

## 构建与可选后端

常规 HTML 和 PPTX 使用 `scripts/build.py` 独立构建。单页需要 SlideMuse 时，显式传入其安装目录及已完成的页面清单。缺少该后端时，沿相同图文关系用现有原生对象重建，并核对编辑粒度。

通用数据绑定通过 openpyxl 读取嵌入工作簿。升级后分别测试常规构建和所涉及的可选还原路径。引用资料与许可见 [来源登记](source-register.md)。

