# 制作查阅

按当前工作选择一项。创作参考用于补缺，生产和数据检查按交付条件执行。

## 创作参考

- 受众或用途不清时查[场景分流](style-routing.md#场景分流)和[页面职责](scenario-playbooks.md)。提案有未决选择时用[逐项核对](grill-me-lite.md)。
- 内容密集时查[逐页稿与取景](04-叙事与幽灵稿.md)、[读数顺序](image-first-release.md#把读数顺序变成构图)和[投屏试读](scenes/projected-read.md)。决策稿核[行动与改判](decision-handoff.md)。
- 缺少辨识度时查[艺术指导](design-handbook/aesthetic-direction.md)、[同类原作](visual-study.md)、[整套关系](real-delivery-handoff.md)。需要多方向比较时用[自主选稿](autonomous-style-choice.md)。真实品牌核[原件](brand-art-direction.md)。
- 针对表现问题选读[版面](editorial-layout-system.md)、[字形](type-and-shape.md)、[图文融合](whole-slide-production.md)。特殊场景查[述职](scenes/performance-review.md)、[经营与大屏](scenes/data-analysis.md)、[展陈与产品](styles/oil-slide.md)。

## 生产与交付

原生直制走下节。纯网页按[直接成稿](direct-report.md)在目标设备核验，交互逐状态试用。下列步骤只用于整页生图和基于整图的还原。

1. 依据[生产入口](reference-practice-playbook.md#一条默认路线)和[场景流程](framework.md)核实所需材料与交付格式。正式新稿按[预检与实测](styles/jee-visual-preflight.md)填 jee_visual_preflight_required 和 jee_visual_preflight。视觉主导的多页新稿按[连续构图](real-delivery-handoff.md#先定能认出来的特征再给每页选画面)记录实际采用的共同特征，核对页序、同尺对照与实渲位置。
2. 整页生图按[最难页与连续构图](image-first-release.md#最难页试稿与连续构图)核上屏稿、尺度和参考，落实到[实际请求](oil-method-integration.md)。[逐张看原图](first-draft-visual-review.md)，保留请求与选稿依据。开场和最难页先做[去标签冷读](style-routing.md#去标签冷读)。
3. 只看原图可用[原图放映](visual-gen.md#整页生图直出)。还原时再提取[净板](visual-gen.md#用选定构图提取无字底板)，查残字，按[选定原图](visual-to-editable.md)保护复杂原件和字面，依源数重建文字、表格与图形。指定无字底图照办。
4. 按成品复验[网页](general-design-pipeline.md)、[媒体](slide-media.md)、[审阅与放映工作台](proposal-workflow.md#母稿工作台)和[版面](layout-core.md)。改稿保留原稿，同尺比较改动。

## 原生直制

用原稿或源数直接创建文字、图形、表格和可编辑图表。省去整图请求、选图确认、净板、整图预检表和重建清单。保留用户约定的确认点、逐页构图与实渲核数。视觉主线直接看成品，数据检查见下节，表单字段限采用对应构建器时填写。

例如做渠道销量对照，先用源表确定分类、量纲与零线，写入内嵌工作簿，直接生成柱形图。按[交付计划与命令](delivery-evidence.md#先按产物选检查)运行 audit_pptx.py。渲染正式文件，再在副本中把最大项改到第二名以下，保存重开，对照原值、缓存、柱长、强调对象与结论文案。手动文字要说明刷新办法。将原稿、源表、实渲和试改证据绑定到同一交付计划，依次执行 freeze 和 check。仅有结构审计时，编辑与观感仍待验。纯图解则改文字和关键图形，验证组合关系。

## 图表与核数

- **选图。** 用[主图与局部直标](scenes/chart-integration.md)回答比较、趋势、结构或去留问题。表格用于逐格查账。实际对目标可用子弹图，隐藏刻度时保留直接读数与基准。按[图表密度](data-expression.md#密度与统计语义)保住主图和必要字号，把要一起比较的对象留在同一视野。先按最终读距试排最小标签，再收放场景和标题。
- **构图。** 按[证据定构图](whole-slide-production.md#证据定构图rc5)，先定关系、主图形、强调对象与尺度。仅整图预检在 `jee_visual_preflight.quantitative` 填这四项。让核心差异带着视线走。主图能独立支撑判断时用 `evidence_only`。有场景时让[现场与证据](operating-report-realism.md)共用连续画幅，图中动作随数据问题而变。
- **核数。** 仅在对应构建器制作经营与密集数据页时按[证据呈现](evidence-display-and-scene.md)设 `visual_evidence_required: true` 与 `visual_evidence_contract`。共享分类的证据按对象共行，逐期查数选 `period_columns`，比较位置选 `bound`，不同量纲各自共尺，分母留本行。按[分项变化和原值](scenes/chart-integration.md#用同一指标解释总量变化)核对差额。用上述构建器时运行 `scripts/visual_evidence_contract.py` 生成源值参照并查看 `visual_evidence_review`。构建器的新数据页设置 `jee_readability_required`。所有路线按[场景与图表规则](styles/jee-scene-chart-standard.md)复查标签和轴标。
- **实测。** 有整图时先看[整图与原值](first-draft-full-chain.md)，再量测正式图形的位置与尺度。工程校样按[共行图与实渲验证](scenes/chart-integration.md#共行图与实渲验证)复算，正负差额可用 `scripts/report_first_draft.py --engineering-preview`。校样不能代替整页首稿。按[原生条形与柱形](image-first-release.md#原生条形图和柱形图的试改)验工作簿、缓存和实际长度。比较连续变化或构成、要还原为可改图表时，按[折线和圆环的原生还原](native-story-charts.md)绑定源值、直标和编辑复验。
- **高密度阅读稿。** 先定[连续页主线](analysis-and-visual-first.md)。L5 先问标题在跟谁比。让主图直接画出这项差别。对象相同就[共行比较](l5-evidence-review.md)，遮住某列后仍能回答同一个问题，便把它降级或移走。有边缘主题时登记[选图与占比](visual-evidence-fit.md)，检查[场景与主图的关系](visual-evidence-fit.md#场景主图与器物要共同组成页面)。瀑布图用同一数据生成校验预览和原生对象，见[整页生产](whole-slide-production.md)。
