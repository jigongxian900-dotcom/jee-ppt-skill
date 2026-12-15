"""Rebuild AFTER RAIN's editable slide layer above three generated text-free plates.
Run this file from an installed checkout with the public requirements available.
No generated reference slide is embedded in PowerPoint.
"""
from pathlib import Path
import sys
from pptx import Presentation
from pptx.util import Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.oxml.ns import qn
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'scripts'))
from native_pptx import add_text, add_command_path, clear_effects, I, rgb
from story_charts import composition

D = Presentation()
D.slide_width = I(1280)
D.slide_height = I(720)
D.core_properties.author = 'Jee PPT'
D.core_properties.last_modified_by = 'Jee PPT'
D.core_properties.title = '城市雨落之后 · 青屿屋顶花园'
D.core_properties.subject = '虚构项目，用于展示整页生图与原生重建'
INK = '102D12'
COLORS = ['173E1B', '31B2A8', 'C0D0AA']
SER = 'STZhongsong'
LAT = 'Times New Roman'
SCALE = 1280 / 1672

def new(idx, note):
    global slide
    slide = D.slides.add_slide(D.slide_layouts[6])
    slide._element.cSld.set('name', f'page-{idx:02}')
    plate = slide.shapes.add_picture(str(HERE / f'plate-{idx}.png'), 0, 0, D.slide_width, D.slide_height)
    plate.name = f'无字底板 {idx:02} · 可替换'
    slide.notes_slide.notes_text_frame.text = note

def txt(name, text, x, y, width, size, font=SER, bold=False, align='left', space=0):
    obj = add_text(slide, dict(id=name, text=text, x=x*SCALE, y=y*SCALE, w=width*SCALE,
      h=size*1.42*SCALE, size=size*SCALE, color='#'+INK, font=font, align=align,
      bold=bold, italic=False, single_line=True))
    obj.name = name
    obj.text_frame.auto_size = MSO_AUTO_SIZE.NONE
    for p in obj.text_frame.paragraphs:
        for run in p.runs:
            run._r.get_or_add_rPr().set('spc', str(round(space*SCALE*75)))
    return obj

def kicker(i,x,y):
    txt('篇名与页序', f'AFTER RAIN   /   0{i}', x,y,546,27,'Courier New',False,'left',3.7)

def row(i,label,y,mass,pct):
    swatch = clear_effects(slide.shapes.add_shape(MSO_SHAPE.OVAL,*[I(v*SCALE) for v in (511,y-22,45,45)]))
    swatch.fill.solid()
    swatch.fill.fore_color.rgb=rgb(COLORS[i])
    swatch.line.fill.background()
    swatch.name='图例 · '+label
    txt('项目'+str(i),label,574,y-24,189,36,space=1.2)
    txt('吨数'+str(i),f'{mass} 吨',751,y-29,108,39,align='right')
    txt('百分比'+str(i),f'{pct}%',870,y-31,125,43,LAT,False,'right')
    if i!=2:
        mark=clear_effects(add_command_path(slide, [('M',510*SCALE,(y+54)*SCALE),('L',994*SCALE,(y+54)*SCALE)]))
        mark.fill.background()
        mark.line.color.rgb=rgb('97AA88')
        mark.line.width=Pt(.85)
        mark.name='分隔线'

new(1, '青屿屋顶花园是虚构的演示项目。这套提案只讨论一次模拟降雨、一个雨停时点和一个小范围试验，不把模型数字包装成实测业绩。')
kicker(1,81,120)
txt('封面标题上','城市雨落',73,196,605,145,bold=True)
txt('封面标题下','之后',71,356,461,155,bold=True)
txt('封面问题','一座屋顶能留下多少雨水？',80,578,548,43,space=1.6)
txt('提案名称','青屿屋顶花园   /   试验提案',74,809,541,24,space=4.3)

masses=[15,3,12]
total=1000*30/1000
assert sum(masses)==total
assert sum(masses[:2])==18
new(2, '虚构单场降雨，假设均匀降水、忽略蒸发和其他进出水，水密度按每立方米一吨近似。1,000 平方米乘 0.03 米为 30 立方米。雨停时种植层和蓄水层新增的水量之和，除以这场雨落在屋顶上的总量，就是此处的暂存比例。这不是长期节水率或排水峰值削减率。只看蓄水层接住多少水，不能证明容量是否足够。')
kicker(2,81,60)
txt('主判断','30 吨雨水，留下 18 吨',79,133,950,86.5,bold=True)
txt('降雨假设','屋顶面积 1,000 m²   ×   降雨 30 毫米',80,255,931,35,space=3.1)
chart=composition(slide, tuple(I(v*SCALE) for v in (69,323,413,413)), ['种植层','蓄水层','排出屋顶'], masses, name='雨停时的水量分配（吨）', inks=COLORS, paper='EEF2E2', hole=65, gap=0)
txt('暂存占比','60%',140,447,272,96,LAT,True,'center')
txt('指标定义','暂存比例',138,557,277,33,align='center',space=2)
for i,(v,n) in enumerate(zip(masses,['种植层','蓄水层','排出屋顶'])):
    row(i,n,410+107*i,v,round(v/total*100))
txt('下一步','蓄水层只接住了 3 吨，下一步先查剩余容量。',83,755,984,42,space=2.6)
txt('数据性质','模拟单场降雨   /   以雨停时为准',79,854,866,22,space=4.3)

new(3, '推荐先批 100 平方米的试验区。均匀降雨 30 毫米，对应 100 × 0.03 = 3 立方米，约 3 吨。这是降雨输入，不是承诺能留住 3 吨。雨前核对空余容量，雨停核算去向，次日核查可用容量恢复程度。实际设计和施工另需专业评估。')
kicker(3,82,60)
txt('行动判断','先试一块屋顶',79,138,592,90,bold=True)
txt('面积数值','100',74,236,349,181,LAT,True)
txt('面积单位','m²',374,300,163,95,LAT,True)
txt('试验区雨量','同样下 30 毫米雨，试验区接到 3 吨水。',82,431,615,31.5,space=2.1)
for i,(when,what) in enumerate([('雨前','记录蓄水层的空余容量'),('雨停','核算排水量与暂存比例'),('次日','复查可用容量是否恢复')]):
    txt('时点'+str(i),when,83,541+75*i,96,31.5,space=1.2)
    txt('核查'+str(i),what,187,541+75*i,428,31.5,space=2.75)
txt('性质说明','试验建议   /   造景示意',81,841,542,22,space=4.2)
D.save(str(HERE / 'after-rain.pptx'))
