# HTML 页面内编辑

导航：[接入](#接入现有主稿) · [标记](#标记允许编辑的对象) · [资源](#离线资源处理) · [动效](#接上原有播放器与动效) · [保存](#三种保存结果) · [验收](#按实际下载文件验收)。

编辑能力已合入 Slide-Master，直接使用母 Skill 中的脚本和运行时，不另装第二份技能。继续按 [HTML 主稿](general-design-pipeline.md#html-主稿与浏览器演示)、既定 Page Spec、共享样式和动效流程制作；新稿显式开放主要内容对象，并提供对象属性、图表数据和页面属性面板。

## 接入现有主稿

先完成真实 HTML 主稿与离线依赖，显式标记页和编辑对象，再从本 Skill 根目录运行：

```bash
python scripts/enable_html_editing.py path/deck.html --out path/deck-editable.html --deck-id report-2026-10
```

脚本将编辑 UI、CSS、运行时及来源许可内嵌进新 HTML，原有页面结构、样式与普通脚本继续保留。输入输出必须不同；再次输入已经接入的文件会报错，避免重复编辑器。运行输出含页数、槽位数、文件哈希和资源数；`packaged` 表示打包完成，浏览器验收另记。

`--deck-id` 区分不同稿件的浏览器草稿。相同稿件续修可沿用；复制为另一份报告时换 ID。省略时优先沿用根 `html[data-deck-id]`，否则按源路径和源内容派生。下载后的文件保留该身份。不要让无关报告共用 ID。

## 标记允许编辑的对象

外层固定为 `#deck.slides-offset > section.slide`，页有稳定、全稿唯一的 `data-page-id`；编辑对象有全稿唯一的 `data-edit-slot`，并给出 `data-slot-type`。不要给整页或所有 DOM 自动加标记，不把对象互相嵌套为编辑槽位。

```html
<main id="deck" class="slides-offset">
  <section class="slide" data-page-id="opening">
    <h1 data-edit-slot="opening-title" data-slot-type="text">本月经营观察</h1>
    <figure>
      <img src="assets/store.jpg" alt="门店外观"
           data-edit-slot="opening-photo" data-slot-type="image">
      <figcaption data-edit-slot="opening-caption" data-slot-type="text">现场观察说明</figcaption>
    </figure>
  </section>
  <section class="slide" data-page-id="evidence">
    <h2 data-edit-slot="evidence-title" data-slot-type="text">差异与证据</h2>
    <table>
      <thead><tr><th>项目</th><th>说明</th></tr></thead>
      <tbody><tr><th>跟进事项</th>
        <td data-edit-slot="followup-note" data-slot-type="table-cell">补充说明</td>
      </tr></tbody>
    </table>
    <p data-source-id="monthly-sales" data-edit-locked="true">
      营业额 <strong data-edit-slot="sales-value" data-slot-type="metric">1,240</strong> 万元
    </p>
  </section>
</main>
```

| 标记类型 | 适合的对象 |
|---|---|
| `text` | 真实标题、段落、图注等独立文字对象；保留语义层级。 |
| `image` | 真实 `img`；更换本地图片后将图片字节保存到 HTML。 |
| `metric` | 明确无数据绑定、允许手改的展示数字；统计值按下一段处理。 |
| `table-cell` | 真实 `td/th` 的可编辑说明内容；保持表格行列语义。 |
| `chart` | 含内嵌模型的图表宿主；图形与读数随模型重绘。 |
| `shape` | HTML 形状或内含原生 SVG 的独立宿主；可改外观与内部部件样式。 |

图表统计值直接在下节的模型与数据表中修改，图形与标签一起重算。其他外部数据绑定的显示值不单独手改：`data-bound`、`data-source-id`、`data-binding` 出现在对象或祖先时仍需 `data-edit-locked="true"`，或改用有数据适配器的对象。关联的图外文案使用 `data-chart-ref`，数值变化后实际复核其结论。

“来源记录”和“运行绑定”分开标记。冻结的输入 JSON、来源脚注或预计算文本本身不等于存在自动重算绑定；不能据此把静态标题、说明和读数全部锁住。需要人工续改的静态内容开放独立槽位，并用 `data-chart-ref` 标明受哪张图影响。当前属性一次严格引用一个图表 ID；需要覆盖多个依赖时，用各自明确的内容容器或实际数据适配器，不填空格分隔的伪多值。跨图共享的指标也须纳入复核提示或同源重算，原始输入面板明确展示的是固定基线还是编辑后数据。

选择对象后按 UI 改字、调整字号/颜色/对齐、拖动与缩放；图片用本地文件替换。拖动自由布局前应明确该页适合自由定位，完成后再查相邻对象、溢出和手机/打印布局。先尝试局部编辑，不为获得拖动能力把整本稿改成绝对定位。解锁后的自由布局层记录当前画布宽高，换窗口时整层等比缩放，文字、对象框和图片保持共同尺度；未解锁页面保留原有响应式布局。需要手机精读时优先保留原位排版，或另行设计适合窄屏的读法。


## 图表的数据、外观与几何

新主稿默认开放本页的标题、正文、图注、图片、表格说明、图表及图形。图表作为一个复合对象，移动与缩放整体；内部柱高、点位、扇区和数值标签由模型生成。

```html
<figure data-sm-chart="sales-by-region"
        data-edit-slot="region-chart" data-slot-type="chart"
        style="width:900px;height:460px">
  <script type="application/json" data-sm-chart-model>
  {
    "schema": 1, "type": "bar", "title": "各区营业额",
    "categories": ["东区", "南区", "西区", "北区"],
    "series": [
      {"id":"actual","name":"实际","color":"#2563eb","values":[530,310,210,160]},
      {"id":"budget","name":"预算","color":"#a7b6c6","values":[550,330,220,160]}
    ],
    "style": {
      "fontFamily":"Microsoft YaHei, Arial, sans-serif",
      "fontSize":22,"titleSize":28,"legendSize":20,
      "textColor":"#172033","background":"transparent","gridColor":"#dce3ec",
      "showLegend":true,"showAxes":true,"showValues":true,
      "decimals":0,"unit":"万元","yMin":0,"yMax":600
    },
    "source":"合成示例；2026年10月，单位万元"
  }
  </script>
</figure>
<p data-edit-slot="region-insight" data-slot-type="text"
   data-chart-ref="sales-by-region">东区与南区合计低于预算40万元。</p>
```

- 当前内置分组柱形、折线、环形。数据编辑表支持类别、系列名称与数值、增删类别/系列；柱线按系列配色，环形按 `categoryColors` 配色。切换类型保留数据，环形仅接受单个非负系列。
- 柱形模型顶层 `orientation` 可为 `vertical`（默认）或 `horizontal`，面板可改方向。横向条共用零基线，负值向左、正值向右、零值保持零宽并保留读数；`style.yMin/yMax` 仍表示数值轴范围；刻度取轴域内以零锚定的规则步长整数倍，不强塞非整倍数端点。横向输出保留每个类别的实际行中心与绘图区属性，需要原值表和条形沿行查读时，按渲染后的几何对齐，不能假定隐藏图例或改字号后坐标仍不变。方向和字号属样式，改数仍须复核相关文案。
- 图表专属面板提供标题、字体、标题/标签/图例字号、文字/背景/网格颜色、单位、精度、图例/坐标轴/数值显隐、线宽、柱间距与环形内径。模型的每个控件必须在成图有对应作用，不拿摆出表单当支持编辑。
- `yMin/yMax` 留空或为 `null` 时自动定轴；成绩等已定义满分的量尺、需要连续比较的图按真实语义保留共同范围。柱形轴必须覆盖零，显式范围必须涵盖所有数据。无效数值、长度不一致、越界范围和环形负值须明确报错并保留上次有效模型。
- 图表容量为1–24类、1–6系列，数值绝对值不超过 (10^{15})。容量上限不代表这些元素在任意小框内都可读；按实际字号、类别长度与数值占宽安排图框。不要静默缩字、删标签或截数据来通过布局检查。
- `data-sm-chart` 与 `data-edit-slot` 全稿唯一，模型为宿主的直接子级 JSON。JSON中含“<”须写成 `\u003c`，避免关闭 script。SVG输出无需外部图表库。复制页要生成新图表/样式身份，并改写同页 `data-chart-ref`，不能串改原页或缩略图。
- 数据、类别、系列或单位改动会将关联说明标成待复核，纯样式不触发。实际改好标题、正文及图外读数后，点击“已复核关联说明”；该记录可撤销。运行时不自动生成自然语言判断，不把提示出现当结论已经同步。
- 当前副本的模型随HTML保存。再次用脚本续作前读取编辑后HTML内的模型，核对外部原始文件是否需要更新，不能用旧JSON覆盖用户刚改的数值。

## 对象属性与页面属性

选对象后点“对象属性”；“选取元素”可定位未预标记元素的样式。“页面属性”调整当前页背景。普通文字仍可原位改字；图表内部数值走图表面板。

| 对象 | 当前界面可调内容 |
|---|---|
| 文字 | 字体、字号、字重、字形、行距、字距、对齐、字色；对象格式覆盖相应富文本局部格式。 |
| 普通对象 | 填充/背景、边框颜色/宽度/样式、圆角、不透明度、旋转。 |
| 已解锁对象 | 画布百分比X/Y/宽/高、层级；也可拖动或缩放。 |
| 图片/视频 | 替换本地素材，适应方式和焦点位置；保持素材字节随文件保存。 |
| 原生SVG图形 | 在HTML宿主标 `data-slot-type="shape"`；选择内部部件改填充、描边及适用的文字属性。 |
| 页面 | 背景色，以及保留/移除原背景图或渐变。 |

“添加”可新建文字、图片、视频、图表、矩形和椭圆。新图表的数值明确标为示例，使用者替换后才能当真实证据。属性面板只提交用户改过的字段，非法输入整次不写入。对象编辑、图表编辑和复核记录使用同一撤销/重做历史。

原位布局与自由布局两种状态保留。需要X/Y或拖缩时再解锁对象，不为开放文字样式把整页自动拆成绝对定位。SVG图表的精确几何仍由数据模型控制；图片上的烘焙文字不能当独立字体，外部复杂应用需另接适配器。

## 离线资源处理

命令支持相对/绝对本地 `img/src`、普通本地 `srcset` 候选、音视频 `src/poster`、SVG `image`、CSS `url()`，并内联本地 stylesheet 与常见 CSS `@import`。CSS 引用相对各自样式文件解析。经典外部 JavaScript 嵌为 data URL，保留原标签的 `defer/async` 时序；普通内联脚本保留。图片、字体、样式与脚本不会从远端自动下载。

远端资源、临时 `blob:` 地址、缺失文件、模块/动态资源加载等会给出具体错误，先准备本地依赖再重跑。`srcset` 输入使用本地路径和正常 `1x/2x` 或 `w` 描述符；带空格的路径用 `%20`。复杂 CSS `image-set`、`@import layer/supports`、含嵌套依赖的外部 SVG 先在制作环节合并。单项内嵌资源上限为 32 MiB。运行时产生的下载 Blob 与输入稿遗留的 Blob 地址是两种情况，前者用于真实下载。

## 接上原有播放器与动效

编辑器不代定设计参数。让页面的动效容器与可拖动对象分开，例如 `.step` 只负责淡入，其内部 `h2` 才是文字编辑对象。现有播放器监听以下两个 `document` 事件：

- `sm:edit-mode`：`event.detail.active` 为 `true/false`。进入编辑时停止计时并显示完整内容，退出时按原播放规则恢复；本事件不要求重播全部动画。
- `sm:before-export`：同步切到完整静态终态，再让运行时复制文档；异步图表与图片应在用户点导出前准备好。

下面是可直接接入淡入播放器的正例；实际稿继续使用自己已有的页/步骤状态：

```html
<style>
.step { opacity: 0; transition: opacity 240ms ease; }
.step.is-visible { opacity: 1; }
@media (prefers-reduced-motion: reduce) { .step { transition: none; } }
@media print { .step { opacity: 1; } }
</style>
<script>
let editing = false;
let pendingSteps = [];
function showFinalState() {
  pendingSteps.forEach(clearTimeout);
  pendingSteps = [];
  document.querySelectorAll('.step').forEach(el => el.classList.add('is-visible'));
}
document.addEventListener('sm:edit-mode', event => {
  editing = event.detail.active;
  if (editing) showFinalState();
});
document.addEventListener('sm:before-export', showFinalState);
document.addEventListener('keydown', event => {
  if (editing || event.target.closest(
    'input,textarea,select,[contenteditable="true"],[data-sm-editor-chrome]'
  )) return;
  // 在此保留现有翻页处理；不要在输入文字时拦截方向键或空格。
});
</script>
```

不要只用 `animation: none` 冻结仍然透明的初态。页面重开时，播放器的初始状态不能再次隐藏导出必须可读的内容；有演讲分步模式时，将它作为明确操作。翻页、明细、图表按钮宜用稳定 ID 和事件委托绑定，便于浏览器草稿恢复后继续工作。

## 三种保存结果

| 结果 | 实际保存在哪里 | 怎么判断 |
|---|---|---|
| 浏览器草稿 | 当前浏览器存储，按 deck ID 区分 | “浏览器草稿已保存”只代表本机草稿成功。 |
| 选文件写入 | 点击“保存HTML”，支持文件选择 API 的浏览器中选择目标文件 | 只有写入并关闭文件流成功后显示“HTML文件已写入”；取消不会声称写入成功。 |
| 下载副本 | 点击“下载HTML”；不支持文件写入时“保存HTML”也可降级下载 | “HTML下载已开始”表示触发下载，实际文件应出现在下载目录。 |

交付使用保存或下载后的真实 HTML。仅刷新同一页、看见草稿恢复，不能替代文件交付验证。编辑后可用撤销/重做检查操作，点“完成”退出编辑再看最终页面。

## 按实际下载文件验收

1. 先在实际生成稿件上确认标题、说明与静态派生读数确有可用编辑槽位，再改标题、正文和表格说明，调对象/页面样式、拖动缩放图表、更换图片；改变一组足以影响结论的图表数据，核对图形、标签、单位、图例及关联说明。文字分别点击空白和按 Esc 退出，再验证一次撤销/重做；新建文字还须能用普通鼠标打开添加菜单。复制页须确认副本不串改原页。
2. 实际下载 HTML，记录文件路径及哈希。关闭该浏览器上下文，新建没有缓存、没有 localStorage 的独立上下文并禁止联网。
3. 打开下载文件，逐项核对文字、颜色/字号、位置、尺寸、新图片、图表模型和数量几何；操作翻页、目录/明细与原有动效，检查控制台和外部请求。
4. 在新上下文再改一处文字，再下载并再次重开；验证编辑能力、数据状态与图片可继续保存。打印/PDF 另查完整终态、关键读数及页面边界。
5. 分开记录“打包完成”“实际编辑通过”“下载重开通过”；文件选择写入分支只有实际写入并回读过才记通过。

适用边界：本接入服务普通 HTML 演示稿、显式模型图表和原生 SVG 图形；不承诺任意 React 应用、第三方图表、复杂 canvas 或未声明的动态网络依赖无需适配即可编辑或离线运行。系统字体仍受打开设备影响，需跨设备一致时按授权嵌入字体并实渲。静态打包检查不替代上述浏览器操作验收；来源与许可随 `assets/html-editable/` 资产及生成 HTML 保留。
