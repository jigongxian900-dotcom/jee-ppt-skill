---
name: jee-ppt
license: PolyForm-Noncommercial-1.0.0
description: "当用户制作、修改、复刻、审阅或演练演示文稿、课件、图文，或要求用 Jee 制作可传阅的 HTML 报告时使用。核实证据、组织叙事、设计画面和图表，交付可编辑 PPTX、HTML、PDF 或图片。不要用于单独取数、单张图表、持续监控看板、论文审读或品牌全案。"
metadata:
  keywords:
    - jee ppt
    - 演示文稿
    - PowerPoint
  version: "0.119.2-public.1"
---

# jee-ppt

[PolyForm Noncommercial 1.0.0](LICENSE) 仅适用于本版 Jee 有权授权的原创技能源码。[商业授权与适用范围](COMMERCIAL.md) · [上游与样例声明](THIRD-PARTY-NOTICES.md)

**自主选稿。** 新稿和大改先从本题独立构思，再[打开同类原作](references/visual-study.md)校准最难页。让模型决定构图与取舍，保留最有辨识度且读得准的一版。个人票数不决定风格，用户明确设置的选稿点照办。

**新稿先看整页。** 默认用图片生成工具[逐页设计完整画面](references/image-first-release.md#连续视觉稿)。把主张、必须读到的字、视觉关系和字形放进同一次生成。第一张原图定方向，后页带图续作，用最难页检验。用户明确指定的路线、原件和确认点优先。

用户只看设计稿时交校过的整页原图，可按需[原图放映](references/visual-gen.md#整页生图直出)。需 HTML 或可编辑 PPTX 时，等整页稿成立后按[原图与原数还原](references/image-first-release.md#双端还原与对照)。背景图和程序预演各标明用途，均不能充当整页生成稿。

只做自读、试算、查数或纯网页演示时可[直接制作 HTML](references/direct-report.md)。用户选定网页作母稿或明确要求先排网页时，按[信息图母稿与可编辑重建](references/infographic-handoff.md)核对原件和读序。只交图、改旧稿、套指定模板和工程试验沿各自入口。

## 按用途选做法

按表选第一条命中的入口。用户指定的格式、风格、原件和确认点优先。同一套稿可以有不同页面职责。下表决定各页怎么讲，双端交付仍沿用上面定好的母稿。

| 当前任务 | 开工的第一步 |
| --- | --- |
| 在线逐页看稿、框选修改、改讲稿或彩排 | 打开[审阅与放映工作台](references/proposal-workflow.md#母稿工作台)，把已有真实页面和母稿按稳定页 ID 对上。 |
| 只改已有稿件的指定内容 | 从最新副本锁定页、对象和编辑范围，走[原位修改](references/pptx-revision.md)。沿用原稿构图。 |
| 整套旧稿重构或翻新老模板 | 走[从旧稿到新版](references/pptx-revision.md#从旧稿到新版)。先清点原文、数据、图解和母版职责，再按受众决定内容重排或版式翻新。 |
| 按指定原件复刻或延续画面 | 同页复刻先[锁原文和字面](references/visual-to-editable.md#先锁上屏原文再校准字形)，核对标签和页底结论。换题时[确定参考的用途](references/visual-to-editable.md#起稿前在原件上试读)，用新内容定布局。 |
| 多章节提案或已有逐章确认约定 | 按[提案工作流](references/proposal-workflow.md)先定听众要拍板的事和章节承接，再整章起草、选风格、校准及生产。 |
| 述职数据汇报风、品牌经营成果页 | 按[述职数据汇报风](references/scenes/performance-review.md)，有视觉标杆且要求接近原稿时先量参考，全套用总览与一张密页校准品牌氛围和证据。 |
| 发布会数据大屏、主舞台报数 | 按[发布会数据大屏先定图形语言](references/scenes/data-analysis.md#发布会数据大屏先定图形语言)，用真实数据把主判断画成远处能读的舞台图形，再沿同一风格做后续证据。 |
| 现代数据大屏、看板式经营演示 | 按[同一画面组织数据大屏](references/scenes/data-analysis.md#同一画面组织数据大屏)，先把主判断、图表尺度和整页气氛做进同一张难页。 |
| 经营分析或数据密页 | [让主证据参与整页起稿](references/scenes/data-analysis.md#主证据参与整页起稿)。核对期间、口径、原值和结论，有多个指标、排序或目标时，先[确定第一眼该看到的差别](references/image-first-release.md#把读数顺序变成构图)。发生增减相抵、汇总或方案取舍时，先[检查读数与推断](references/image-first-release.md#读数与推断)，把汇总和下一步放在读者能核对的位置。 |
| 展陈、品牌、产品等视觉主导新稿 | 用[整页视觉设计](references/styles/oil-slide.md#整页流程)定风格与构图。已定的字形、材质、光向和正式上屏文字进入实际生图请求。 |
| 其他新稿 | 按[场景和页面职责](references/scenario-playbooks.md)选一张代表页，再用共同构图语言组织整套。 |

## 共用制作顺序

**先找到能讲、能看、能核对的主张。** 听众离场后该记住哪一件事？找一个能让人亲眼看见它的场景或数字关系。让构图围绕它展开，工程参数留到还原时。改旧稿从对应步骤接手。

1. **用汇报人的话写决定。** 从[原始资料](references/from-brief.md)找出听众要判断什么。核对期间、对象、原值、来源和分母，把观察、推算和行动分开。先写听众一眼能懂的讲法。按需展示[逐页内容稿](references/04-叙事与幽灵稿.md#在对话展示逐页内容稿)，再[核对原题](references/image-first-release.md#从原题逐项核对上屏稿)。需要行动时，沿[执行顺序](references/decision-handoff.md)从第一笔投入倒推。先定对象和前提，再写实际动作和改判依据。图中选中的对象和行动条件用同一视觉记号呼应。

   多页决策稿按[从主张排到决策](references/scenes/data-analysis.md#从主张排到决策)连读标题，再看[翻页后新增了什么](references/scenes/data-analysis.md#翻页后新增了什么)。前页有问题，翻页就给判断或试法。按[汇报人口吻校对](references/image-first-release.md#汇报人口吻校对)读一遍上屏稿，保留改变选择的限定。读者能说出发生了什么、为什么值得做、何时停止，才进入构图。

   正式提案若有未决的范围或策略问题，按 [Grill Me Lite](references/grill-me-lite.md) 逐项解决。正式汇报、策略提案和多页经营分析按[大纲确认](references/outline-review.md)核实推演与逐章承接。沿用用户已给的授权和确认点。需要分轮审稿时，使用[同一个工作台](references/proposal-workflow.md#每一轮交用户看什么)，分别记录简报、大纲、文案、画面和还原状态。

2. **选一个值得看的视角。** 若现场动作能说明矛盾，找能同时看见动作和后果的位置。若差异藏在数字里，用实数想象一整幅信息图，先看形状能否单独解释转折。两者都有时，场景中最自然的方向、边界或空白可以接住数据。把最值得停留的地方留给证据。有取舍时，把[决定和依据](references/image-first-release.md#选择与代价)放在同一眼能看清的位置。用[投屏试读](references/scenes/projected-read.md)检验最容易答错的一问，有抵消或门槛再核[主图与决定](references/scenes/projected-read.md#把会改变决定的关系画出来)。

   决定视角后才按需要补方法。题材平淡时看[艺术指导](references/design-handbook/aesthetic-direction.md#04-从题材长出有辨识度的画面)，涉及真实品牌先核[原件](references/brand-art-direction.md#接真实品牌先做官网实看和提示词约束)。画面割裂查[整页起稿](references/whole-slide-production.md)与[场景和读数区](references/whole-slide-production.md#新稿首视先定题材场景与读数区)，读序含混查[整体布局](references/editorial-layout-system.md)与[字形间距](references/type-and-shape.md#形状先有职责)，文字密集查[关系和构图](references/04-叙事与幽灵稿.md#长文字页先重画关系)。

3. **用真实内容试最难的一页。** 先核[生产入口](references/reference-practice-playbook.md#一条默认路线)，按[最难页试稿与连续构图](references/image-first-release.md#最难页试稿与连续构图)选择同文案、不同读法的方案。用户已选方向时直接沿用。明确比较多种风格时做[同题多方向](references/autonomous-style-choice.md#同题三方向首稿)。开场和最难页都能在目标距离读出主张、依据与例外，再扩到整套。

   新稿填 `jee_visual_preflight_required` 与 `jee_visual_preflight`，按[预检与实测](references/styles/jee-visual-preflight.md)标出读数区、视觉主体和接合位置。把[取景](references/04-叙事与幽灵稿.md#按读者的问题取景)、[字形和构图](references/visual-gen.md#写能画出来的提示词)写进[实际请求](references/oil-method-integration.md)。现场稿让物件、动作和尺度共同组织画面。整页方案保留完整读序。有精确数字时先确定证据的真实尺度。只有用户点名无字底图或已选整页进入还原，才提取净板。精确比例、数值和官方标识用原数或原件复核。逐张[查看原图](references/first-draft-visual-review.md)，保留实际请求与选稿依据。相邻页可延续材质和字阶，观察距离与证据位置应随任务变化。需要同尺对照时保留相同构图。

4. **还原选中的整图。** 交图片时保留独立原图。需要可编辑稿时从原图提取[无字底板](references/visual-gen.md#用选定构图提取无字底板)，核对无残字后锁定文件。按逐字稿和源数据重建原生文字、表格和图形。原始截图、密表和复杂纹理按[原图还原](references/visual-to-editable.md#原版选图与还原)。标志用原件，核实位置、比例和净空。交浏览器演示时做 [HTML 主稿](references/general-design-pipeline.md#html-主稿与浏览器演示)。

5. **看实际交付。** 在[半宽与原尺寸](references/layout-core.md#先用一张整页稿做构图决定)分别读判断与细节。核实字号、对比、引线终点和标签，强边缘避开读数。可编辑稿先在副本改字改数，保存后重开。正式 PPTX 按[同版本实渲](references/07-验收与修改.md#正式可编辑-pptx-的实渲验收)核验。逐页审阅时同步[工作台](references/proposal-workflow.md#母稿工作台)。逐项说明哪些对象可编辑、哪些依赖重绘、哪些尚未验证。

## 图表页的制作与复验

- **选图。** 用[主图与局部直标](references/scenes/chart-integration.md)回答比较、趋势、结构或去留问题。表格用于逐格查账。实际对目标可用子弹图，隐藏刻度时保留直接读数与基准。按[图表密度](references/data-expression.md#密度与统计语义)保住主图和必要字号，把要一起比较的对象留在同一视野。先按最终读距试排最小标签，再收放场景和标题。
- **构图。** 按[证据定构图](references/whole-slide-production.md#证据定构图rc5)，在 `jee_visual_preflight.quantitative` 填关系、主图形、强调对象与尺度。让核心差异带着视线走。主图能独立支撑判断时用 `evidence_only`。有场景时让[现场与证据](references/operating-report-realism.md)共用连续画幅，图中动作随数据问题而变。
- **核数。** 经营与密集数据页按[证据呈现](references/evidence-display-and-scene.md)设 `visual_evidence_required: true` 与 `visual_evidence_contract`。共享分类的证据按对象共行，逐期查数选 `period_columns`，比较位置选 `bound`，不同量纲各自共尺，分母留本行。按[分项变化和原值](references/scenes/chart-integration.md#用同一指标解释总量变化)核对差额。运行 `scripts/visual_evidence_contract.py` 生成源值参照并查看 `visual_evidence_review`。新数据页设置 `jee_readability_required`，按[场景与图表规则](references/styles/jee-scene-chart-standard.md)复查标签和轴标。
- **实测。** 先看[整图与原值](references/first-draft-full-chain.md)，再量测正式图形的位置与尺度。工程校样按[共行图与实渲验证](references/scenes/chart-integration.md#共行图与实渲验证)复算，正负差额可用 `scripts/report_first_draft.py --engineering-preview`。校样不能代替整页首稿。按[原生条形与柱形](references/image-first-release.md#原生条形图和柱形图的试改)验工作簿、缓存和实际长度。比较连续变化或构成、要还原为可改图表时，按[折线和圆环的原生还原](references/native-story-charts.md)绑定源值、直标和编辑复验。
- **高密度阅读稿。** 先定[连续页主线](references/analysis-and-visual-first.md)。L5 先问标题在跟谁比。让主图直接画出这项差别。对象相同就[共行比较](references/l5-evidence-review.md)，遮住某列后仍能回答同一个问题，便把它降级或移走。有边缘主题时登记[选图与占比](references/visual-evidence-fit.md)，检查[场景与主图的关系](references/visual-evidence-fit.md#场景主图与器物要共同组成页面)。瀑布图用同一数据生成校验预览和原生对象，见[整页生产](references/whole-slide-production.md)。

根据审美反馈回改时保留原稿，做[同尺对照](references/scenes/projected-read.md#用一个变量验证审美意见)。专项查[风格与制作](references/framework.md)及[媒体与播放](references/slide-media.md)。比较首稿或升级能力时保留首稿，用[同题与换题](references/benchmark.md#把标杆做法写成可验证的规则)复验。[审美单独打分](references/benchmark.md#满分-10-怎么评)，独立报告技术结果、审美判断和用户确认状态。
