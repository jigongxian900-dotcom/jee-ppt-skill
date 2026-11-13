# 通用文字角色与轮廓构图

`scripts/design_composition.py`提供可运行的声明式构图层。`expand_design(deck)`把文字组和语义轮廓展开为已有的`primitives`，供同一SVG和原生PPTX路线使用。它不选择审美方向、不自动改写文案，也不把特定经营页固化成母版。

## 先明确内容角色，再填写视觉参数

1. 写出本页主要任务：解释、比较、建议、识别或引导操作。
2. 安排第一眼、随后理解和深入核对的内容。角色可叫`claim/product_name/body/metric/qualifier`，但不强制采用这几个名字。
3. 为角色定义字体、字号、字重、行高、颜色和对齐。不同页面可覆盖角色；产品口号、纯文字观点、专业图表无需共享一组字号。
4. 按信息关系划分区域，再决定区域内的断行与组间距。删除无信息的句子，不靠缩字塞进既定布局。
5. 实际渲染后核对字体替代、线条与文字归属、阅读次序和留白。几何检查不能代替这一步。

## 文字组输入

```json
{
  "schema": "slide-master/v1",
  "size": [1600, 900],
  "design": {
    "typography": {
      "claim": {"font":"Microsoft YaHei", "size":64, "bold":true, "color":"#173E46", "line_height":1.1},
      "support": {"font":"Microsoft YaHei", "size":28, "color":"#506A6D", "line_height":1.4}
    }
  },
  "pages": [{
    "id":"p1",
    "design":{"typography":{"claim":{"font":"STZhongsong", "size":70}}},
    "regions":{"argument":[80, 110, 960, 600]},
    "components":[{
      "id":"argument-copy", "type":"text_group", "region":"argument",
      "items":[
        {"id":"claim", "role":"claim", "text":"先写清楚主张，\n再安排阅读顺序。", "gap_after":32},
        {"id":"support", "role":"support", "text":"事实、比较和限制各有位置。", "style":{"color":"#246D77"}}
      ]
    }]
  }]
}
```

示例省略任务标题、来源绑定等普通deck必填字段，仅说明构图层。字体名字是示例，生产时按任务和机器可用性选择，不随技能分发字体。

样式优先顺序：`deck.design.typography[role]` → `page.design.typography[role]`逐字段覆盖 → item直接样式字段 → `item.style`。文本角色留在生成对象的`text_role`和`style_role`，便于后续文案检查。文字不会因主题切换自动改写。

文字组支持以下几何输入，三种方式互斥：

- `region:"名称"`，引用当前页`regions[name]=[x,y,w,h]`。
- `box:[x,y,w,h]`，显式区域。
- `at:[x,y],width:w,height:h`，省略height时以画布底边为下界。

items使用显式`\n`断行。`gap_before/gap_after`定义组内留白；`line_height`是字号倍数。超宽、超高、负间距、未知角色、非法字体/颜色值都会明确失败。模块不自动折行、改写或缩字。宽度检查按显示列数估算，不是实际字体度量；通过后仍须在PowerPoint看真实文本。

## 形状先有职责

```json
{
  "id":"proposal-region", "type":"contour", "box":[920,0,680,900],
  "spec":{
    "kind":"curved_panel", "role":"group",
    "purpose":"把待评审方案与支持证据分开，边界不编码数量",
    "color":"#492D3D", "fill":"#492D3D", "width":0,
    "side":"left", "bend":0.18
  }
}
```

|形状|可承担的职责|约束|
|---|---|---|
|`curved_panel`|分组、比较区域、包含|曲面是区域边界，不表示数值变化|
|`stepped_band`|分组、比较、先后阶段|阶差不能冒充数量差；不是自动流程图|
|`bracket`|分组、比较、就近标示|开放路径、不填色；归组对象需要清楚|
|`brace`|分组、比较、就近标示|真正Bezier控制点，不用采样折线冒充曲线|
|`ribbon`|强调、标示|只强调有信息价值的内容，不默认每页加标题带|
|`chevron`|明确先后关系|必须填写`relationship`，不能用装饰箭头制造因果|

全部轮廓都必须填写`role`和`purpose`。默认路径在指定区域内；`side`可左右镜像。`bend/notch/step`为0至0.5之间的形态参数，分别控制曲度、凹口和阶差。它们控制构图，不是数据编码。

轮廓输出为原生`M/L/C/Z`命令，SVG和PPTX共享同一几何。一般路径引擎另支持`Q`。曲面、花括号和其他曲线对象保留原生控制点，不变成图片。括号与花括号不能填色。`opacity`为0至1，`width`为非负描边宽度。

模块记录`design_expansion.components`，保留页面、组件、角色、职责和区域。`quantity_encoding:false`是输入契约，不是自动语义证明；作者仍须核对形状是否可能让读者误解数量或因果。

## 从优秀技能吸收的方法与适用边界

本层把前期研究中的共同方法转成独立实现：文字角色与断句、页面任务与轮廓职责、区域与绘图区控制、整页图文共同构图。具体来源及许可见[source-register.md](source-register.md)，不引入外部PPT技能作为生产依赖。

- 归藏的文字主次、共轴和短句节奏，可用于观点、说明和产品口号；固定衬线、蓝白分屏或极细巨字不能当通用默认。
- ppt-master的形状选择与图框/绘图区分别控制，有助于保留原生编辑能力；本模块的轮廓不替代其全部图表或模板库。
- huashu、frontend-slides的整页空间关系与角色分工，可指导区域设计；网页动效与交互不能直接冒充PPT的静态阅读质量。
- QIFEI、SlideMuse及图片型路线的主视觉一致性，可指导画面与精确对象层共同设计；不能为了完整画面把精确数据全部烘焙成图片。

这些是方法迁移，不是对所有来源能力的复刻承诺。区域、字体、轮廓由本题内容决定；函数存在、测试通过或路径可编辑，都不等于自动获得高级审美。

## 矢量图表文字也使用角色，不再逐页改引擎

`style_chart_ops(ops,spec)`提供同一图表的纯复制样式层。图表规格可声明：

```json
{
  "kind":"stacked",
  "size":[1080,520],
  "typography":{
    "title":{"font":"Microsoft YaHei","size":32,"bold":true},
    "axis":{"font":"Microsoft YaHei","size":21,"color":"#506A6D"},
    "label":{"font":"Microsoft YaHei","size":22},
    "value":{"font":"Aptos","size":26,"bold":true}
  }
}
```

优先读取文字对象显式`text_role`，其次`style_role`。没有声明时，识别通用图元ID：

|图元ID|文字角色|
|---|---|
|`chart-title`|`title`|
|`axis-*`、`h-axis-*`|`axis`|
|`value-*`、`seglab-*`、`tot-*`|`value`|
|`label-*`、`cat-*`、`legend-*`|`label`|
|其他文字|`body`，只有显式提供此样式才改变|

显式文字角色也可使用自定义名称，并在`spec.typography`中提供对应样式。支持`size/font/color/bold/italic/align/line_height`。无`typography`时输出与原图元完全等值，保留旧行为。

此层只调整文字样式，并在需要时增大文字框的最小高度；不改文字内容、x/y/宽度，也不动任何数量形状、线、路径和数据几何。作者必须为较大文字预留绘图区和标签区，不能把增字号误认为自动完成布局。若标签碰撞，应回到图框、绘图区、排列或表达方式作调整。实际渲染仍是必要验收。

## 运行与验证

独立展开：

```powershell
python scripts/design_composition.py input.json --out expanded.json
```

`expanded.json`只有普通组件，可走既有生产链。主构建入口集成此展开后，高层输入可以直接构建。重复展开是幂等的，输入对象不被修改。

相关测试：

```powershell
python scripts/test_design_composition.py
```

测试覆盖页面角色覆盖、局部样式、不同画布、超宽/超高明确失败、六种轮廓、语义限制、控制点边界、图表文字角色与数量几何不变，以及SVG和原生PPTX实际导出与重新读取。Office真实渲染和用户审美接受仍须单独记录。

生成轮廓的原生对象名为`<component-id>-path`，不同轮廓不会重名；这使多轮廓页面可被精确选择、编辑与验证。图表的`point_colors`可按系列和类别强调重点，颜色映射不得改变数据几何。
