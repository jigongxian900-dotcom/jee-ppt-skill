# 原位修改与结构保真审计

`scripts/pptx_revision.py` 对现有 PPTX 的 ZIP/XML 做定点修改，不用 python-pptx 重写整稿。适合已批准版式下的明确文字、图片、原生分类图数值修订，不承诺任意旧 PPT 都能处理。

## 已有 PPT 的美化示例

用户要求整套美化时，先打开最新原稿，按下面四步做。保留原稿和首渲，挑同一页并排确认阅读有没有变轻松。

> 请把我上传的 PPT 美化成适合这个受众和场合的可编辑版本。保留事实、数字、已确认的结构与必要分析。
>
> 1. **定视觉基调。** 从主题和场合选一套主辅色、字阶、图形和图片语言。先做一张普通内页和一张最密的内页，确认两页有共同的视觉特点。
> 2. **逐页理版面。** 找出每页最该先看到的事，给它足够的画幅。按内容选卡片、证据图、流程或时间线，把说明贴到对应的图和节点。
> 3. **统一配色和字体。** 定好标题、正文、数字和口径的字号、字重、行距。强调色留给需要首先看到的判断，跨页颜色含义保持一致。
> 4. **按实渲打磨。** 检查对齐、边距、裁切、投影、字和图的对比。封面、目录、过渡、尾页按各自任务调整，密内页同时检查数字和正文。保留可编辑对象，导出后打开检查。

## 从旧稿到新版

1. **读手上的资产。** 对 PPTX 或 POTX 先跑 `python "<技能目录>/scripts/makeover_inventory.py" "原稿.pptx" --out "原稿清点.json"`，在浏览器或 PowerPoint 连看实页。记录页序、母版和版式、上屏、备注、原生表格与图表系列、内嵌工作簿、分组、连接与图片。图片文字、SmartArt、外链和缺缓存图表查原件。输入为 PDF 时按页取得文本与渲染，按图核对数据或回查原表。
2. **先决定改什么。** 摆出受众、这套稿要解决的问题和原稿值得保留的结构，只追问会影响重构的缺口。已有内容的整套重构沿用已核实的证据，按[章节承接](proposal-workflow.md)重排关键判断。纯模板先列封面、章节、正文、重图和收尾等职责，用最长真标题和真实高密内容试最难版式。
3. **把旧关系做清楚。** 对每个旧页记录保留、拆分、合并或迁移到哪一页。给保留的关键数字、关系节点和原始证据图标出处与新落点。移进备注或附录时写清新位置。先找原图让读者看到的时间顺序、分支、传递和比较，再给新版安排图文。方向待定时，用同一组原页做[三版实稿](autonomous-style-choice.md#同题三方向首稿)。选定后把常用版式试成可复用母版。换图型时保留可查的原值与单位。
4. **对照后交付。** 按页对应表比对原版和新版实渲，追索关键数字、节点与关系。为清点命令增加 `--compare "新版.pptx"`，核对全稿原生表格的单元格和合并关系、原生图表系列、类目及缓存读数。报告有差异时，回到具体原页和新落点。改表结构、改图型或源数据修订时，按获授权的改动与工作簿复核。结合[真实渲染验收](07-验收与修改.md)实改保存重开。讲稿按最后页序复核。项目需要审稿时给[工作台](proposal-workflow.md#母稿工作台)，模板交付按要求附可复用的实际版式与样页。

清点工具核对原生对象是否仍在新版中。重排后的页与对象去向、流程语义、工作簿实值和视觉质量按原页与新落点复核。

## CLI 与 API

```powershell
python shared/skills/slide-master/scripts/pptx_revision.py input.pptx changes.json --out revised.pptx --report receipt.json
```

```python
from pptx_revision import revise_pptx
receipt = revise_pptx("input.pptx", "changes.json", "revised.pptx")
```

所有操作先在内存中完成验证。任一操作失败，不产生新 PPTX，也不覆盖已有输出。输入和输出必须不同。成功时用同目录临时文件验证后原子替换输出。输入不得在处理期间变化。CLI 成功返回 0，失败返回 2，失败回执带原因。

## changes 契约

```json
{
  "schema": "slide-master/pptx-revision/v1",
  "operations": [
    {
      "op": "replace_text",
      "target": {"page_id": "page-01", "shape_name": "headline"},
      "find": "原有表述", "replacement": "修订表述", "expected_count": 1
    },
    {
      "op": "replace_image",
      "target": {"page_id": "page-02", "shape_name": "hero-picture"},
      "path": "replacement.png"
    },
    {
      "op": "set_chart_point",
      "target": {"page_id": "page-03", "shape_name": "revenue-chart"},
      "series_index": 0, "category_index": 2, "value": 42
    }
  ]
}
```

`page_id` 对应 `p:cSld/@name`，`shape_name` 对应原生形状的 `p:cNvPr/@name`，两者均须唯一。支持组内的原生文字框、图片、图表。

普通模板缺少页面名称或含重名形状时，先在用户指明的当前 PPTX 查清原文、页序和对象 ID。在变更 JSON 顶层填写该文件完整的 `source_sha256`，操作的 `target` 改用 `{"slide_number": 2, "shape_id": 27}`。`slide_number` 从 1 开始，使用演示文稿中的实际排列顺序，计入隐藏页。`shape_id` 只标识这一页上的对象。文字操作仍需给出 `find` 与预期匹配数。原稿经过手工保存、另存或重排后，应从当前版本重新核对定位。指纹不符、对象重复或定位方式混用时，修订会停止。

相对图片路径：传入 JSON 文件路径时，相对该文件目录；传入 dict 时，相对进程工作目录。

### 原生文字

只修改选定文字框中的 `find`，默认精确匹配一次；可显式声明其他正整数 `expected_count`。匹配可跨同段相邻的不同格式 run，但不能跨段、硬换行、字段或 tab。支持原生文本框，不包括表格、SmartArt、图片上的文字。换行结构修改需要单独设计处理。

保留每个 run 的格式、段落属性以及匹配范围外文本。替换文字按原匹配 run 的字符容量分配，最后一个匹配 run 接收余下文字；若替换较短，后续 run 保留但文字可为空。因此不推测新词的语义强调位置，混排修订后必须目视确认强调是否合适。

### 图片

替换已有嵌入图片 shape。保留名称、bbox、裁剪、旋转和 shape 属性。新图片建立独立 media part 和独立 relationship，原媒体不删除；同页或别页共享旧图片的对象不会跟着更换。支持 Pillow 验证通过的 PNG、JPEG、GIF、BMP、TIFF。保留裁剪值不等于构图适合，图像长宽比变化后需目视复核。

选过换图候选时，保留该候选的实际裁窗预览，把旧嵌图字节的 SHA-256 写入 `expected_image_sha256`，选定的新文件 SHA-256 写入 `replacement_sha256`，字段都放在 `replace_image` 操作内。补丁的 `source_sha256` 绑定原稿。使用前打开当前版与已选版同尺度复核关键主体位置。文件指纹变化时重新确认候选和源图，成功写入后在 Office 复核实际裁切和附近内容。

### 原生分类图数据点

`series_index`、`category_index` 均从 0 开始。只支持引用内嵌 Excel 简单 A1 单行/单列范围的分类图数值系列；直接更新选定工作表 cell 的 XML 和该点的 `numCache`。复用 `chart_bindings._number/_range` 验证有限数值与源范围。不重建图表，不用 openpyxl 保存 workbook；嵌入 workbook 其他 ZIP entry 的内容保持不变。

拒绝外部引用、公式单元格、缺失缓存、二维源范围、共享 chart/workbook、同一源 cell 被其他图表引用使用、XY/scatter，以及新数值越过固定数值轴。其他含动态公式或特殊 Office 扩展的 workbook 需单独复核；工具不负责公式重算。系列/类目数、名称、样式与轴设置不修改。

修改图表数据不会自动修改图外结论、标签或条形。回执 `requires_explicit_binding_refresh=true`；若存在声明绑定，另行显式调用 `chart_bindings.refresh_pptx`，并对刷新产物再次做全稿回归。刷新会重存 PPTX，原位修改工具对未修改 ZIP entry 的逐字保真承诺不延伸到该独立步骤。禁止把尚未刷新的图外结论描述成已联动。

## 回执与验收边界

- `changed_parts`：原 PPTX 中内容发生变化及新增的 ZIP part。
- `changed_objects`：操作、稳定 target、涉及 part 与具体修改证据。
- `changed_part_hashes`：变更 part 的输入/输出 SHA256，新增 part 的输入哈希为空。
- `unchanged_objects_on_target_slides`：目标页上未授权对象的规范化 XML 哈希与一致结果；不把整页的 XML 重新序列化误判为这些对象被改动。
- `unchanged_slide_parts`：未指向的 slide XML 的 SHA256 及逐字一致结果。
- `unchanged_entry_count`：与输入 payload 一致的 ZIP entry 数；非目标 slide 及无修改 part 的内容逐字保留，ZIP 压缩后的字节流不承诺相同。
- `visual_fidelity=not_verified`：结构保真不等于视觉保真。仍须实际 PowerPoint 打开、渲染、检查文字换行、图片构图、图表轴和标签；本工具不启动或关闭 Office。

## 隔离测试与可运行样例

```powershell
python shared/skills/slide-master/scripts/test_pptx_revision.py
```

第二条命令生成双页原稿、混排文字/共享图片/双系列原生图表、`changes.json`、修订稿和回执。测试覆盖混排样式、图片同页与跨页共享隔离、cache/workbook 同步、其他 ZIP entry 逐字一致、坏匹配不写出半成品及公式拒绝。该合成样例只证明相应结构行为，不作为真实 Office 视觉通过证据。
