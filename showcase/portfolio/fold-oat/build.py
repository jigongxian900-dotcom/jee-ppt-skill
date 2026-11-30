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

G=Path(__file__).parent; O=G/'built';O.mkdir(exist_ok=True)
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


M=G/'fold-source'
p=pnew()
PUR='250B2D';PUR2='45152E';LIME='DAFE40';CREAM='F7EAD9';PAPER='EDE0C8';F='Microsoft YaHei';S='SimSun'
KV=M/'fold-kv.jpg';CUT=M/'fold-cut.jpg';SHELF=M/'fold-shelf.jpg'
note='Jee吉吉创作之虚构食品品牌设计提案。产品形态与触点为设计设定；摄影风格图像为 Fold/ZHEMAI 案例此前原创作品，不是实拍或已量产商品。整套排印、形状、框架、包装示意与流程均为 PowerPoint 可编辑。'
def heading(s,k,txt1,color=CREAM,sub=None):
 txt(s,k,55,30,1040,38,15,color,F,True)
 txt(s,txt1,50,77,1094,94,43,color,F,True)
 if sub:txt(s,sub,55,175,1087,47,20,color,F)
def tagline(s,w,x,y,wid=570,hs=60,fg=CREAM):
 txt(s,w,x,y,wid,hs,26,fg,F,True)
def slash(s,x,y,w=11,h=74,lean=32,c=LIME):
 return poly(s,[(x+lean,y),(x+lean+w,y),(x+w,y+h),(x,y+h)],c,name='折角识别符')
def split(s,path,xy,style='normal'):
 return pic(s,path,*xy,'独立可换图')
def rule(s,x,y,X,c):ln(s,x,y,X,y,c,.95)
def rband(s,x,y,w,h,color,angle=29):
 rect(s,x,y,w,h,color,mix='330B32' if color!=PAPER else 'DDC7A3',a=angle)
def paired(s,left,right,y1=598):
 rule(s,55,y1,1145,'AD896E')
 txt(s,left,55,y1+3,1050,48,18,CREAM,F,True)
 # keep final action near its evidence, without extra legal copy
# 1  产品断面主角
s=add(p,note)
back(s,PUR);split(s,CUT,(491,0,709,675))
poly(s,[(0,0),(642,0),(473,675),(0,675)],PUR)
slash(s,466,0,8,675,169)
txt(s,'折麦',53,117,461,155,114,CREAM,F,True)
txt(s,'掰开，见双层。',55,304,482,77,41,LIME,F,True)
rule(s,57,487,458,'B08491')
txt(s,'黑糖燕麦脆片  /  品牌提案',57,514,472,53,20,CREAM,F,True)
txt(s,'Jee吉吉',57,585,299,43,17,'D3A994')
# 2  proposition
s=add(p,note);back(s,PAPER)
heading(s,'01 / 定位','把“脆”做成看得见的证据',PUR,'先让人认出是燕麦脆片，再让人看见为什么脆。')
split(s,CUT,(605,243,540,336));slash(s,562,235,11,345,75,'9C512E')
for i,(k,d) in enumerate([('先认品类','整片、麦粒、焦糖色。'),('再看主张','放大断面，双层与缝隙同时入镜。'),('最后认品牌','用同一条斜切线连到包材和货架。')]):
 y=244+i*112;rule(s,55,y,540,'AA8A74');txt(s,k,56,y+8,230,45,23,PUR,F,True);txt(s,d,56,y+57,504,42,17,'5A3F46')
# 3 syntax
s=add(p,note);back(s,PUR)
heading(s,'02 / 视觉语法','断口就是标记','F7EAD9','标题、形状和拍摄都朝同一个方向走。')
rband(s,55,238,1090,328,'492243')
slash(s,395,238,9,328,84);slash(s,412,238,4,328,84)
txt(s,'折麦',96,293,314,126,94,'F2DFCA',F,True)
txt(s,'一条斜线：',571,279,410,51,26,LIME,F,True)
txt(s,'图上是断口，\n袋上是开口，\n货架上是识别线。',571,345,473,177,33,CREAM,F,True)
rule(s,54,594,1145,'8B576F');txt(s,'固定斜率和留白，换口味只换辅助色。',57,601,1085,39,19,CREAM,F)
# 4 photo art direction
s=add(p,note);back(s,PUR)
heading(s,'03 / 摄影语言','同一块脆片，拉近三次')
# Three detail frames built from independently replaceable rasters plus native captions.
clean=Image.open(CUT).convert('RGB')
ww,hh=clean.size
samples=[('整体',(0,0,ww,hh)),('断面',(int(ww*.16),int(hh*.27),int(ww*.90),int(hh*.90))),('烤色',(int(ww*.42),int(hh*.07),int(ww*.95),int(hh*.68)))]
for i,(x,w,lab,sub) in enumerate([(54,455,'拉远','先认出燕麦脆片。'),(526,298,'拉近','两层之间留得出缝隙。'),(841,304,'看细','麦粒和烤色保留颗粒。')]):
 pp=M/('detail-'+str(i+1)+'.jpg');clean.crop(samples[i][1]).save(pp,quality=95)
 split(s,pp,(x,205,w,334));rule(s,x,558,x+w,'986E85')
 txt(s,lab,x,565,92,53,24,LIME,F,True)
 txt(s,sub,x+97,567,w-96,48,16,CREAM,F)
# 5 packaging architecture
s=add(p,note);back(s,PAPER)
heading(s,'04 / 包装系统','主识别固定，三种口味能并排',PUR)
def pouch(s,x,y,n,variant,variant2,title):
 y2=y+299; w=279
 poly(s,[(x+10,y),(x+w-8,y),(x+w,y+24),(x+w-10,y2-10),(x+12,y2),(x,y+23)],variant,edge='513740',name='包装袋：原生可改')
 rect(s,x+12,y+15,253,5,variant2)
 txt(s,'折麦',x+23,y+47,234,68,45,'F4E4D2',F,True)
 slash(s,x+168,y+14,9,130,50,variant2)
 txt(s,'掰开，见双层',x+23,y+126,w-37,41,19,'F6EADB',F,True)
 split(s,CUT,(x+14,y+177,250,75))
 slash(s,x+199,y+166,6,89,32,variant2)
 txt(s,title,x+18,y+258,w-35,33,16,'F6EADB',F,True)
for i,((a1,a2,lab),x) in enumerate(zip([('351137','DCFC47','经典黑糖'),('68402F','ECB674','海盐焦糖'),('592747','E99FAE','酸莓燕麦')],[88,458,829])):
 pouch(s,x,212,i,a1,a2,lab)
 txt(s,['01  先推主原味','02  以暖色区分','03  用酸莓调分组'][i],x,534,276,43,18,'513540',F,True,'center')

# 6 Shelf
s=add(p,note);back(s,PUR)
split(s,SHELF,(491,89,665,483))
poly(s,[(0,0),(492,0),(451,675),(0,675)],PUR)
slash(s,445,0,6,675,41)
txt(s,'05 / 货架',50,42,428,42,16,LIME,F,True)
txt(s,'一米远，\n先看懂是什么。',48,134,500,169,48,CREAM,F,True)
txt(s,'大字留给“燕麦脆片”。\n让断面而不是促销词，\n解释为什么要拿起来。',55,355,440,165,25,CREAM,F)
rule(s,58,566,379,'9E6680')
txt(s,'价签留在独立区域。',58,581,435,50,17,'E0B6C1')
# 7 gallery placement
s=add(p,note);back(s,PAPER)
heading(s,'06 / 电商组图','看见、说清、再下手',PUR,'三张图不重复讲一句话。')
cols=[(55,'01','先认出产品',KV),(424,'02','再证明双层',CUT),(793,'03','最后看实物',SHELF)]
for x,num,lab,pa in cols:
 # Square thumbnails honor e-commerce module size without baking any main slide text.
 split(s,pa,(x,236,339,293))
 txt(s,num,x,546,57,45,19,'976A54','Arial',True)
 txt(s,lab,x+61,544,285,46,23,PUR,F,True)
rule(s,55,607,1134,'A58A78');txt(s,'首图不堆文案；次图放断面细节；第三图交代成品与陈列。',55,609,1100,44,17,'513B43',F)
# 8 Channel adaptations
s=add(p,note);back(s,PUR2)
heading(s,'07 / 上线顺序','先试一种表达，再扩全渠道')
cols=[('店内','两版价签在同店比较','记录 3 秒内品类辨认率。'),('电商','商品与价格保持不变','比较同一 SKU 的首图点击率。'),('短片','对比断面和完整产品开场','看前 3 秒停留率。')]
for i,(a,b,c) in enumerate(cols):
 x=58+i*371;y=238
 slash(s,x,y,8,60,28)
 txt(s,a,x+68,y-3,266,65,29,CREAM,F,True)
 rule(s,x,y+80,x+324,'BA8091')
 txt(s,b,x,y+98,327,63,20,LIME,F,True)
 txt(s,c,x,y+164,329,65,17,CREAM,F)
paired(s,'下一轮：门店先测识别，再用结果定首图和短片开场。','')
p.save(O/'04-折麦品牌提案.pptx')
for i,s in enumerate(p.slides,1):
 print(i,len(s.shapes),sum(sh.shape_type==13 for sh in s.shapes),sum(sh.has_text_frame and bool(sh.text_frame.text) for sh in s.shapes))
