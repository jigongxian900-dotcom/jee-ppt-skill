# 让折线或圆环成为可编辑的主图

先定比较对象、时序、单位、分母、范围与原值。以精确图形为整页起稿的参考，选定后再提取无字无图表底板。风筝在底板上，线在图表里。青柠皮可以在底板上，果肉各块由工作簿决定。生成图的比例不能用于计算。

## 按关系选

- 连续等间距时点用折线。缺期或间距不同，另用带真实时间坐标的图。不可连过缺口。保留共同纵轴和原值。装饰线如被误读为预测就移除。
- 同一分母、互斥穷尽、两到五项严格正数可用圆环。混合正负用共零线。细查小差异优先条形。圆心写分母含义与主占比，外侧给类别、原数和增量。

## 还原与复测

把 scripts 加入 Python 导入路径。矩形用 EMU，字号和线宽用磅。以下示范接口，实际位置和颜色从选中的整图读取。

```python
from pptx.util import Pt
from story_charts import trend, composition, revise
shape = trend(slide, tuple(map(Pt, (84,150,752,180))), weeks, counts,
              name="每周销量（杯）", bounds=(5300,10000), ink="00463B", point="D2EB0F")
ring = composition(next_slide, tuple(map(Pt, (456,27,464,464))),
                   periods, increments, name="分时增量（杯）",
                   inks=["A8CA09","FA663D","FFBF23"], paper="FFF0D1")
# 先保存原件，在试改副本中调用 revise(shape, changed_counts)。
```

副本保留类别、工作簿引用、坐标和颜色，改变能看见的值。独立直标不会随工作簿刷新，重算标题、总数、标注和占比。用同一渲染器导出两次同尺寸完整页面。页号从 1 起。

```sh
python scripts/chart_geometry_proof.py orig.pptx edit.pptx 2 orig2.png edit2.png
python scripts/chart_geometry_proof.py orig.pptx edit.pptx 3 orig3.png edit3.png
```

同色背景、字或图标干扰定位时，用全页像素实测位置补 --x-limits 首点横坐标 末点横坐标，或 --ring 圆心横坐标 圆心纵坐标 外半径。两次共用坐标。核对工作簿、缓存、点位或扇区角度。再把旧渲染当新渲染跑一次，必须被拒绝。最终目检直标、原图残字、单位和视觉关系。
