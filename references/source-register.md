# 来源记录与许可

制作时在项目页稿或备注中保存实际数据来源、参考页码、素材授权与转用范围。外部案例仅作校准与维护资料。技能研究快照随项目保存，原记录未改写。

## 起飞、Ref-to-PPTX、Oil Slide 和 SlideMuse

将参考项目的做法落实到本技能已有的内容、视觉或交付步骤。项目决定、页面 ID、视觉计划与验收结果沿用 Jee PPT 自己的格式。

| 上游版本与许可 | 可迁移的方法 | 对应入口 |
| --- | --- | --- |
| [起飞 46efce6](https://github.com/chenxupeng1990-eng/qifei-proposal-skill/tree/46efce6c024ca6675da43d338a79dc2259073a9c) · [PolyForm Noncommercial 1.0.0](https://github.com/chenxupeng1990-eng/qifei-proposal-skill/blob/46efce6c024ca6675da43d338a79dc2259073a9c/LICENSE) | 从材料定读者决定、组织章节和证据。旧稿先拆对象与关系，逐页说明证据去向。 | [提案工作流](proposal-workflow.md)、[旧稿重构](pptx-revision.md#从旧稿到新版)。这里使用自有文案、程序和素材。 |
| [Ref-to-PPTX e184bf9](https://github.com/forguse/ref-to-pptx-skill/tree/e184bf9957871fb722bf7bef210d92142077a99e) · [MIT](https://github.com/forguse/ref-to-pptx-skill/blob/e184bf9957871fb722bf7bef210d92142077a99e/LICENSE) | 从原件锁定决定观感的局部。对照实际字形、裁切及前后关系，把导出造成的变化定位到层。 | [三联验收](visual-to-editable.md#三联验收)，沿用本技能的原生制作与审阅记录。 |
| [Oil Slide b06e186](https://github.com/oil-oil/oil-slide/tree/b06e186eaf6ff2bfa30242d7903c5b0ba64d29bf) · [MIT](https://github.com/oil-oil/oil-slide/blob/b06e186eaf6ff2bfa30242d7903c5b0ba64d29bf/LICENSE) | 先定整页，再拆图层。共同材质、字阶和品牌身份从母图继承，单页构图随主证据变化。 | [整页视觉设计](styles/oil-slide.md)和[提示词编译](visual-gen.md#写能画出来的提示词)。本地 [Oil Slide 原件与工具](https://github.com/oil-oil/oil-slide)是早期版本的第三方收录，保留[版权与许可](https://github.com/oil-oil/oil-slide/blob/main/LICENSE)。 |
| [SlideMuse 74703c9](https://github.com/helloo1568/slidemuse/tree/74703c9aa02ee621d89d4ea6b55514a8e4551194) · [MIT](https://github.com/helloo1568/slidemuse/blob/74703c9aa02ee621d89d4ea6b55514a8e4551194/LICENSE) | 同内容六宫格选型，逐页把参考图和当前文案放入同一真实请求。用可信数据重建图表，保留原图与返修记录。 | [三方向](autonomous-style-choice.md#多页稿用六宫格选风格)、[分层与可选后端](visual-to-editable.md#原版选图与还原)。后端适配器调用独立安装的 SlideMuse。 |

## 2026-12-04 花叔 Design 3.4.2

| 本机原文 | 迁移做法与验收 |
| --- | --- |
| [三方向](../../huashu-design/references/directions.md)、[Deck](../../huashu-design/references/modules/deck.md) | 先用多条构思分别确定题材主角、参考机制和读序，再挑真实候选。多页用开场与证据内页一起验风格与容量。[Jee PPT 选稿](autonomous-style-choice.md#同题三方向首稿) |
| [打磨](../../huashu-design/references/polish-loop.md)、[从 HTML 渲染到 PPTX](../../huashu-design/references/pptx-from-rendered-html.md) | 从实际画面找主要损失，改后同尺寸重看。在实际 PowerPoint 复核，直接核对可读文字和关键对象。 |
| [动效](../../huashu-design/references/modules/motion.md)、[视频导出](../../huashu-design/references/video-export.md) | 起始、变化与终止按同一时间线验收。既有素材和录屏用[媒体嵌入](slide-media.md)，长镜头或复杂 HTML 动画按需渲染。 |

## 2026-12-01 设计手册的一手资料

| 一手材料 | 迁移到 Jee PPT 的做法 |
| --- | --- |
| [Lieflat Code Video 的 Lens 与生产说明](https://github.com/larashero3-dotcom/lieflat-code-video#see-the-motion-before-choosing-the-shot) | 把设计手法分章节编号，按页面目的或动作寻找候选，给出适用条件和组装方式。公开示例的代码及资产许可有商业限制，手册采用自主文字、分类和已有实现。 |
| [Lieflat Charts 图型目录](https://github.com/larashero3-dotcom/lieflat-charts/blob/main/catalog.md)及[报告目录](https://github.com/larashero3-dotcom/lieflat-charts/blob/main/report-catalog.md) | 图型按数据形状和看图任务检索。报告布局另按信息密度、阅读方式和整体职责选。 |
| [Oil Slide 的画风说明](https://github.com/oil-oil/oil-slide/blob/main/oil-slide/references/art-directions.md)、[画布与节奏](https://github.com/oil-oil/oil-slide/blob/main/oil-slide/references/brand-and-canvas.md)、[提示词结构](https://github.com/oil-oil/oil-slide/blob/main/oil-slide/references/prompt-compiler.md) | 用具体媒介、材质、光向、色彩和字体写清风格。按场合决定哪些视觉特征跨页保留，页面任务变化时换布局或景别。 |
| [The Vignelli Canon](https://www.rit.edu/vignellicenter/sites/rit.edu.vignellicenter/files/documents/The%20Vignelli%20Canon.pdf) | 从信息的意义起稿，再用边距、列、模块、字级、图文尺度与留白组织。手册将它们落实为同轴明细、图框与元素对齐。 |
| [IBM Carbon 网格](https://www.carbondesignsystem.com/building-blocks/foundations/2x-grid/guidelines)、[排印](https://www.carbondesignsystem.com/building-blocks/foundations/typography/overview)、[图标](https://www.carbondesignsystem.com/building-blocks/foundations/icons/guidelines) | 用一致建立对齐、间距、字体职责与稳定图标语言。PPT 的列宽、字体和大小按内容与观看方式实际设计。 |
| [Tableau 视觉实践](https://help.tableau.com/current/blueprint/en-us/bp_visual_best_practices.htm) | 依读者问题和上下文选择图形。通过位置、大小、色彩以及单位、图题和解释建立视觉层级和读数入口。 |
| [Microsoft PowerPoint 易读和无障碍指导](https://support.microsoft.com/en-us/accessibility/powerpoint/make-your-powerpoint-presentations-accessible-to-people-with-disabilities) | 兼顾读序、对比、字号、留白与实际编辑。在必要场景配置替代文本和阅读顺序。 |

演示场景、编号、组合及落位规则由 [Jee PPT 设计手册](design-catalog.md)按实际交付条件整理。

## 2026-12-01｜六个公开仓库的制作与验收

| 固定版本的原文 | 落在 Jee PPT 的做法 |
| --- | --- |
| [Ref-to-PPTX 的风格保真](https://github.com/forguse/ref-to-pptx-skill/blob/e184bf9957871fb722bf7bef210d92142077a99e/references/style-fidelity.md) | 标杆先用自己的判据复看。实渲在整页与局部对照，定位读序、图片裁切与导出造成的影响。 |
| [PPT Master 6.10.1 的图表制作](https://github.com/hugohe3/ppt-master/blob/ecc52633e52b010b42cc74264500d5b8aadf170b/skills/ppt-master/references/executor-chart.md) | 先确定比较、绘图区和数据尺度，再画标记、放标签。保留需要编辑的原对象，预览与交付检查同一份关系。 |
| [归藏 PPT 的制作与验收](https://github.com/op7418/guizang-ppt-skill/blob/93d21bf4a73a851907a6eb00acbf30618236667a/SKILL.md) | 从实际渲染量出最拥挤一处，先修局部间距和容器。需要时按证据关系重排。 |
| [起飞的跨页语义核验](https://github.com/chenxupeng1990-eng/qifei-proposal-skill/blob/06e8c8866d0128dc2e83da2b4de4ff92de38dc46/references/cross-page-semantic-qa.md) | 试换相邻推导页。指出失去的先决事实，在实渲里定位该事实和下游结论。 |
| [Open Kimi 的分析决策指南](https://github.com/acnlie/open-kimi-ppt-skill/blob/c32890fe0985bdf668f2722fed30f1010bdf24c9/skills/open-kimi-ppt/reference/slides_categories/analysis-decision.md) | 一页有多种口径时，从数值就近找到适用的时间、基数或单位，并能核回原始数据。 |
| [Anthropic 的 PPTX 制作与 QA](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/pptx/SKILL.md) | 原生对象、实际版面和编辑承诺各用对应证据。复制后承诺可独立修改时，在副本检查两页是否意外共享数据。 |

落实位置见[叙事](04-叙事与幽灵稿.md)、[验收](07-验收与修改.md)与[对照评测](benchmark.md)。本地规则与程序独立实现。研究快照按各项目许可留存。

## 2026-12-01｜Oil Slide 参考目录精读

| 上游原件 | 落在 Jee PPT 的做法 |
| --- | --- |
| [画风方向](https://github.com/oil-oil/oil-slide/blob/main/oil-slide/references/art-directions.md) | [艺术指导](styles/oil-slide.md)，写到可见工艺、主角动作、内页调整和检查。证据图也能成为整页主角。 |
| [品牌与构图](https://github.com/oil-oil/oil-slide/blob/main/oil-slide/references/brand-and-canvas.md) | [开放选型](style-routing.md)，从原件核品牌身份，用能定调的页和最难读的页一起试。 |
| [提示词](https://github.com/oil-oil/oil-slide/blob/main/oil-slide/references/prompt-compiler.md) | [整页、续页及素材提示词](visual-gen.md#写能画出来的提示词)。以六段组成整页请求，固定风格段，从同一母图按新证据重构图。 |
| [设计基线](https://github.com/oil-oil/oil-slide/blob/main/oil-slide/references/design-baseline.txt) | [Jee PPT 通用设计基线](visual-gen.md#写能画出来的提示词)借鉴整页主次、对齐、底材和文字净区的要求。创意字形、媒介和装饰沿用用户与实际场景的决定。 |
| [重建与 PPTX](https://github.com/oil-oil/oil-slide/blob/main/oil-slide/references/restore-and-pptx.md) | [重建和保真](visual-to-editable.md#重建顺序与保真)，分素材、量结构，实看 PowerPoint 输出，编辑代表对象核验。 |

## 2026-11-30｜Oil Slide 流派与字体排印

固定提交 d6ec982999da3a470b9e870ad0ca755c5039677b。14 个方向取自其流派表及说明，4 个高密度方向由 Jee PPT 补充。原 [流派说明](https://github.com/oil-oil/oil-slide/blob/main/oil-slide/references/art-directions.md) 与 [MIT 许可](https://github.com/oil-oil/oil-slide/blob/main/LICENSE) 见上游；当前候选不打包原文。候选条目的版式、字体角色和颜色是面向本技能的实施记录。Oil Slide 的组合字体与真实字重落在 HTML 和重建说明中，中文和数字按当前使用条件选装及复核。 [官方主文](https://github.com/oil-oil/oil-slide/blob/d6ec982999da3a470b9e870ad0ca755c5039677b/oil-slide/SKILL.md) · [字阶与还原](https://github.com/oil-oil/oil-slide/blob/d6ec982999da3a470b9e870ad0ca755c5039677b/oil-slide/references/restore-and-pptx.md)

## 2026-11-29｜三顿公开客户端与经营 KPI

三顿作者公开了调研、策划草案、按内容分配画幅和整页 SVG 的方法。官网首页加载的图表模块保留 `chart_slots` 与 `chart_theme`，按 `data-chart-slot-id` 注入图表，已有图表重绘时沿用槽宽、高和变换。公开样式预览用同一入口画柱和折线。本站服务端生成与 PPTX 导出实现未由前端证实。Jee PPT 独立实现可比目标刻线、累计差额带和原值明细，布局和数据按对象 ID 接续。 [作者的方法](https://linux.do/t/topic/1782304/1) · [三顿图表编辑](https://sandun.cc/docs/editing/images-charts) · [三顿导出](https://sandun.cc/docs/export/export)

查阅 Stephen Few 的子弹规格、Tableau 金融案例第 5 页及 Barrick 财报演示第 5、11、13 页。迁移的是可辨的目标刻线、同类小图组织、整页证据与说明的主次。用 1109 汇报第 8 页核对实际达成、累计缺口和逐月原值。 [子弹规格](https://mail.perceptualedge.com/articles/misc/Bullet_Graph_Design_Spec.pdf) · [Tableau 金融案例](https://www.tableau.com/sites/default/files/whitepapers/7_essential_finance_dashboards.pdf) · [Barrick 财报展示](https://s25.q4cdn.com/322814910/files/doc_presentations/2026/Barrick_Q3_2026_Results_Presentation.pdf)

## 2026-11-29｜从 PPT Studio 学习可执行设计

核对了上游固定提交的 Skill、版式目录、设计规则、科研样例脚本与亮蓝白和现代版式图库。Lucide 本地 JSON 保留矢量路径和标签，代码把中文词映射到图标。Theme 同时提供语义色、字体、几何和页面外观，科研布局由 Deck 方法直接生产，PowerPoint 排版引擎检测实际文字边界。Jee PPT 沿用已有 Tabler 和原生构建链，将实测的动作卡与同列办事处指标做成可查的配置和制作函数。科研画面保留为场景参考。 [作者文章](https://mp.weixin.qq.com/s/WtE3E-fKQ954am3suDRHeQ) · [PPT Studio 固定提交](https://github.com/bvb6417/ppt-studio/tree/626e26eea3a884106ac02454cd71a0c0f194a3ef)

## 2026-11-29｜三顿改版与 PPT Master 选路

从三顿公开文档核对原稿资产、原稿/初稿/设计稿、单页重做、回退和两类生成模式。本地工作流接入同页三版并排，沿用定点批注、版本绑定确认、原位编辑和双制作路线。产品的在线账户、积分、分享和后台调度属站点机制，本次取证限公开文档。 [三顿美化流程](https://sandun.cc/docs/create/beautify) · [设计模式](https://sandun.cc/docs/design/render-modes) · [对话修改](https://sandun.cc/docs/workflow/chat)

PPT Master 的路由先区分生成、模板和原生编辑，再按证据类型分流图、表和定性结构。其财务密页风格参考中包含数字对齐与行内微图。Jee PPT 将制作入口与金融证据选择分别接在现有样板和原生编辑链上。 [路由](https://github.com/hugohe3/ppt-master/blob/main/skills/ppt-master/workflows/routing.md) · [图表](https://github.com/hugohe3/ppt-master/blob/main/skills/ppt-master/references/executor-chart.md) · [高密度数据表达](https://github.com/hugohe3/ppt-master/blob/main/skills/ppt-master/references/visual-styles/data-journalism.md)

2026-11-21 以前的历史研究记载见工作区 `active/slide-mater/indonesia-report-template-20261121/skill-backup/references/source-register.md`。日常制作取法从 [框架职责](framework.md) 进入。

## 2026-11-29｜设计决策与原生生产融为一条流程

| 读到的做法 | 进入的制作环节 |
| --- | --- |
| Sober阿铭从实际案例提取逻辑关系族和图形参数，将页面职责、构图与整套节奏分开判断 | [逐页蓝图](04-叙事与幽灵稿.md#逐页蓝图)、[逻辑图选择](logical-diagrams.md)、[代表样页](autonomous-style-choice.md) |
| 按场合选真实素材、生图或程序化视觉，与文字数据层分工。字体、色彩、Logo 和实际字面分别可校准 | [生产方式](general-design-pipeline.md#从源材料到正式交付)、[共享样式](03-主题与视觉语言.md#从选定样页提取规范)、[实渲检查](07-验收与修改.md) |
| Angie D. 在含空间规格的蓝图里原位改内容，以同内容 HTML 样页试风格，再做原生 PowerPoint、实渲返修并保留论文原图 | [主流程](../SKILL.md#共用制作顺序)、[蓝图](04-叙事与幽灵稿.md#逐页蓝图)、[原图分层](01-分层与可编辑.md) |
| 两文都用代表页、实渲和返修来确认实际可用性 | 从最难一页验证原生转换，把可复用的改法扩到全稿，保持内容与输出同源 |

确认读到两篇正文、Sober阿铭的构图与对齐示意，以及 Angie D. 的英文原文。校准页数随任务和风险选择。作者介绍的是各自的做法和案例，平台效率、文件数量和实测指标依其自述。 [Sober阿铭](https://mp.weixin.qq.com/s/UD1NQPAQDAQ8uJmQy2qylA) · [深度记事](https://mp.weixin.qq.com/s/C8FjdZQ3PDuzZt89Uheu7Q) · [Angie D. 原文](https://medium.com/write-a-catalyst/how-to-generate-editable-slides-with-ai-that-look-good-1aec3146f8cd)

同日用花书 Chrome 读到老炮PPT的字号层级笔记正文，提炼同级一致与标题、模块标题、正文应清楚可辨的判断。示例字号随画幅、字形和阅读距离调整。写入 [工作汇报](scenes/work-report.md) 的分区与正文。主页里其余已见标题的笔记未取得正文。 [老炮PPT 主页](https://xhslink.cn/o/9YjPUqIZ13i) · [字号层级笔记](https://www.xiaohongshu.com/explore/6add7c21000000003302b1c1)

### 汇报内容与信息图验证

随后用花书 Chrome 读取了六篇笔记的正文，并查阅宝玉信息图的内容分析、信息组织与版式选择。本轮采用以下可执行关系。笔记里的字号、节点数量和间距作例子，具体尺寸由当前页面决定。

| 原帖或方法 | 采用的判断 |
| --- | --- |
| [内容顺序](https://www.xiaohongshu.com/explore/6af294cd000000002a026db1) | 开场直给结论和需决定的事，章节有事实支持的判断，行动有可验结果。 |
| [多段文字](https://www.xiaohongshu.com/explore/6affc4140000000018027ea9) · [宝玉信息图](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-infographic) | 先判断主从、并列、步骤、比较或反馈，再定图形和画风。精确数字和细节保留在原有证据层。 |
| [流程图](https://www.xiaohongshu.com/explore/6aeac4e400000000160063b4) · [时间轴](https://www.xiaohongshu.com/explore/6b026564000000001603c12f) | 保持主线易循，角色、条件和例外就近呈现。日期间距承担时长时按实际比例。 |
| [多图表](https://www.xiaohongshu.com/explore/6ae6b776000000000e037a5a) · [页面对齐](https://www.xiaohongshu.com/explore/6adedf52000000001703c4fb) | 保持相同读数角色与对齐基准。同一批对象跨图保留顺序，主辅图幅面跟随阅读任务。 |

真实样稿取自用户的 2026 年 10 月经营分析报告 11 月 9 日汇报版，第 5 页验证横向查找行动与验收，第 8 页验证月达成、同比与累计明细的对象匹配。此轮记录了制作人同题对照，整套风格和阅读速度仍需独立复测。

## 2026-11-28｜制作正文的差距与调整

| 参考来源与实际读取范围 | Jee PPT 0.55.0 的缺口 | 写回的位置 |
| --- | --- | --- |
| 起飞 GitHub 分支 7e145bb 的全稿审查阶段与跨页语义复核 | 已有标题连读和「前后关系」字段，缺承接对象、证据增量与下一页必须回答的问题，重复页也缺修法 | [跨页接力](04-叙事与幽灵稿.md#跨页接力)，用既有蓝图字段记录 |
| PPT Master 本机 6.8.0 的生成流程、执行锁规范和包豪斯设计稿 | 已有构图记录与编辑检查，共用规则和单页决定仍散，几何如何表达关系也缺四场景对照动作 | [整套共用与单页决定](general-design-pipeline.md#整套共用与单页决定)及[主关系决定构图](whole-slide-direction.md#主关系决定构图)，沿用已有样式和 Page Spec |
| Frontend Slides 本机 Skill 的视觉探索与样稿真实性规则 | 已有两张样页，入口没有明确读者应在样页上看到哪些证据，以及可复用什么 | 主文第四步和[主关系决定构图](whole-slide-direction.md#主关系决定构图)，用同材料和真实密度试排 |
| 起飞与 PPT Master 的评审后回写方式 | 现有验收分层指出检查项，发生缺陷时还要判断先改内容、构图、共享样式还是导出 | [回到产生问题的位置](07-验收与修改.md#回到产生问题的位置)，按故障位置复核实际产物 |

以上写入原创规则，使用既有蓝图、样式和页面文件。外部代码、模板与媒体素材均未纳入。评估以当次读取的正文为准。来源：[起飞固定提交](https://github.com/chenxupeng1990-eng/qifei-proposal-skill/commit/7e145bb) · [PPT Master](https://github.com/hugohe3/ppt-master) · [Frontend Slides](https://github.com/zarazhangrui/frontend-slides)。

## 2026-11-22常见风格与文案提炼

依据用户本轮要求，读取以下一手机构、实际设计方、品牌/系统与方法作者资料，将原创迁移规则写回[风格入口](style-library.md)、[12方向施工规则](styles/presentation-rules.md)、[主题选型](style-routing.md#按主题与阅读条件选型)、[文字提炼](04-叙事与幽灵稿.md#从原文提炼可见重点)及原文案审读。检索日期2026-11-22；既有四场景、内部四家族、Page Spec、编辑运行时和授权流程沿用。

| 来源 | 实际采用的知识 | 迁移范围 |
| --- | --- | --- |
| [瑞士国家图书馆：International Style](https://www.nb.admin.ch/en/the-international-style-1950-1970) | 网格、排印、理性构图、摄影和克制色彩 | 转为共轴与角色层级，不指定全球字体或字号 |
| [Bauhaus-Archiv海报馆藏](https://www.bauhaus.de/en/discover/article/our-history-part-4-a-statement-with-a-message-the-poster-collection/) | 几何、排印、摄影与随主题变化的实践 | 几何承担内容结构，原色是候选 |
| Pentagram：[Stern](https://www.pentagram.com/work/stern/story)、[Sight and Sound](https://www.pentagram.com/work/sight-and-sound) | 灵活网格、图像尺度及来自题材的识别机制 | 编辑式适应不同页职责，中文重新试排 |
| [Aesop设计哲学](https://www.aesop.com/philosophy-on-design.html)、[MUJI产品理念](https://www.muji.us/collections/what-is-muji) | 各自对功能、环境或材料工序的取法 | 克制品牌与自然材质属于本次实务归纳，两者不合并成同一流派 |
| IBM摄影：[类型](https://www.ibm.com/design/language/photography/overview/)、[构图与技巧](https://www.ibm.com/design/language/photography/tips-and-techniques/) | 根据沟通职责选摄影；明确焦点、光感与裁切 | 对本用户落实真实感生图与精确原生层分工；IBM自身滤镜/景深偏好不成为全局规则 |
| [Brutalist Web Design](https://brutalist-web.design/)、[Neobrutalism.com](https://neobrutalism.com/docs) | 作者的内容优先宣言、另一组件系统的厚边硬影配方 | 分清数字粗野与新粗野，均为具体实践来源 |
| [V&A Art Deco](https://www.vam.ac.uk/articles/an-introduction-to-art-deco)、[Met Memphis馆藏](https://www.metmuseum.org/art/collection/search/489883) | 装饰几何、材料与工艺；后现代图案/色彩与观念 | 区分受控装饰和结构几何，保护数据编码 |
| [RISO官方](https://www.riso.co.jp/english/company/risoart/concept.html)、[Risolana工作室](https://www.risolana.org/printing) | 孔版、分色、叠印和纸色的材料过程 | 位图纹理局部使用；数值与正文不做重影 |
| Pentagram：[Public Theater](https://www.pentagram.com/work/the-public-theater)、[LIT](https://www.pentagram.com/work/lit) | 排印承担身份，运动与题材建立关系 | 中文按语义块，终态完整可读 |
| Apple：[Materials](https://developer.apple.com/design/human-interface-guidelines/materials)、[Motion](https://developer.apple.com/design/human-interface-guidelines/motion) | 材质分层、目的性动效和减少动态要求 | 转为局部材料与动作职责，不移植平台控件或声称通用未来主义标准 |
| [Government Analysis Function图表](https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts/) | 减少遮读数的纹理、阴影与3D装饰；按实际缩放判断 | 普通经营数量图保持准确平面几何，真实三维问题按其任务处理 |
| IBM：[2x Grid](https://www.ibm.com/design/language/2x-grid/)、[Type scale](https://www.ibm.com/design/language/typography/type-scale/)、[动效技巧](https://www.ibm.com/design/language/animation/tips-and-techniques/)；[Carbon网格指南](https://www.carbondesignsystem.com/building-blocks/foundations/2x-grid/guidelines) | 内容与目标先行、字体角色、跨文字系统试排、密度与动态复杂度的关系 | 只取机制；IBM Plex参数、CJK 95%调整与网站列数不设为当前中文演示默认值 |
| [Michael Alley方法教程](https://www.craftscicom.org/ae_tutorial.html)、[Penn State研究介绍](https://writing.engr.psu.edu/research.html) | 技术演示中的句式主张与视觉证据 | 证据页采用可支持的结论；方法/问题/品牌页保留其职责，自读必要说明留页内 |
| [Nielsen Norman Group原始网页阅读研究](https://www.nngroup.com/articles/how-users-read-on-the-web/)、[GOV.UK内容结构](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-structure/) | 扫读、意义明确的标题、重点前置与去重复 | 转为词段强调和文案分工；网页阅读比例及效果量不当PPT指标 |
| [W3C中文排版需求2026-11-04草案](https://www.w3.org/TR/2026/DNOTE-clreq-20261104/)、[WCAG 2.2对比说明](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) | 中文标点/换行/混排，适用文字对比阈值 | 中文文档是进行中的Group Note Draft；实际字形、画布缩放和投影继续实看 |

来源事实与本Skill提出的演示规则分别标明。上述材料以原创概述和规则转译使用，作品图片、字体文件、完整文章及第三方模板未纳入本次资产。12方向与10类主题是按条件调用的知识覆盖；新增文档、文本简报试用、真实成稿实渲和独立审美评阅分别记录，不以来源数量代替成品能力。

## 2026-11-22｜Dashi PPT 的编辑组织

来源：[chuspeeism/dashi-ppt-skill](https://github.com/chuspeeism/dashi-ppt-skill/tree/d2b75389ca056a3a8fb5b997b79a098acce0c189)，固定提交 `d2b75389ca056a3a8fb5b997b79a098acce0c189`，Skill 0.4.14。读取主文、README、版式控件清单、控制台及文字编辑实现、页面运行时、持久化模块和导出许可。按现有框架吸收“内容数据单源、按对象显示适用属性、提交后重渲染、保存状态分清”的组织方法，见 [HTML编辑](html-editing.md)。图表模型、原生SVG渲染器和对象属性面板为本项目独立实现；不复制其主题模板、编辑运行时或导出引擎。

Dashi 的主要控制台由预先声明的滑杆、开关和选项生成，官方亦限定自定义范围；不据此声称它支持任意字体/属性或通用数据表编辑。本次为源码研究，未安装运行其整套生产链。仓库主体 AGPL-3.0；当前 html-deck-to-pptx 子包仅限作为该 Skill 的组件使用，未提取接入。

用户同日新增小红书《做了接近一百个PPT的心得》[短链](https://xhslink.cn/o/2xQ4OD2p757)。当前仅见用户所贴标题片段，直链到登录页且当前浏览器连接不可用；正文和配图待核验，未将推测内容写成已吸收原则。

## 2026-11-21｜浏览器编辑运行时

来源：[archlizheng/frontend-slides-editable](https://github.com/archlizheng/frontend-slides-editable/tree/e5663e6a0bdc2c2a673198bab3fb61036a7f20ee)，固定提交 `e5663e6a0bdc2c2a673198bab3fb61036a7f20ee`。读取 `SKILL.md`、`editor-runtime.md`、参考 HTML、模板槽位适配及保存／导出实现。提取编辑界面、对象操作、富文本、历史记录、整页状态序列化与槽位适配为 [运行时资产](../assets/html-editable/provenance.json)，制作入口与约束见 [HTML 编辑](html-editing.md)。

MIT，Copyright (c) 2026 LI ZHENG；保留 [许可原文](../assets/html-editable/LICENSE-source.txt)。适配修补槽位图片在导出重开后再次替换、复制槽位身份、稳定业务页 ID 及编辑／导出状态事件。保留现有 Page Spec、设计职责与用户已选方向，不引入上游预设模板、强制发现问卷、全局字体上限或另一个活动 Skill。运行时验收覆盖实际下载 HTML 的继续编辑；原生 PPTX、数据重算与其他框架继续走各自既有链路。

## 2026-11-21｜视觉导演方法定点融合

来源：[BinZHang-C/directing-presentation-visuals](https://github.com/BinZHang-C/directing-presentation-visuals/blob/135be39a5a7cbdf8b9810b510603047614e24c0f/skill/directing-presentation-visuals/SKILL.md)，固定提交 135be39a5a7cbdf8b9810b510603047614e24c0f。已读取主 Skill、style-system、page-roles、deck-coherence、asset-truth、data-graphics 与 MIT 许可；独立复核还覆盖 contracts、render-qa、示例说明和匿名 A/B 文档。方法经原创改写后融入以下现有职责，未复制生产脚本、schema、评分系统、参考像素或示例品牌资产。

| 上游方法 | 当前归属 |
|---|---|
| 风格词转可见机制、视觉主张、固定与可变参数、实质候选差异 | [主题](03-主题与视觉语言.md#把风格词写成可见决定) |
| 对象外框／实际字面／图像主体三类锚点 | [排版](layout-core.md#对齐要看三类锚点) |
| 线条归属、素材职责、具体反模式 | [元素规范](type-and-shape.md) |
| 页面家族与有意转场 | [整本节奏](06-整本节奏.md#把同类页组织成一套表达) |
| 保留内容锚点的局部修正 | [验收修改](07-验收与修改.md#修改回归) |

MIT，Copyright (c) 2026 BinZHang-C；保留 [许可原文](sources/directing-presentation-visuals.LICENSE.txt)。该许可不自动涵盖外链图片。沿用本 Skill 的 HTML 默认路线、Page Spec、代表页与已有授权；不移入上游固定三方向、额外审批停点、2 px／32 px 门槛、Gold 固定评分和强制全链 PowerPoint 要求。仓库基准登记不等于已实看全部参考；本次未运行其生产代码或独立复现其 A/B 质量结论。

## 2026-11-21｜韩不咸：从样页提取规范与提示词

来源：[《如何用ai agent做ppt（工作流+审美积累）》](https://www.xiaohongshu.com/explore/6afa8fab000000002b02ae73)，作者韩不咸，访问于 2026-11-21。已读公开正文与全部 17 张配图，重点复核图 3、11–13 的方向、规范提取、配图分工和精准修改提示词。采用原创指令改写，未将原图、完整原文或案例素材装入 Skill。

| 来源位置 | 吸收方式 |
|---|---|
| 图 2–3：内容先行、同内容比较方向、用封面和内页展示 | 沿用任务与蓝图；[主题](03-主题与视觉语言.md#从选定样页提取规范)补代表页及方向指令 |
| 图 11：从选中 Demo 提取可执行规范 | 颜色用途、字体角色、间距和方向禁用项回到既有共享样式 |
| 图 12：精确图形与氛围素材分工、固定图像提示词中的共同部分 | [图像融合](visual-gen.md#整套配图的固定项与变化项)补固定项／变化项与制作指令 |
| 图 13：真实内容验证页型、HTML 演示、按页按对象修改 | 保留 HTML 主路线；[修改回归](07-验收与修改.md#修改回归)补精准修订指令 |
| 图 16–17：按受众组织内容、讲稿与页面分工、具体审稿 | 复用四场景、现有蓝图与阅读复核，不另建平行流程 |

原文的固定候选数、封闭四页型、逐页先确认及“100%还原”不作为通用要求；模型与工具优劣属于作者经验，未转为本技能能力结论。HTML 动效编排来自用户本轮明确要求，文章没有提供相应参数或实现提示。灵感站点只作为待按需检索的入口，未据此声称已逐站研究。

## 2026-11-21｜五库结构与实现深读

本轮按固定提交研究入口、职责拆分、代表规范、实际模板或运行代码及许可。以下方法经原创改写回到现有职责，未运行上游生产脚本、安装运行框架或复制其模板代码。

| 来源与固定版本 | 实际研究重点 | 已吸收位置 |
|---|---|---|
| [nicobailon/visual-explainer](https://github.com/nicobailon/visual-explainer/tree/9d5f880b7e8e0a9a80c890b8e1bb6918b68481ad) | 主指令、HTML/图解/表格规则、解释器渲染与运行时；页面状态、叙述与图形联动 | [HTML 主稿与状态](general-design-pipeline.md#播放状态与导出终态)、元素的表格与逻辑关系 |
| [op7418/guizang-ppt-skill](https://github.com/op7418/guizang-ppt-skill/tree/93d21bf4a73a851907a6eb00acbf30618236667a) | 主 Skill、A/B 模板实际 CSS、components、layouts、layouts-swiss；标题、正文、指标组、引用和成对比较骨架 | [中文排印](type-and-shape.md#中文排印与文字组)、[间距与图文](layout-core.md#区域边距与组件间距) |
| [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master/tree/63a03673d5c3c928e7f52983a2c8ec65bac30002) | Skill 6.10.0、workflows 路由、plan-core、strategist 八项需求、shared-standards-core、executor-base、图表与全幅引用 SVG 及经营复盘方法模板 | [约束类型](framework.md#约束类型分清楚)、排印与语义文字单元、区域分工 |
| [slidevjs/slidev](https://github.com/slidevjs/slidev/tree/437f139ccd4c8482a193b217922e7800a5b3baec) | Markdown/Vue 演示框架、文档与项目 Skill、click/step 状态、Motion/过渡、主题布局、CLI 与浏览器导出 | HTML 页/步骤/数据状态、前后导航、打印与导出语义 |
| [open-slide/open-slide](https://github.com/open-slide/open-slide/tree/69e72aaea5bdc12526c74f927eacac697e629d91) | React 幻灯组件与演示应用、step/context、共享对象转场、HTML/PPTX 导出和界面接线 | 活动页与缩略图区分、对象 ID、快翻页清理、终态与交付能力分清 |

归藏两套模板的字号、字重、网格和色彩具有具体风格前提；中文按真实行数与最长行试排，文字角色同时控制行高、字距与行宽。沿用本 Skill 的正文要求，不照搬 8:1 级差、超细大字、固定页型配额或每几页换底色。其文档与模板存在 lead 字号、正文字重和网格列数差异，采用机制并按当前任务实值归一。

PPT Master 的八项需求用于核对画布、页数、沟通情境、沟通方式与风格、颜色、图标、排印和素材；已有信息直接复用，不新增两阶段审批。它的字号/行距表是所选画布和字体的试排初值。SVG 转换协议与其校验阈值不迁成所有 HTML 的规则。

Visual Explainer 的实际渲染会引用外部字体；Open Slide 的 HTML 导出会序列化 DOM 并重建部分导航/步骤，不等同完整 React 运行时。Slidev 当前 CLI 代码含独立的截图 PPTX 与 pptx-editable 路线；Open Slide 原生 PPTX 已在导出菜单接线，其旧文档的“尚无原生导出”落后于代码。这里只记录源码证据，不把存在入口写成已验证输出质量。具体任务采用时仍按运行清单、实际字体依赖、编辑承诺与实开结果判断。

许可：Visual Explainer 为 MIT（2025 Nico Bailon）；归藏为 AGPL-3.0，限原创方法整理，未复制模板 HTML/CSS/JS 或素材；PPT Master 为 MIT（2025–2026 Hugo He），其可选依赖和第三方资产单独核查；Slidev 为 MIT（2020-PRESENT Anthony Fu）；Open Slide 为 MIT（2026 Yiwei Ho）。本轮没有把任一上游框架加入生产依赖。

## 2026-11-21｜Claude Artisan 风格资料与既有品牌库

来源：[ara-mkr/claude-artisan](https://github.com/ara-mkr/claude-artisan/tree/ae6d3add319e7be885f8b02fc0feec8085b0bfc1)，固定提交 ae6d3add319e7be885f8b02fc0feec8085b0bfc1。实际 Skill 名为 design-language，原始 catalog 含 224 项、9 类，实际 deep-spec 文件亦为 224；README 与主 Skill 的部分“199”计数滞后，按实际文件与数据登记。

已读主 Skill、决策树、catalog 结构及包豪斯、粗野主义、新粗野主义、瑞士、杂志编辑、动态排印的代表规格，并检查动态排印 HTML 示例。整库采用同一提取规则保留原始 catalog 和每条的风格机制、辨识差异、参数候选、纠偏与来源；其余条目为结构化提取，未逐条独立制作演示。省略上游执行脚本、重复 Tailwind、十类控件清单和源工作流。当前入口见 [风格与品牌适配](style-library.md)，资料及哈希见 [索引](styles/claude-artisan/index.md) 与 [manifest](styles/claude-artisan/manifest.json)。

MIT 许可完整保留：[仓库许可](styles/claude-artisan/LICENSE-source.txt)，Copyright (c) 2026 akhil；[design-language 许可与商标说明](styles/claude-artisan/LICENSE-design-language.txt)，Copyright (c) 2026 design-language skill authors。第三方品牌资产、字体和外部参考作品未随资料卡复制。

既有 [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md/tree/8147538b4226ae41e2487a9179e3bcc1f68e8554) 保持原目录与原内容，实际本地 74 份 DESIGN.md。新增 [直达索引](styles/brand-index.md) 连接现有文档，不重复安装。抽读 Apple、Linear 与 Stripe 条目的角色参数；Stripe 目录里的文件自称 inspired interpretation。按第三方分析、实测、推定和迁移建议分清来源身份，不当作官方品牌授权或中文投演参数。

## 2026-11-21｜设计资料合集的选择性吸收

| 来源 | 固定版本、实际读取范围与许可 | 取用方式 |
|---|---|---|
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/b49177d32788f2dc585c42831d845dacf1ebed2c) | 主 Skill、typeset、craft-floor、LICENSE/NOTICE；Apache-2.0，NOTICE 另列第三方许可 | 按阅读任务确定表现强度，按文字角色精修，视觉判断与机械检查分别记录。全局眉题禁令、字体偏见及固定圆角政策不引入；不安装 CLI/Rust/扩展。 |
| [alexpate/awesome-design-systems](https://github.com/alexpate/awesome-design-systems/tree/5f21c294018a460d9d51118ca21c463a37838209) | 实际是 README 索引、LICENSE、封面；Unlicense。沿链接读取 [Carbon Typography](https://www.carbondesignsystem.com/building-blocks/foundations/typography/overview) 与 [Spacing](https://www.carbondesignsystem.com/building-blocks/foundations/spacing/overview) | 按文字、间距、数据、语气等缺口定位官方规则。正文任务与表达性标题分别定强度；组件内距由组件管理，组件间距归父布局。Carbon 的 IBM Plex 参数不当作微软雅黑默认值。 |
| [kzhrknt/awesome-design-md-jp](https://github.com/kzhrknt/awesome-design-md-jp/tree/10b1b944ea9ea59a527e6e9f7c55b3d9b4f9489c) | DESIGN 模板、贡献规范、MUJI、资生堂的 DESIGN 与 preview.html；MIT（2026 contributors） | 补语言与字体回退、语义断行和标点规则；区分官方规定、观察、推定与建议，并核规格/样例是否一致。日文字形、字距、palt 与网页小字号不直接套到中文 PPT。 |

这些集合是具体缺口的研究入口。已吸收的原创规则放回元素、排版、风格适配与既有验收；没有复制其整套品牌内容、扩展或字体。新增参考必须说明实际读过的规范位置、可迁移机制和适用条件，不能用星数、数量或已收录替代设计证据。



## 公开作品如何落到制作步骤

| 原作或公开流程 | 可复用的决定 | 制作入口 |
| --- | --- | --- |
| [Stout Pitchbook，GDUSA 2026 获奖](https://gallery.gdusa.com/project/stout-pitchbook-refresh-and-style-guidelines) | 多团队共用一套视觉和讲述规则。提取可交接的字体角色、图像策略及颜色语义，用不同职责的真实页验证。 | [选定样页后校准](03-主题与视觉语言.md#从选定样页提取规范) |
| [Capistrano Valley Christian Schools，GDUSA 2026 获奖](https://gallery.gdusa.com/project/capistrano-valley-christian-schools-presentation) | 原作按七阶段把复杂决策讲成可跟进的路线。依据本题真实阶段与决策点定章节及导航。 | [跨页接力](04-叙事与幽灵稿.md#跨页接力) |
| [Pentagram《A Data Love Letter to the Subway》](https://www.pentagram.com/work/a-data-love-letter-to-the-subway) · [2026 SEGD 荣誉奖](https://segd.org/news/celebrating-the-winners-of-the-2026-segd-global-design-awards/) | 把连续出现的真实对象做成可识别主角。状态变化或事实揭示时再动，保持对象身份和尺度，让静态终态可读。 | [讲述节拍](general-design-pipeline.md#按讲者节拍走) |
| [Oil Slide](https://github.com/oil-oil/oil-slide) · [宝玉 Slide Deck](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-slide-deck) | 先比较完整画面，将获选方向用于整套。需要快分享时可交整页图像，需要改稿时保留文字、数据和图像各自的对象，复核重建后的读序。 | [选稿](autonomous-style-choice.md#保存选稿和恢复) · [图像路线](visual-gen.md) |
| [PPT Master](https://github.com/hugohe3/ppt-master) · [Slide Maker](https://github.com/addsumtech/slides_maker) · [Open Artifact Slides](https://github.com/JimLiu/open-artifact) | 把可编辑层、实际渲染、审阅定位和重开证据沿交付串起来。按范围选择母稿、逐页追查或 Office 原生校验。 | [原生交付](native-pptx-workflow.md) · [逐页改稿](autonomous-design-loop.md#showme-逐页改稿) |
| [Oil Skill Creator](https://github.com/oil-oil/oil-skill-creator) | 工具核对产物与记录，Agent 判断版式与取舍，用户决定风格。按项目记录从可用中间成果恢复。 | [选稿记录](autonomous-style-choice.md#保存选稿和恢复) |
