from pathlib import Path
from math import sin,cos,pi
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE,MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR,PP_ALIGN
from pptx.enum.chart import XL_CHART_TYPE,XL_TICK_MARK,XL_LABEL_POSITION
from pptx.chart.data import CategoryChartData
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn
from PIL import Image
import json,sys,shutil

G=Path(__file__).parent; O=G/'decks';O.mkdir(exist_ok=True)
W=1200;H=675
def u(n):return round(Inches(13.333333)*n/W)
def rgb(x):return RGBColor.from_string(x)
def pnew():
 p=Presentation();p.slide_width=u(W);p.slide_height=u(H);p.core_properties.author='Jee吉吉';return p
def add(p,notes=''):
 s=p.slides.add_slide(p.slide_layouts[6]);s.notes_slide.notes_text_frame.text=notes;return s
def base(o,name):
 o.name=name
 for e in o._element.xpath('./p:style'):e.getparent().remove(e)
 return o
def rect(s,x,y,w,h,c,edge=None,mix=None,a=0,name=''):
 o=base(s.shapes.add_shape(MSO_SHAPE.RECTANGLE,*map(u,(x,y,w,h))),name or '平面色块')
 if not mix:o.fill.solid();o.fill.fore_color.rgb=rgb(c)
 else:
  o.fill.gradient();o.fill.gradient_stops[0].color.rgb=rgb(c);o.fill.gradient_stops[1].color.rgb=rgb(mix);o.fill.gradient_angle=a
 if not edge:o.line.fill.background()
 else:o.line.color.rgb=rgb(edge);o.line.width=Pt(.65)
 return o
def back(s,c):s.background.fill.solid();s.background.fill.fore_color.rgb=rgb(c)
def ln(s,x,y,X,Y,c,width=.8,name='原生引导线'):
 o=base(s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,*map(u,(x,y,X,Y))),name);o.line.width=Pt(width);o.line.color.rgb=rgb(c);return o
def poly(s,pts,c,edge=None,name='原生面'):
 f=s.shapes.build_freeform(*map(u,pts[0]));f.add_line_segments([tuple(map(u,q)) for q in pts[1:]],close=True)
 o=base(f.convert_to_shape(),name);o.fill.solid();o.fill.fore_color.rgb=rgb(c)
 if edge:o.line.color.rgb=rgb(edge);o.line.width=Pt(.8)
 else:o.line.fill.background()
 return o
def oval(s,x,y,w,h,c,edge=None,name='原生圆'):
 o=base(s.shapes.add_shape(MSO_SHAPE.OVAL,*map(u,(x,y,w,h))),name);o.fill.solid();o.fill.fore_color.rgb=rgb(c)
 if not edge:o.line.fill.background()
 else:o.line.color.rgb=rgb(edge);o.line.width=Pt(1)
 return o
def txt(s,text,x,y,w,h,size,c='132335',font='Microsoft YaHei',bold=False,align='left',it=False):
 o=base(s.shapes.add_textbox(*map(u,(x,y,w,h))),text.replace('\n',' ')[:55]);tf=o.text_frame
 tf.word_wrap=False;tf.vertical_anchor=MSO_ANCHOR.MIDDLE;tf.margin_top=tf.margin_bottom=tf.margin_left=tf.margin_right=0
 for i,row in enumerate(text.split('\n')):
  p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.space_after=p.space_before=Pt(0);p.alignment={'left':PP_ALIGN.LEFT,'center':PP_ALIGN.CENTER,'right':PP_ALIGN.RIGHT}[align]
  r=p.add_run();r.text=row;r.font.color.rgb=rgb(c);r.font.name=font;r.font.size=Pt(size);r.font.bold=bold;r.font.italic=it
  f=OxmlElement('a:ea');f.set('typeface',font);r._r.get_or_add_rPr().append(f)
 return o
def pic(s,path,x,y,w,h,name):
 # Store the full original image in PowerPoint; crop is a native editing property.
 with Image.open(path) as im:iw,ih=im.size
 a=base(s.shapes.add_picture(str(path),*map(u,(x,y,w,h))),name)
 sr=iw/ih;dr=w/h
 if sr>dr:a.crop_left=a.crop_right=(1-dr/sr)/2
 else:a.crop_top=a.crop_bottom=(1-sr/dr)/2
 return a
def chart(s,x,y,w,h,cats,ser,kind='line',vmax=None,vint=None,unit='0',ink='486078',grid='DEE7EE'):
 d=CategoryChartData();d.categories=cats
 for n,v,c in ser:d.add_series(n,v)
 typ={'line':XL_CHART_TYPE.LINE_MARKERS,'bar':XL_CHART_TYPE.COLUMN_CLUSTERED,'stack':XL_CHART_TYPE.COLUMN_STACKED}[kind]
 ch=base(s.shapes.add_chart(typ,*map(u,(x,y,w,h)),d),'原生图表 · 工作簿').chart
 ch.has_title=False;ch.has_legend=False
 for i,(n,v,c) in enumerate(ser):
  a=ch.series[i]
  if kind=='line':
   a.format.line.color.rgb=rgb(c);a.format.line.width=Pt(2.6);a.marker.size=5;a.marker.format.fill.solid();a.marker.format.fill.fore_color.rgb=rgb(c);a.marker.format.line.color.rgb=rgb(c)
  else:
   a.format.fill.solid();a.format.fill.fore_color.rgb=rgb(c);a.format.line.fill.background()
 for ax in (ch.category_axis,ch.value_axis):
  ax.tick_labels.font.size=Pt(11);ax.tick_labels.font.name='Arial';ax.tick_labels.font.color.rgb=rgb(ink)
  ax.major_tick_mark=ax.minor_tick_mark=XL_TICK_MARK.NONE;ax.format.line.color.rgb=rgb(grid)
 ch.value_axis.has_major_gridlines=True;ch.value_axis.major_gridlines.format.line.color.rgb=rgb(grid);ch.value_axis.minimum_scale=0
 if vmax:ch.value_axis.maximum_scale=vmax
 if vint:ch.value_axis.major_unit=vint
 ch.value_axis.tick_labels.number_format=unit
 return ch
def legend(s,xy,entries,col='263E48'):
 x,y=xy
 for n,c in entries:
  ln(s,x,y+11,x+21,y+11,c,3.0);txt(s,n,x+29,y,124,23,11,col);x+=151
def nums(s,items,positions,y,accent,c='183C44'):
 for (n,l),(x,w) in zip(items,positions):
  ln(s,x,y,x+w,y,'B9CBCA',.75)
  txt(s,n,x,y+10,w,74,48,accent,'Arial',True)
  txt(s,l,x,y+86,w,29,12,c,bold=True)
def spline(s,pts,c,w=1):
 for (a,b) in zip(pts,pts[1:]):ln(s,*a,*b,c,w)
def rule_note(s,n,title,sub,foot):
 back(s,'F8FAFC');rect(s,0,0,1200,73,'142951');rect(s,42,19,57,35,'24538A')
 txt(s,n,42,19,57,35,16,'FFFFFF','Arial',True,'center');txt(s,title,114,13,795,49,25,'FFFFFF',bold=True);txt(s,'纸基材料研究   /   PAPER LAB',868,23,288,31,11,'D2DEE9',align='right')
 txt(s,sub,45,100,1106,28,16,'243B55',bold=True);ln(s,45,142,1154,142,'AEBECE')
 rect(s,45,606,1110,37,'E7EEF9');rect(s,45,606,5,37,'23568E');txt(s,foot,60,606,1075,37,14,'14365D',bold=True)
def box_top(s,x,y,w,title):
 rect(s,x,y,w,29,'1A3764');txt(s,title,x+10,y,w-20,29,13.7,'FFFFFF',bold=True)

# 科研汇报：阶段标题 + 原生试验示意 + 可复核模拟工作簿。
p=pnew(); n='原创教学演示；全部读数为合成数据，用于演示图表或布局，非实测论文结论。'
s=add(p,n)
back(s,'F3F6FB');rect(s,764,0,436,675,'102B50',mix='204B7D',a=22)
rect(s,51,67,48,5,'2C5993');txt(s,'纸基材料研究  /  01',51,82,580,30,12,'345B86',bold=True)
txt(s,'纸材如何\n把水带上去',50,148,696,204,64,'132D50',bold=True);txt(s,'同厚度、不同孔隙结构的毛细吸液试验',58,399,646,47,20,'39526A')
txt(s,'CAPILLARY RISE',58,544,603,47,28,'6689B1','Georgia',it=True)
for i in range(9):
 x=829+i*31;ln(s,x,240,x,473,'395F89',.7)
for j in range(8):ln(s,813,241+j*32,1104,241+j*32,'355C85',.65)
for k,(prime,c) in enumerate([(1.0,'94C7EB'),(.71,'71A4CD'),(.38,'E5A584')]):
 q=[(827+j*11,461-(17+178*(1.0-(1-j/24)**2))*prime) for j in range(25)]
 spline(s,q,c,2.2);oval(s,q[-1][0]-4,q[-1][1]-4,8,8,c)
txt(s,'0–60 秒吸液高度',825,506,264,35,15,'DCEEF9',bold=True)
txt(s,'JEE吉吉  /  教学演示・模拟数据',57,617,665,27,10,'536E86')
s=add(p,n);rule_note(s,'01','研究问题与实验设计','比较三种纸的吸液速度，控制裁样尺寸、介质和取像间隔。','同批裁样，取像间隔一致；每类 12 条试样。')
x0=46
for x,w,tt in [(46,355,'A  试验装置'),(414,360,'B  三类孔隙结构'),(786,369,'C  采集顺序')]:box_top(s,x,164,w,tt)
rect(s,105,398,229,138,'DDECF5','769EBE');rect(s,107,458,225,76,'A8CCE4');rect(s,210,230,31,256,'EDF2F8','7D9FBD');rect(s,212,356,27,126,'6A9FC8')
for i in range(7):ln(s,248,270+i*27,263,270+i*27,'567A98')
ln(s,245,354,362,354,'2B5980');txt(s,'湿润前沿',277,320,111,25,12,'295478',bold=True)
txt(s,'相机与标尺同平面',105,552,228,31,12,'3C5D78',align='center')
for i,(tag,nm) in enumerate([('A','顺向纤维'),('B','交错纤维'),('C','压实纸面')]):
 y=215+i*120;oval(s,429,y+23,48,48,'E5EEF6','87AAC9')
 for k in range(7):
  ax=433+(k*7)%39;ay=y+29+(k*11)%34;ln(s,ax,ay,min(473,ax+13),min(y+66,ay+[3,10,15][i]),'759CB9',.85)
 txt(s,tag+'  '+nm,497,y+18,255,42,16,'213B55',bold=True);txt(s,['沿纹成束','方向更分散','孔隙间距更小'][i],501,y+58,236,34,12,'567490');ln(s,425,y+103,756,y+103,'DCE6ED')
for i,(head,sub) in enumerate([('裁样','同尺寸、量厚度'),('接触水面','固定浸入深度'),('逐帧读高','取 15、30、45、60 秒')]):
 yy=229+i*111;rect(s,795,yy,43,40,'224B7D');txt(s,str(i+1),795,yy,43,40,17,'FFFFFF','Arial',True,'center');txt(s,head,852,yy,281,36,17,'243E59',bold=True);txt(s,sub,852,yy+38,283,31,13,'52728B')
 if i<2:ln(s,817,yy+46,817,yy+98,'86A3BA',1)
s=add(p,n);rule_note(s,'02','吸液曲线与关键读数','三种纸在 15 秒后开始拉开差距，顺向纤维的湿润前沿到达最远。','60 秒：顺向纤维 27 mm，交错纤维 21 mm，压实纸面 13 mm。')
box_top(s,46,164,767,'A  湿润前沿高度  /  mm');box_top(s,827,164,328,'B  60 秒读数与差距')
chart(s,66,226,725,320,['0s','15s','30s','45s','60s'],[('顺向',[0,10,17,23,27],'285B91'),('交错',[0,8,14,18,21],'5697A5'),('压实',[0,5,9,11,13],'AB6B54')],vmax=30,vint=5)
legend(s,(81,203),[('顺向纤维','285B91'),('交错纤维','5697A5'),('压实纸面','AB6B54')])
txt(s,'27',856,231,270,91,71,'1B4E88','Arial',True)
txt(s,'顺向纤维  /  mm',860,331,260,35,15,'315776',bold=True)
ln(s,855,391,1117,391,'CAD8E6')
txt(s,'+14 mm',856,411,263,57,34,'9B5845','Arial',True)
txt(s,'相对压实纸面的差距',861,484,266,32,12,'476681')
s=add(p,n);rule_note(s,'03','结构对比与复测','搁置单次最值，按材料方向与样组记录偏差。','下一轮先交换取样方向，再增加独立批次；不把单次结果外推。')
box_top(s,46,164,559,'A  重复试验均值  /  mm');box_top(s,619,164,536,'B  复测决策')
chart(s,56,231,536,306,['A','B','C'],[('批次一',[27,21,13],'255785'),('批次二',[26,22,12],'7DABBF')],'bar',30,5)
legend(s,(73,204),[('批次一','255785'),('批次二','7DABBF')])
for i,(a,b) in enumerate([('换方向','旋转裁样 90°，用同一介质。'),('换批次','至少再取两批，记录厚度和湿度。'),('留原始图','每一帧保留试样编号和时间。')]):
 y=218+i*114;txt(s,f'0{i+1}',630,y,72,55,32,'4874A1','Georgia');txt(s,a,711,y,420,47,20,'1C395B',bold=True);txt(s,b,712,y+44,421,40,14,'456582');ln(s,632,y+97,1133,y+97,'D2DFE9')
p.save(O/'01-纸材吸液研究.pptx')

# 文艺编辑：以同一虚构车型的独立镜头为摄影素材，整页由原生排印和构图生成。
p=pnew()
hero=G/'media'/'aura-coast.png';profile=G/'media'/'aura-profile.png'
n='原创编辑式创意练习。AURA 是虚构车型，独立摄影风格素材来自本项目公开 AURA 示例；排版、文字、线、引导与色彩均由 PowerPoint 原生编辑对象组成。'
s=add(p,n)
back(s,'122233');pic(s,hero,368,0,832,675,'海岸主视觉，可换图');poly(s,[(0,0),(560,0),(409,675),(0,675)],'101D2E',name='品牌斜切：原生')
rect(s,56,60,48,5,'D39F76');txt(s,'AURA / DESIGN STUDY',57,79,398,35,13,'B7CAD0','Arial',True)
txt(s,'雾岸',48,151,367,152,98,'F2E5D6','SimSun',True);txt(s,'试车',48,285,361,137,92,'F2E5D6','SimSun',True)
txt(s,'从黎明看见线条',58,462,352,42,19,'E5BEA2','SimSun')
ln(s,58,549,296,549,'52747D');txt(s,'JEE吉吉  /  视觉作品 02',58,568,360,41,13,'AAC1C6')
s=add(p,n)
back(s,'E9E6DC');pic(s,profile,0,114,1200,438,'侧身摄影图：保留原始裁切可改')
txt(s,'让光画出侧影',46,24,887,77,47,'183139','SimSun',True)
txt(s,'AURA  /  FORM',956,44,195,30,13,'533E37','Georgia',True,'right')
for (t,y,xx) in [('顶线',225,666),('腰线',336,727),('轮拱',427,882)]:
 ln(s,xx+62,y,xx+159,y-19,'EBD8B4',1.2);oval(s,xx+58,y-3,7,7,'E8BC91')
 txt(s,t,xx+166,y-39,115,27,12,'302C22','SimSun',True)
for i,(head,sub) in enumerate([('顶线','慢落，不切断后窗。'),('腰线','用一束反光跑完整个侧面。'),('轮拱','用深色边缘收住厚重感。')]):
 x=53+i*392
 ln(s,x,578,x+328,578,'8E9084');txt(s,head,x,579,111,40,16,'203E44','SimSun',True);txt(s,sub,x+77,583,266,33,12,'41534B','SimSun')
s=add(p,n)
back(s,'19292D');rect(s,0,94,1200,142,'B1B19A',mix='D7C3A5',a=0);txt(s,'SURFACE & LIGHT',247,96,911,137,71,'24312D','Bodoni MT',True,'right')
# Two actual separate photographs stand as independent editing surfaces.
pic(s,hero,44,246,545,327,'暖色主图');pic(s,profile,611,246,545,327,'冷色主图')
txt(s,'冷色描边，暖光收尾',46,29,930,56,36,'E9D8C3','SimSun',True)
txt(s,'01  ／ 海岸黎明',45,590,432,42,16,'E8D6C2','SimSun',True);txt(s,'02  ／ 日间侧影',612,590,435,42,16,'E8D6C2','SimSun',True)
ln(s,45,579,589,579,'849E96');ln(s,612,579,1155,579,'849E96')
s=add(p,n)
back(s,'E8E2D5');pic(s,hero,585,0,615,675,'品牌主视觉独立图片')
rect(s,54,68,52,5,'977254');txt(s,'AURA / CAMPAIGN SYSTEM',54,85,526,29,13,'8A6954','Arial',True)
txt(s,'一个轮廓，\n三种距离',49,135,515,153,55,'202B27','SimSun',True)
for i,(head,desc) in enumerate([('远看','海岸大景，先认出轮廓。'),('走近','同一条腰线，引向车身细节。'),('停下','保留材质与反光，说明为什么。')]):
 y=320+i*84;ln(s,50,y,545,y,'AF9C87');txt(s,head,52,y+6,100,43,18,'544437','SimSun',True);txt(s,desc,171,y+7,366,40,14,'415049','SimSun')
txt(s,'JEE吉吉 / AURA 设计研究',55,610,477,36,11,'756453')
p.save(O/'02-雾岸试车.pptx')

# 运营经营：连贯叙事，数据贡献、趋势、取舍全是原生文字图表。
p=pnew(); n='Jee吉吉原创演示；模拟某城晚班配送数据。延迟=超过承诺送达时间的订单；结构与差值为合成。'
def ophead(s,num,title,k='LATE SHIFT / 运营复盘'):
 back(s,'F2F1E9');txt(s,k,46,27,968,30,12,'5B6C64',bold=True);txt(s,num,1024,27,129,30,12,'576F68','Arial',True,'right')
 txt(s,title,45,68,1110,90,47,'183A39','Microsoft YaHei',True);ln(s,47,159,1152,159,'B4C1B5')
def opfoot(s,a):
 ln(s,47,607,1152,607,'B4C1B5');txt(s,a,47,613,1080,31,13,'425D50')
s=add(p,n);back(s,'173D3A');rect(s,0,0,1200,675,'142F2D',mix='25524F',a=0)
txt(s,'LATE SHIFT   /   01',51,49,606,35,15,'B6D6BF','Arial',True)
txt(s,'晚高峰，\n先把人往哪调？',48,121,670,225,69,'F4F2E6',bold=True)
txt(s,'订单迟到复盘 · 支援排班提案',56,393,570,45,20,'C3D9CA')
for j in range(6):
 p0=[(700+k*21,410+j*27-95*sin(k/21*pi)*(.55+j*.11)) for k in range(21)]
 spline(s,p0,'789B89' if j != 2 else 'E6AA86',1 if j !=2 else 2.9)
 x,y=p0[11];oval(s,x-4,y-4,8,8,'D6A17D' if j==2 else '87AC98')
txt(s,'JEE吉吉  /  晚班经营模拟案例',56,609,685,33,13,'C4D4C7')
s=add(p,n);ophead(s,'02 / 04','延迟集中在东线')
txt(s,'本周 178 单延迟，东线贡献 84 单。',47,186,1088,42,24,'3B564C',bold=True)
bars=chart(s,65,260,753,292,['东线','北线','西线','南线'],[('延迟订单',[84,43,29,22],'3D726A')],'bar',100,20,ink='4F6560',grid='D0DCD2')
for i,v in enumerate(['A65846','70968A','8FACA0','ADC0B2']):
 bars.series[0].points[i].format.fill.solid();bars.series[0].points[i].format.fill.fore_color.rgb=rgb(v)
ln(s,853,241,853,565,'B4C5BC')
txt(s,'47%',878,279,269,117,81,'B35843','Arial',True)
txt(s,'东线占全部延迟订单',885,416,267,48,15,'31574E',bold=True)
txt(s,'指标只看逾时订单，不混绝对单量。',885,481,266,52,11.1,'45665A')
opfoot(s,'先定区域，再查高峰时段；数据口径为模拟演示。')
s=add(p,n);ophead(s,'03 / 04','18:30 后，超时开始堆积')
legend(s,(53,206),[('东线','A85743'),('其他线路','3A786C')],col='334E40')
chart(s,57,253,760,315,['17:30','18:00','18:30','19:00','19:30','20:00'],[('东线',[3,7,19,29,20,6],'A85743'),('其他线路',[9,13,16,24,21,11],'3A786C')],vmax=30,vint=5,ink='4D655A',grid='D0DCD2')
ln(s,849,241,849,565,'B4C5BC');txt(s,'68',873,278,275,106,75,'B35843','Arial',True)
txt(s,'单东线延迟发生在',883,396,260,34,16,'35594F',bold=True);txt(s,'18:30–19:30',883,445,259,51,29,'20443D','Arial',True)
opfoot(s,'按发生时间看延迟单量：支援提前于首个明显抬升点。')
s=add(p,n);ophead(s,'04 / 04','试一周，只动最拥堵的 75 分钟')
for i,(label,description) in enumerate([('18:15 到位','若南线积压不超过 4 单，调两名机动岗去东线。'),('19:30 收手','东线积压超过 10 单才延长，否则撤回。'),('一周后验效','东线迟到单降 20%，南线迟到单和总工时不增。')]):
 y=216+i*117
 num=['01','02','03'][i]
 txt(s,num,49,y,86,73,49,'A86650','Georgia')
 ln(s,159,y+18,132,y+18,'78978B'); oval(s,153,y+14,8,8,'9A6D52')
 txt(s,label,181,y,405,70,24,'274B42',bold=True)
 txt(s,description,506,y,640,70,16,'335B51')
 ln(s,165,y+92,1148,y+92,'C6D0C7')
opfoot(s,'复盘入口：人数、到位时刻、积压单数和总工时都留实数。')
p.save(O/'03-晚班经营复盘.pptx')
for f in sorted(O.glob('*.pptx')):
 p=Presentation(f)
 print(f.name,[(len(s.shapes),sum(a.has_chart for a in s.shapes),sum(a.shape_type==13 for a in s.shapes)) for s in p.slides])
