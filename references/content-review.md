# 文案信息与溯源检查

## 作用与边界

`scripts/content_review.py`把可定位的事实、引用、数字和必要条件检查放进制作链。它不自动写文案，也不把“没有发现错误”当作自然、专业或审美通过。

检查分为两层：

- 无`content_contract`：只提示少数可定位的循环判断与低信息表达，返回`contract_status:not_requested`。这不代表主张已溯源。
- 有`content_contract`：核对声明主张对应的可见对象、指定来源路径、引文、数字及必要限定的位置。来源自身是否真实、标题是否被证据蕴含、因果是否成立，仍需人读。

结果为`pass/review/fail`。`review`要求人工判断，不自动删除或重写。`fail`用于声明对象不符、引用断裂、数字不支持、必要条件只进备注等可确定错误。

## 页面合同

```json
{
  "content_contract": {
    "claims": [
      {
        "object_id": "quality-claim",
        "text": "抽样20件，发现2件表面缺陷",
        "evidence_refs": [
          {"source_id": "inspection", "path": "sample"},
          {"source_id": "inspection", "path": "/defects"}
        ]
      }
    ],
    "protected_facts": [
      {"text": "仅本批抽样", "placement": "visible"}
    ]
  }
}
```

上例要求`deck.sources.inspection`含`sample:20`、`defects:2`，且“仅本批抽样”出现在页面可见正文中。只放进`notes`会失败。页面元数据`title`、图片alt、备注不被当作可见正文。

`object_id`接受原始图元ID、`component_id--object_id`及`component_id.object_id`。声明必须唯一对应一个可见文字对象。`text`可省略，直接检查当前对象文字；若显式提供，任何文字变化都必须同步更新合同。绑定自动生成的主张宜省略`text`，避免把旧文本当作静态真源。

可见文字支持普通`primitives`中的text、`text_group`中的items以及chart title。不要把未渲染的页面标题冒充已显示内容。

## 主张旁的可达支持对象

`claims.support_objects`可选，列出同页直接支持读数的对象ID。例如主张“小团队占缺口53.3%”可声明：

```json
{"object_id":"headline","support_objects":["gap-small","revenue-gap"]}
```

这要求小团队差额和总差额各有一个非空可见对象。不要让读者先从两根柱推差额，再自行算占比。ID可使用原始对象ID或带组件前缀的别名；必须唯一对应同页对象，不能引用主张本身。丢失、只在备注或元数据中出现、空文字、空数据图表及显式透明的图元会失败。非文字支持对象也可被索引，但仍由作者检查它是否真的承载读数。

**此检查仅保证支持对象唯一可达且非空，不能自动判断支持关系。** 一个可见色块不能仅因通过可达检查就成为证据；差额是否清楚标出、标注是否紧邻比较、计算与主张是否一致，仍需实图和读者验收。

## 来源、数字与单位

`evidence_refs`每项使用`source_id`及`path`。`path`支持点路径和JSON Pointer，列表索引从0开始。例如`sections.0.value`或`/sections/0/value`。JSON Pointer的`~0/~1`正常解码，不执行表达式或通配符。

`quote`可选；提供后必须在指定来源段落中找到。数字会去除千位逗号、规范负号，按页面显示精度核对。比例和单位换算必须显式声明`scale`，例如来源到课率`.875`、页面`87.5%`使用`scale:100`。不会猜测万元、亿元、份额与百分比之间的换算。

引用应尽量指向具体标量或短段落。引用整份大表只证明数字在被引结构中出现，不能证明它确实对应当前对象、期间或论证关系。

`check_numbers:false`会变成`review`，不能获得“数值已验证”的pass。

## 与通用数据绑定协作

存在`chart_bindings`时，模块调用`initial_binding_receipt(deck)`重新计算，而不相信输入自带的回执。仅当重算出的文字等于当前可见文字、字段表达式确实依赖图表值时，才接受其计算结果支持派生数字。

模板里的静态数字不会因模板被绑定就自动获得证据。字面量`38.5`也不能冒充图表派生值。条件表达式可以支持分类主张，但模块不自动证明“高于去年”“原因在价格”等措辞在语义上正确；推断、因果仍需审阅。

## 显式数值关系（可执行，不猜文案）

在既有`claims[].analysis`数组声明运算，随`build.py`自动复算并写入`copy-review.json`；确定矛盾在渲染前阻断。没有声明不算已检查。

```json
{"op":"compare","relation":"lt","left":{"source_id":"s","path":"current"},"right":{"source_id":"s","path":"previous"}}
```

`compare`支持gt/lt/eq/gte/lte。任一操作数声明`scope`时，两端须为相同非空口径，否则review。它只检查声明关系，不能自动识别句中“高于”是否与lt相符，作者仍须核对文案。

```json
{"op":"ratio","numerator":{"source_id":"s","path":"part","scope":"同期间同总体"},"denominator":{"source_id":"s","path":"total","scope":"同期间同总体"},"value":82,"scale":100,"decimals":0,"tolerance":0}
```

`ratio`要求显式scale、显示精度decimals(0–12)、非负有限tolerance；按Decimal四舍五入后比较。口径缺失/不同只review，不擅断原稿错；不把声明值加入已验证证据。零分母、非数值、失效引用、非法运算均fail。scope相同只是声明，不证明业务总体真的一致；unknown/unconfirmed/未知/待核等占位口径按未知处理。容差内但不等于计算显示值的声明仅为review，不能替代来源。运算错误不能通过`check_numbers:false`关闭。

## 信息增量检查

先问：删掉这句话，读者会少知道哪个事实、比较、计算要求、条件、判断或行动？

- “按现有目标难以完成全年目标”：用目标解释目标，缺少当前节奏、差额或完成要求。
- “两案规模不同，差额不代表节省”：若规模和预算已经通过结构明示，常识性防错说明没有增加信息。
- “增长但仍需关注某指标”：只给关注对象，没有交代该对象发生了什么。

程序只标出匹配的文字片段、对象与理由。不能据此删除必要边界，也不禁用“可能、预计、暂未验证”等承载事实置信度的词。专业术语和长句本身不构成低信息证据。

## 调用

```powershell
python scripts/content_review.py input.json --out copy-review.json
```

或在制作链中调用`audit_copy(deck)`，将返回值保存为`copy-review.json`。有确定错误时CLI退出码为1；review仍退出0，交付需单独记录人工处理结果。

测试覆盖制造质检与培训两种不同内容、修改数字、引用断链、引文不符、丢限定、只放备注、比例换算、通用绑定派生值与伪回执边界。机器测试不代替成品文案审读。

