"""Box Office  /  A theatre programming brief built from original native objects.
The figures describe two fictional runs. Run inside an installed public Jee PPT checkout.
"""
from pathlib import Path
import sys
from math import sin, cos, radians
from pptx import Presentation
from pptx.util import Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_AUTO_SIZE, MSO_ANCHOR, PP_ALIGN
from pptx.enum.chart import XL_CHART_TYPE, XL_MARKER_STYLE, XL_TICK_MARK, XL_TICK_LABEL_POSITION
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.chart.data import CategoryChartData
from pptx.oxml.xmlchemy import OxmlElement

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent.parent/'scripts'))
from native_pptx import add_text,add_command_path,clear_effects,I,rgb

P=Presentation()
P.slide_width=I(1280)
P.slide_height=I(720)
P.core_properties.author=P.core_properties.last_modified_by='Jee PPT'
P.core_properties.title='多卖了票，为什么少赚？'
P.core_properties.subject='虚构剧场 · 两轮各十场 · 经营决策演示'
ink='2E0A1D'; red='8A1238'; deep='530E2B'; pink='EF6A8D'; rose='FEB4BE'
milk='FFF8E7'; cream='F5EAD2'; bronze='B7927C'; faint='DDCFBB'; muted='704A48'; beige='F1DEC7'
sans='Microsoft YaHei'; serif='STZhongsong'; mono='Consolas'; lat='Times New Roman'
def slide(bg,speaker):
 global S,n,back
 S=P.slides.add_slide(P.slide_layouts[6]);n=len(P.slides);back=bg
 S._element.cSld.set('name',f'page-{n:02}')
 S.background.fill.solid();S.background.fill.fore_color.rgb=rgb(bg);S.notes_slide.notes_text_frame.text=speaker
def txt(x,y,w,body,z=20,c=ink,f=sans,b=False,a='left',it=False):
 obj=add_text(S,dict(id=str(body)[:39],x=x,y=y,w=w,h=z*1.42,text=str(body),size=z,color='#'+c,font=f,align=a,bold=b,italic=it,single_line=True))
 obj.text_frame.auto_size=MSO_AUTO_SIZE.NONE
 return obj
def path(pts,fill,stroke=None,sw=0.8,name='路径',close=True):
 cmds=[('M',*pts[0])]+[('L',*v) for v in pts[1:]]+([('Z',)] if close else [])
 sh=clear_effects(add_command_path(S,cmds));sh.name=name
 if fill:sh.fill.solid();sh.fill.fore_color.rgb=rgb(fill)
 else:sh.fill.background()
 if stroke:sh.line.color.rgb=rgb(stroke);sh.line.width=Pt(sw*.75)
 else:sh.line.fill.background()
 return sh
def line(x,y,u,v,c=ink,w=1):return path([(x,y),(u,v)],None,c,w,'引线',False)
def rec(x,y,w,h,c):
 return path([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c,name='色面')
def circ(x,y,r,c):
 sh=clear_effects(S.shapes.add_shape(MSO_SHAPE.OVAL,I(x-r),I(y-r),I(2*r),I(2*r)));sh.fill.solid();sh.fill.fore_color.rgb=rgb(c);sh.line.fill.background();return sh

def stamp(x,y,fg,bg,f=1):
 for j,h in enumerate([9,14,18,10,8,18,14,9]):
  rec(x+j*5*f,y+(18-h)*f,3*f,h*f,fg)


def head(label,title,sub):
 stamp(52,24,red,back)
 txt(108,22,498,'栖幕剧场    /    '+label,16,red,sans,True)
 txt(855,20,372,'BOX OFFICE    /    0'+str(n)+'   OF   04',17,red,mono,a='right')
 line(52,60,1228,60,red,1)
 txt(49,73,1194,title,46,ink,serif,True)
 txt(52,146,1165,sub,19,muted)


def foot(note):
 line(52,645,1228,645,bronze,.8)
 txt(52,663,1060,note,15.2,muted)
 txt(1060,660,168,'模拟经营数据',15,red,sans,True,'right')


def ticket(x,y,w,h,fill,invert,cut=12):
 rec(x,y,w,h,fill)
 for dy in (cut, h-cut):
  for dx in (0,w): circ(x+dx,y+dy,cut,invert)
 for t in range(1,22):
  for dx in (0,w):circ(x+dx,y+2*cut+t*(h-4*cut)/22,3,invert)


def velvet():
 # Radial stage folds, each a separate PowerPoint path.
 for i in range(19):
  xr=1280-i*33
  xl=xr-33
  a,b=1164-i*7.55,1164-(i+1)*7.55
  path([(xl,0),(xr,0),(a,422),(b,422)],['84133B','AB1645','C8224B','670827'][i%4],name='幕布褶面')
  path([(xr,0),(a,422),(a+4,422)],deep,name='幕布细褶')
  path([(a,422),(b,422),(xl+156,720),(xr+156,720)],['690B2F','94113B','BC1C43','4F0826'][i%4],name='幕布下摆')
 # Staggered flat ticket with bottom admission stub and perforations.
 x,y,w,h=752,68,422,581
 ticket(x,y,w,h,milk,deep,14)
 txt(x+29,y+21,240,'栖 幕   /   剧 场',20,red,serif,True)
 txt(x+262,y+21,132,'ADMIT  1',19,red,mono,a='right')
 line(x+26,y+69,x+w-26,y+69,red)
 txt(x+20,y+100,w-40,'本轮售出',23,red,sans,True,'center')
 txt(x+5,y+113,w-10,'800',165,red,lat,True,'center')
 txt(x+20,y+320,w-40,'座 位     /     1,000 席',20,red,sans,True,'center')
 for j in range(30):
  line(x+15+j*13.35,y+394,x+21+j*13.35,y+394,red,1)
 for xx in [x,x+w]:circ(xx,y+394,13,deep)
 txt(x+28,y+420,290,'上轮  600 张',23,red,sans,True)
 txt(x+253,y+419,143,'+33.3%',25,red,mono,True,'right')
 for j in range(87):
  rec(x+31+4.13*j,y+493,[.87,2.4,1.6,3.1,2,1.4,3.1][j%7],49 if j%7 else 55,red)


def calc(full,student):
 q=full+student
 gross=full*120+student*60
 return (q,full,student,gross,20*q,40000,gross-20*q-40000)


old,now=calc(480,120),calc(320,480)
assert old==(600,480,120,64800,12000,40000,12800)
assert now==(800,320,480,67200,16000,40000,11200)
assert sum([12800,200*(108-20),-(640-320)*60])==11200

slide(deep,'这是虚构的剧场经营例会。两轮各十场，每场可售一百席，票款按实际售出票数计算。只看售票量会选错答案：多卖了两百张，票房也涨了，但扣除本案约定的两类成本后，演出结余反而少了一千六百元。这里的结余不等于公司净利润。')
velvet()
stamp(60,54,rose,deep,1.18)
txt(133,54,484,'栖幕剧场     /     经营例会',18,milk,sans,True)
txt(54,163,605,'多卖了票，',83,milk,serif,True)
txt(54,277,650,'为什么少赚？',83,milk,serif,True)
line(61,454,585,454,rose,1)
txt(60,483,550,'票房多了 2,400 元。',30,milk,serif)
txt(60,532,552,'演出结余却少了 1,600 元。',30,rose,serif,True)
txt(60,647,527,'两轮各十场     /     虚构剧场与模拟账目',16,milk)
def grid(cx,cy,label,full,student):
    # The curved rows are synthetic count marks, never records of actual seat assignments.
    txt(cx-154,cy-12,313,label,21,ink,sans,True,'center')
    for row,count in enumerate([12,16,20,24,28]):
        r=77+row*23.5
        for j in range(count):
            a=radians(-64+128*j/(count-1))
            k=sum([12,16,20,24,28][:row])+j
            color=red if k<full else pink if k<full+student else faint
            ox=cx+sin(a)*r
            oy=cy+29+cos(a)*r
            sh=clear_effects(S.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,I(ox-4.85),I(oy-7),I(9.7),I(14)))
            sh.fill.solid()
            sh.fill.fore_color.rgb=rgb(color)
            sh.line.fill.background()
            sh.rotation=(-a*180/3.14159265)%360
            sh.name='10 席 · '+('全价票' if color==red else '学生票' if color==pink else '空座')
    txt(cx-167,cy+220,334,f'{(full+student)*10} 张   /   上座率 {full+student}%',20,ink,sans,True,'center')
    txt(cx-170,cy+256,340,f'全价 {full*10}     学生 {student*10}     空座 {(100-full-student)*10}',16.5,muted,sans,False,'center')


def table():
    rows=[
      ('两轮账目','上轮','本轮','变化'),
      ('全价票 · 张','480','320','−160'),
      ('学生票 · 张','120','480','+360'),
      ('售票量 · 张','600','800','+200'),
      ('均票价 · 元','108','84','−24'),
      ('票房 · 元','64,800','67,200','+2,400'),
      ('变动成本','12,000','16,000','+4,000'),
      ('固定成本','40,000','40,000','0'),
      ('演出结余','12,800','11,200','−1,600')]
    frame=S.shapes.add_table(len(rows),4,I(756),I(206),I(472),I(378))
    frame.name='经营对照表 · 货币单位元'
    t=frame.table
    t.first_row=False;t.horz_banding=False;t.vert_banding=False
    for c,w in enumerate([143,110,110,109]):t.columns[c].width=I(w)
    for r,row in enumerate(rows):
        t.rows[r].height=I(44.9)
        for c,value in enumerate(row):
            cell=t.cell(r,c)
            cell.margin_left=cell.margin_right=I(9)
            cell.margin_top=cell.margin_bottom=0
            cell.vertical_anchor=MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb=rgb(deep if r==8 else beige if r in [0,3,5] else milk)
            cell.text=value
            p=cell.text_frame.paragraphs[0]
            p.alignment=PP_ALIGN.LEFT if c==0 else PP_ALIGN.RIGHT
            p.space_before=p.space_after=Pt(0)
            run=p.runs[0]
            run.font.name=sans if r==0 or c==0 else mono
            run.font.size=Pt(13 if c==0 or r==0 else 14.4)
            run.font.bold=r in (0,3,5,8)
            run.font.color.rgb=rgb(milk if r==8 else red if c==3 else ink)
            for edge in ('L','R','T','B'):
                el=OxmlElement('a:ln'+edge)
                el.set('w','0')
                el.append(OxmlElement('a:noFill'))
                cell._tc.get_or_add_tcPr().append(el)


slide(milk,'看两组座位标记，它们按票种排列，不是观众的真实坐席。一格代表十席。上座率从六成到八成，但全价票少了一百六十张，学生票多了三百六十张。均价由一百零八元降到八十四元。每人增加的变动成本仍为二十元。票房增量不够抵增量成本。')
head('票种与成本','上座率从 60% 到 80%，均票价却少了 24 元','全价票 120 元，学生票 60 元。两轮各有 1,000 席，票价不变，学生票占已售票的比例从 20% 升至 60%。')
for i,(c,lab) in enumerate([(red,'全价票'),(pink,'学生票'),(faint,'空座')]):
    rec(54+119*i,219,14,14,c)
    txt(77+119*i,213,88,lab,16.5,ink)
txt(444,213,275,'每格 10 席  /  按票种排列',16.5,muted,a='right')
grid(212,265,'上轮',48,12)
grid(565,265,'本轮',32,48)
line(52,568,724,568,bronze)
txt(53,582,670,'多售 200 张，票房增加 2,400 元，变动成本却增加了 4,000 元。',18.8,red,sans,True)
table()
foot('每售一张票发生 20 元变动成本。两轮固定成本均为 40,000 元。表中所有金额单位为元。')

slide(milk,'为了把两件事讲清楚，我们先锁定上轮票种比例，只改变售票张数，再套用本轮实际比例。多卖两百张，按上轮平均每张贡献八十八元，增加一万七千六百元。八百张按原比例会卖六百四十张全价票；实际只有三百二十张，差额使结余少一万九千二百元。这里是顺序分解，不代表三百二十个人真的从全价票换到了学生票。')
head('结余拆解','多卖 200 张带来的增量，被票种变化抵消了','先按上轮票种比例算多卖的贡献，再固定售票量看票种变化。两轮固定成本相同。')
txt(54,208,487,'演出结余变动　/　元',17,muted,sans,True)
levels=[(0,12800),(12800,30400),(11200,30400),(0,11200)]
xs=[54,249,444,639]
for i,(lo,hi) in enumerate(levels):
    x=xs[i]
    y=533-hi*.008
    rec(x,y,131,(hi-lo)*.008,[deep,red,pink,deep][i])
    txt(x-16,y-53,164,['12,800','+17,600','−19,200','11,200'][i],31,red if i in (1,2) else ink,mono,True,'center')
    if i<3:
        yy=533-[12800,30400,11200][i]*.008
        for j in range(7):line(x+131+j*9,yy,x+135+j*9,yy,muted,1)
    txt(x-10,553,150,['上轮结余','销量贡献','票种影响','本轮结余'][i],19,ink,sans,True,'center')
    txt(x-21,587,174,['600 张','原结构 × 800 张','实际结构 × 800 张','800 张'][i],15.5,muted,sans,False,'center')
line(53,533,770,533,muted,1.15)
line(808,210,808,612,bronze)
for i,(name,amount,l1,l2) in enumerate([
    ('销量贡献','+17,600','按上轮均价，每张贡献 108 − 20 = 88 元。','多卖 200 张，增加 200 × 88 元。'),
    ('票种影响','−19,200','按原结构应有全价票 640 张，实际 320 张。','相差 320 张，每张价差 60 元。')]):
    y=211+183*i
    txt(841,y,170,name,21,red,sans,True)
    txt(1032,y-8,193,amount,29,red,mono,True,'right')
    txt(840,y+49,410,l1,17.5,ink)
    txt(840,y+88,410,l2,17.5,ink)
    line(841,y+144,1226,y+144,bronze)
txt(841,564,375,'净变化   −1,600 元',29,ink,serif,True)
foot('分解顺序会影响两项贡献的归属，总差额不变。320 张是结构差额，不代表有 320 位观众改买了学生票。')
def cases():
    xs=list(range(0,41,5))
    dat=CategoryChartData()
    dat.categories=[str(i) for i in xs]
    dat.add_series('全价四成 / 学生六成',[11200+64*q for q in xs])
    dat.add_series('全部学生票',[11200+40*q for q in xs])
    dat.add_series('上轮结余',[12800]*len(xs))
    sh=S.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS,I(44),I(264),I(746),I(289),dat)
    sh.name='售票增量情景 · 单位元'
    chart=sh.chart
    chart.has_legend=False; chart.has_title=False
    chart.font.name=mono;chart.font.size=Pt(12)
    chart.font.color.rgb=rgb(ink)
    cv=chart.value_axis
    cv.minimum_scale=11000;cv.maximum_scale=14000;cv.major_unit=600
    cv.tick_labels.number_format='#,##0'
    cv.has_major_gridlines=True
    cv.major_gridlines.format.line.color.rgb=rgb(faint)
    cv.major_gridlines.format.line.width=Pt(.6)
    cv.has_minor_gridlines=False
    for axis in [cv,chart.category_axis]:
        axis.major_tick_mark=XL_TICK_MARK.NONE
        axis.minor_tick_mark=XL_TICK_MARK.NONE
        axis.format.line.fill.background()
        axis.tick_label_position=XL_TICK_LABEL_POSITION.LOW
    for ix,series in enumerate(chart.series):
        col=[red,pink,muted][ix]
        series.format.line.color.rgb=rgb(col)
        series.format.line.width=Pt(2.6 if ix<2 else 1.1)
        series.smooth=False
        if ix==2:
            series.format.line.dash_style=MSO_LINE_DASH_STYLE.DASH
            series.marker.style=XL_MARKER_STYLE.NONE
        else:
            series.marker.style=[XL_MARKER_STYLE.CIRCLE,XL_MARKER_STYLE.DIAMOND][ix]
            series.marker.size=6
            series.marker.format.fill.solid()
            series.marker.format.fill.fore_color.rgb=rgb(col)
            series.marker.format.line.color.rgb=rgb(col)


slide(milk,'这两条线不预测客流，只回答在给定结构下要多卖多少张，才能回到上轮结余。按本轮全价四成、学生六成的组合，多卖十张全价和十五张学生票，多出一千六百元。若全是学生票，要多卖四十张。两条路的前提都是没有挤掉原有售票、可用场次确有余座、没有新增固定开支。建议先在有余座的场次试放，复核实际净增和全价票变化。')
head('下轮排期','要补回 1,600 元，先看新增的是哪种票','不加场，固定成本不变。若按本轮比例，多卖 25 张即可回到上轮结余；若只多卖学生票，则需要 40 张。')
for j,(x,col,label) in enumerate([(55,red,'全价四成、学生六成'),(305,pink,'全部学生票'),(493,muted,'上轮结余 12,800 元')]):
    if j==2:
        for k in range(4):line(x+k*8,223,x+k*8+4,223,col,1.6)
    else:line(x,223,x+29,223,col,3.6)
    txt(x+37,210,217,label,17,ink,sans,True)
cases()
txt(51,243,140,'结余 / 元',14,muted)
txt(620,553,155,'净增票数 / 张',15,muted,sans,False,'right')
txt(53,583,728,'起点为本轮结余 11,200 元。每 5 张为一组，交点分别在第 25 张和第 40 张。',17,muted)
line(809,210,809,608,bronze)
for j,(lab,num,exp) in enumerate([('按本轮比例','25 张','全价 10 张 × 100 元 ＋ 学生 15 张 × 40 元'),('只增加学生票','40 张','学生 40 张 × 40 元')]):
    y=215+137*j
    txt(840,y,193,lab,21,ink,sans,True)
    txt(1028,y-13,194,num,36,red,serif,True,'right')
    txt(841,y+48,398,exp,17,muted)
    line(841,y+105,1224,y+105,bronze)
txt(840,488,380,'下一步   /   余座试销',23,red,serif,True)
txt(840,538,390,'只选仍有余座的场次。试销后复核净增张数，',17.2,ink)
txt(840,573,400,'若挤掉原有全价票，按实售结构重算。',17.2,ink)
foot('仅为情景测算，不预测新增需求。假设不发生替代、没有新增营销支出；加场或补贴须另算。')
assert calc(330,495)[-1]==calc(320,520)[-1]==12800
P.save(str(HERE/'stage.pptx'))