# 原生 PowerPoint 制作与交付

制作或修改 PPTX、POTX 时，按实际任务取用对应步骤。HTML 及静态交付沿用各自入口。

| 任务 | 实施 |
| --- | --- |
| 阅读原稿或选模板 | 取原稿的页序、标题、表格、图表读数和备注。用整套缩略图认出版式，再开与当前任务最接近的原尺寸页。识别共同主题、母版占位、必要源图及需要继续编辑的对象。 |
| 新建成套演示 | 从用途和审阅方式定主题，再分章节安排开场、证据和行动。确定共用颜色职责、字级、对齐与页眉。使用真实版式的项目在母版里维护版式和命名占位，每一页另做主视觉和读序。 |
| 重用与改稿 | 已有模板先从副本填内容，检查同类占位名称、换行、图标和自动续页。局部更新[保留原始对象](pptx-revision.md)，成册调整遵循顺序、备注和链接。比较新旧文件时，将继承的模板问题和本次新增问题分别核对。 |
| 排印、图像、备注 | 在交付环境核对汉字和数字字体。文字、表格、矢量图标、图片各用可读、可编辑的载体。视任务为非装饰性图片提供有意义的描述，为演讲另存逐页讲稿或原生备注。 |
| 数据与图表 | Office 支持的图形优先用原生图表及内嵌工作簿。套柱、组合、次坐标轴、堆叠标签按图型查完整轴定义、范围和合法位置。复杂图按已选路线提供可编辑几何或图像，保存源数据和查数位置。参照[证据图设计](scenes/chart-integration.md)及[改数绑定](chart-bindings.md)。 |
| 交付 | [三次核对](07-验收与修改.md#pptx-的三次核对)。先抽读导出文件，再查包结构、内部关系和图表数据，最后逐页看实渲。按用户实际环境编辑一个代表对象、保存重开。受影响的数值、正文、标签和备注一起校对。 |

## 将主题落到实际文件

新建原生 PPTX 时，可在制作源稿中提供 office_theme。填写 name，按需填写 heading_font、body_font 和 colors。颜色键可用 dk1、lt1、dk2、lt2、accent1 至 accent6、hlink、folHlink，使用六位 RGB。生成器把配置写进 PowerPoint 母版主题，供后续新增对象与选色。已有元素上显式指定的字体与颜色保持其设计值，适用检查仍以实渲为准。

新建成套稿若要求母版和命名占位，采用已支持该结构的模板或结构化生成路线。搭建小样时先在 PowerPoint 新建一页并实际填充标题、数据和备注，再扩到其余版式。按[路由](general-design-pipeline.md#pptx-交付)兑现实际对象与版式。

紧凑型原生表格用 `kind: table_chart`、`presentation: compact`。可用 `header_fill` 设置表头底色，`text_color` 设置默认字色，`rows[].fill` 设置行底色，均为 `#RRGGBB`。指定 `signed_column` 时该列仍按正负显示原有语义色。用最长字段在 HTML 预览和 PowerPoint 中核对对比与列宽，再实际修改一个单元格并重开。

## 复用母版与原稿

同事在 PowerPoint 改过标题、批注或图表后，以他提供的最新文件为原稿，在副本中按页和对象局部修改。原稿另存过时取最新的那份。原生导出入口会核对同目录上次交付的成品，发现手改就保留现有文件。仍需从结构化母稿出一份对照时，使用新的输出目录。

把用户认可的模板留在其项目或自有模板库。记录来源文件、主题、对应版式和代表页。每次排版从工作副本取用，先填一页最长标题或最密证据，检查占位、主题、备注和图表后再扩展全稿。模板与外部工具可以各自升级。

局部改稿从原对象入手。原稿有公式、图标内部细节、备注特殊行、嵌入工作簿或跨页链接时，选其中真实存在的对象做冒烟核对。保存重开后，在使用者能看到的视图里核对变化。如果要动母版或源图表，先确认新版本的影响范围，再按[原位修改与结构保真](pptx-revision.md)选择路线。

## 官方方法参照

能力映射以 [Anthropic PPTX Skill](https://github.com/anthropics/skills/blob/main/skills/pptx/SKILL.md) 为参考。它把文稿读取、模板选型、结构化新建、原生图表、文件核验和最终实渲编排为制作路线。这里沿用 Jee PPT 的输入、图表、修改和验证工具。源代码及许可见 [Anthropic 原项目](https://github.com/anthropics/skills/blob/main/skills/pptx/LICENSE.txt)。

独立模板库以及原稿往返时易丢失对象的检查，参考 [PPT Master 6.10.0](https://github.com/hugohe3/ppt-master/releases/tag/v6.10.0)。

保留手改成品、比较实际渲染及按模板对象定位的做法，参考 [Ref-to-PPTX 的改稿说明](https://github.com/forguse/ref-to-pptx-skill/blob/7134c34e2c43afaea1baba71030bd21c86ef20e7/references/revision-and-review.md) 与[模板填充说明](https://github.com/forguse/ref-to-pptx-skill/blob/7134c34e2c43afaea1baba71030bd21c86ef20e7/references/local-template.md)。
