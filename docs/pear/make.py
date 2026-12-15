"""Make an editable three-slide stop-motion lesson from its three text-free plates."""
from pathlib import Path
import sys
from pptx import Presentation
from pptx.util import Pt
from pptx.enum.text import MSO_AUTO_SIZE
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'scripts'))
from native_pptx import add_text, add_command_path, clear_effects, I, rgb
from pptx.oxml.xmlchemy import OxmlElement

D = Presentation()
D.slide_width = I(1280)
D.slide_height = I(720)
D.core_properties.author = 'Jee PPT'
D.core_properties.last_modified_by = 'Jee PPT'
D.core_properties.title = '让一只梨自己走 · 定格动画第一课'
D.core_properties.subject = '原创定格课演示。画面为生成图像，非实地拍摄。'
INK = 'FFF6D7'
SUN = 'FFDA11'
SER = 'Microsoft YaHei'
SCALE = 1280 / 1672

def new(idx, note):
    global slide
    slide = D.slides.add_slide(D.slide_layouts[6])
    slide._element.cSld.set('name', f'page-{idx:02}')
    plate = slide.shapes.add_picture(str(HERE / f'plate-{idx}.png'), 0, 0, D.slide_width, D.slide_height)
    plate.name = f'无字底板 {idx:02} · 可替换'
    slide.notes_slide.notes_text_frame.text = note

def txt(name, text, x, y, width, size, font=SER, bold=True, align='left', space=0, color=INK, stroke=0):
    obj = add_text(slide, dict(id=name, text=text, x=x*SCALE, y=y*SCALE, w=width*SCALE,
      h=size*1.42*SCALE, size=size*SCALE, color='#'+color, font=font, align=align,
      bold=bold, italic=False, single_line=True))
    obj.name = name
    obj.text_frame.auto_size = MSO_AUTO_SIZE.NONE
    for p in obj.text_frame.paragraphs:
        for run in p.runs:
            run._r.get_or_add_rPr().set('spc', str(round(space*SCALE*75)))
            if stroke:
                line=OxmlElement('a:ln')
                line.set('w',str(int(Pt(stroke))))
                solid=OxmlElement('a:solidFill')
                ink=OxmlElement('a:srgbClr')
                ink.set('val',color)
                solid.append(ink)
                line.append(solid)
                run._r.get_or_add_rPr().insert(0,line)
    return obj


def mark(i,x,y,size):
    txt('课程与页序',f'STOP MOTION  /  0{i}',x,y,650,size,'Consolas',True,space=1.3,color=SUN)


def rule(x1,y1,x2,y2,w):
    ln=clear_effects(add_command_path(slide,[('M',x1*SCALE,y1*SCALE),('L',x2*SCALE,y2*SCALE)]))
    ln.fill.background()
    ln.line.color.rgb=rgb(INK)
    ln.line.width=Pt(w)
    ln.name='可编辑分隔线'


new(1,'把画面停在这里，问大家：不拍视频，怎么让这只梨走起来？指一下梨前面的黄色胶带。下张图里它会告诉我们，究竟是梨在动，还是镜头在动。')
mark(1,89,106,42)
txt('上行','让一只梨',84,184,900,194,stroke=3.15)
txt('下行','自己走',76,384,771,210,stroke=3.25)
txt('课名','定格动画第一课',89,623,742,59,bold=False,space=4.2,color='FFFFFF')

new(2,'从左到右看三次曝光。先把相机固定，贴一段胶带做参照。每次只挪动一点，手退出画面后再拍。鞋子从胶带右边挪到上方，再跨到胶带左边。把静止的画面按顺序播放，就有了走路的感觉。这里展示三个关键姿势，连续拍摄时还可以插入中间姿势。')
mark(2,56,29,34)
txt('动作','挪一点，拍一张。',51,84,1400,133,stroke=2.35)
for x in [566,1106]:
    rule(x,271,x,792,2.6)
for i,pose in enumerate(['站好','抬脚','落脚']):
    txt(f'动作 {i+1}',f'0{i+1}  {pose}',29+538*i,807,535,56,align='center',space=2,color='FFFFFF')

new(3,'假设拍了 12 张照片，每张只显示一帧，按恒定帧率播放一次。先遮住下面两行，让大家猜时长。每秒播 6 张，12 除以 6 是 2 秒；每秒播 12 张，只剩 1 秒。想让这只梨走得更慢，除了调低帧率，还可以在相同帧率下多拍一些中间姿势。')
mark(3,925,81,38)
txt('问题前半','12 张照片，',916,155,731,124,stroke=2.5)
txt('问题后半','能放几秒？',915,304,746,127,stroke=2.5)
for i,fps in enumerate([6,12]):
    txt(f'速度 {i+1}',f'每秒 {fps} 张',923,522+150*i,476,70,space=1,color=SUN)
    txt(f'时长 {i+1}',f'{12//fps} 秒',1380,522+150*i,201,70,align='right',color=SUN)
rule(926,646,1581,646,3.4)
D.save(str(HERE / 'pear.pptx'))