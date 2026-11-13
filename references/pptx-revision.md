# 原位修改与结构保真审计

`scripts/pptx_revision.py` 对现有 PPTX 的 ZIP/XML 做定点修改，不用 python-pptx 重写整稿。适合已批准版式下的明确文字、图片、原生分类图数值修订，不承诺任意旧 PPT 都能处理。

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

`page_id` 对应 `p:cSld/@name`，`shape_name` 对应原生 shape 的 `p:cNvPr/@name`，均须唯一定位；页码不作为定位依据。支持组内的原生文字框、图片、图表。缺少稳定标识时先盘点，不能按页序猜测。

相对图片路径：传入 JSON 文件路径时，相对该文件目录；传入 dict 时，相对进程工作目录。

### 原生文字

只修改选定文字框中的 `find`，默认精确匹配一次；可显式声明其他正整数 `expected_count`。匹配可跨同段相邻的不同格式 run，但不能跨段、硬换行、字段或 tab。支持原生文本框，不包括表格、SmartArt、图片上的文字。换行结构修改需要单独设计处理。

保留每个 run 的格式、段落属性以及匹配范围外文本。替换文字按原匹配 run 的字符容量分配，最后一个匹配 run 接收余下文字；若替换较短，后续 run 保留但文字可为空。因此不推测新词的语义强调位置，混排修订后必须目视确认强调是否合适。

### 图片

替换已有嵌入图片 shape。保留名称、bbox、裁剪、旋转和 shape 属性。新图片建立独立 media part 和独立 relationship，原媒体不删除；同页或别页共享旧图片的对象不会跟着更换。支持 Pillow 验证通过的 PNG、JPEG、GIF、BMP、TIFF。保留裁剪值不等于构图适合，图像长宽比变化后需目视复核。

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
python shared/skills/slide-master/scripts/test_pptx_revision.py --fixture-dir [private development evidence omitted]
```

第二条命令生成双页原稿、混排文字/共享图片/双系列原生图表、`changes.json`、修订稿和回执。测试覆盖混排样式、图片同页与跨页共享隔离、cache/workbook 同步、其他 ZIP entry 逐字一致、坏匹配不写出半成品及公式拒绝。该合成样例只证明相应结构行为，不作为真实 Office 视觉通过证据。
