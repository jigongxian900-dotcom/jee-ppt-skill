# Jee PPT 内部生产引擎与实现工具

Jee PPT 负责构思、事实核对和交付。常规 HTML 与 PPTX 独立构建。选定整页图片同时含复杂底纹和密表时，可以用已安装的 SlideMuse 恢复原生文字和表格。

## 内部路线

| 路线 | 本技能入口 | 自身实现 | 当前边界 |
|---|---|---|---|
| 语义规划与页面契约 | `references/04-叙事与幽灵稿.md`、`schemas/scene.schema.json` | `scripts/validate_scene.py`、`scripts/scene_impact.py` | 校验显式声明，不自动发现遗漏的语义依赖 |
| 图片视觉稿 | `references/visual-launch.md`、`references/style-routing.md` | 当前会话ImageGen工具，由本技能编排提示词、对象与核对 | 图片是像素对象；文字、图表数据不因此可编辑 |
| SVG/HTML阅读稿 | `scripts/build.py`、`scripts/engine.py` | 本技能自己的SVG/HTML输出 | 基础图表支持`0`/`#,##0`、1–6位小数与`%`格式及显式主刻度；复杂Excel格式拒绝。高级图型、复杂文本排版与Office视觉不作等价保证 |
| 原生可编辑PPTX | `scripts/build.py`、`scripts/native_pptx.py` | 本技能自己的Python scene compiler + python-pptx | 仅支持脚本明确实现的primitives、KPI、基础原生图表、表格；不支持的图型必须fail closed |
| 图片与密表还原 | [整页还原](image-first-workflow.md#2-拆层并制作) | `scripts/rebuild_with_slidemuse.py` 调用已安装的 SlideMuse | 按准备好的单页清单还原原生文字和表格 |
| 数据与图表校验 | `scripts/audit_pptx.py`、`scripts/verify_chart_svg.py` | 本技能自己的审计器 | 机器检查不证明来源真实、语义正确或审美合格 |
| 浏览器/Office验证 | `scripts/verify_browser.cjs`、`scripts/verify_office.ps1`与任务专用验证脚本 | 浏览器、Microsoft Office、PowerPoint COM | 只对实际运行环境和被测对象作结论；不擅自关闭用户应用 |
| 交付证据 | `scripts/delivery_check.py` | 本技能自己的文件哈希、回执和版本核对 | 缺失证据为not_run，旧回执不得继承到新文件 |

## 技术依赖

- 原生PPTX：Python 3.12+ 与 `python-pptx`；本机测试环境为python-pptx 1.0.2。跨机器须检查版本和字体。
- 图片处理/预览：Pillow；图片视觉稿直接使用当前会话可用的ImageGen工具。
- HTML：浏览器；交互能力必须在真实浏览器中验证。
- Office编辑与渲染：Windows PowerPoint / COM（仅当可用且能识别本次进程所有权）。
- 依赖库是通用实现技术，不是另一个PPT Skill；本技能直接维护输入契约、构建代码、测试和验收。

## 独立性规则

常规构建使用 `scripts/build.py`。选择 SlideMuse 单页还原时，指定其安装目录和当前页清单。缺少该后端时，用当前原生构建能力还原实际图文关系。升级时分别验证常规构建和所涉及的可选还原路径。




## 0.32.0 通用声明层

生产入口优先`scripts/build.py`：依次展开设计角色、计算绑定、核对文案合同、输出SVG/HTML/PPTX，再回读保存的图层。`native_pptx.py`的Python函数是低层对象写入器；其CLI也执行声明层检查。通用绑定额外使用已安装的openpyxl读取嵌入工作簿；缺失时不自动安装。整个制作链仍不依赖其他PPT Skill。

