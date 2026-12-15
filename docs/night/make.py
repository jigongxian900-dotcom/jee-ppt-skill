"""Night route N8: an original five-slide service planning example with synthetic data."""
from pathlib import Path
import sys
from itertools import accumulate
from pptx import Presentation
from pptx.util import Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.chart import XL_LABEL_POSITION
from pptx.enum.text import MSO_AUTO_SIZE
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent.parent/'scripts'))
from native_pptx import add_text,add_command_path,clear_effects,I,rgb
from story_charts import trend,revise
P=Presentation();P.slide_width=I(1280);P.slide_height=I(720)
P.core_properties.author='Jee PPT';P.core_properties.last_modified_by='Jee PPT';P.core_properties.title='末班车该等几分钟？· 夜间接驳试运行';P.core_properties.subject='虚构线路与模拟到站记录'
ink='0A1632';acid='D8FD4D';sky='485FFF';mist='E3E9FF';milk='F4F7F5';sea='212F62';steel='90A9D8';slate='405485';white='FFFFFF';black='040D22'
sans='Microsoft YaHei';lat='Arial';mono='Consolas'
def slide(bg,speaker):
 global S,n,back
 S=P.slides.add_slide(P.slide_layouts[6]);n=len(P.slides);back=bg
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
def gradient(sh,c1,c2,angle):
 f=sh.fill;f.gradient();f.gradient_stops[0].color.rgb=rgb(c1);f.gradient_stops[1].color.rgb=rgb(c2);f.gradient_angle=angle
def capsule(x,y,w,h,c,r=.15):
 sh=clear_effects(S.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,I(x),I(y),I(w),I(h)));sh.adjustments[0]=r
 sh.fill.solid();sh.fill.fore_color.rgb=rgb(c);sh.line.fill.background();return sh
def header(label):
 d=back in (ink,sky)
 col=white if d else ink
 rec(54,35,51,29,acid if d else ink)
 txt(54,36,51,'N8',20,ink if d else acid,lat,True,'center')
 txt(125,38,648,label,16,col,sans,True)
 txt(992,36,235,'NIGHT LINK   /   0'+str(n),17,col,mono,a='right')
 line(54,82,1227,82,col,.65)
def foot(t):
 col=mist if back in (ink,sky) else slate
 line(54,642,1227,642,col,.6)
 txt(54,665,1150,t,16,col)
def livery():
 # The rear and wheelbase sit behind the front, with tapering side windows.
 for x,y,r in [(1132,508,45),(1033,544,50),(745,571,46)]:
  capsule(x-r/2,y-r,r,1.66*r,black,.4)
  circ(x,y,r*.42,slate);circ(x,y,r*.2,black)
 path([(1009,105),(1233,216),(1233,484),(1000,568)],sky)
 path([(1015,138),(1223,230),(1223,366),(1015,368)],black)
 for x in [1051,1104,1147,1182,1209]:
  top=143+(x-1015)*.44
  line(x,top,x,368,sky,7)
  line(x+5,top+2,x+5,368,slate,2)
 path([(1034,395),(1233,376),(1233,392),(1034,426)],acid)
 path([(1047,543),(1233,474),(1233,484),(1047,557)],steel)
 path([(1051,181),(1090,201),(1090,291),(1051,284)],slate)
 for x in [1116,1158,1190]:
  y=225+(x-1116)*.38
  path([(x,y),(x+16,y+7),(x+16,337),(x,338)],sea)
 capsule(678,102,375,477,sky,.12)
 capsule(685,103,357,462,acid,.12)
 capsule(696,117,335,305,black,.10)
 capsule(709,194,309,212,sea,.06)
 path([(718,198),(814,198),(730,391),(714,391)],slate)
 path([(830,198),(856,198),(772,391),(746,391)],slate)
 rec(862,190,9,218,ink)
 path([(716,400),(740,351),(812,351),(848,400)],black)
 txt(724,129,84,'N8',38,acid,lat,True)
 txt(814,128,188,'23:04',42,acid,mono,True,'right')
 for x in [663,1042]:
  rec(x,175,26,10,steel)
  capsule(x-8,174,24,62,sky,.4)
 for x in [712,933]:
  capsule(x,457,82,34,black,.45)
  for k in range(2):circ(x+22+k*38,474,11,white)
 capsule(705,521,316,19,ink,.42)
 for i in range(4):line(827,458+7*i,900,458+7*i,sky,3)
def road():
 # Lane markings and parallel trails converge underneath the bus.
 for i in range(16):
  b=112+i*80
  t=850+(b-680)*.24
  path([(b-84,720),(b-75+i%4*4,720),(t+4,467),(t,467)],(sky if i%3 else sea))
 path([(401,720),(441,720),(805,472),(797,472)],acid)
 path([(1260,720),(1190,720),(1001,483),(1010,483)],mist)
 for i in range(9):
  y=347+i*19
  line(1150,y,1280,y+1,slate if i%4 else acid,2+i%3)
data=[6,10,12,7,3,1,1]
cumulative=list(accumulate(data))
labels=['22:58','23:00','23:02','23:04','23:06','23:08','23:10']
assert cumulative==[6,16,28,35,38,39,40]
slide(ink,'模拟议题。N8 是一条虚构夜间接驳巴士线路。原定 23:00 发车，站方提议最多再等 10 分钟。要同时看赶上车的人和已经在等的人。')
road();livery()
rec(53,54,68,40,acid);txt(54,55,65,'N8',28,ink,lat,True,'center')
txt(147,60,432,'NIGHT LINK    /    末班接驳',21,mist,mono)
txt(48,182,555,'末班车',98,milk,sans,True)
txt(48,307,595,'该等几分钟？',88,milk,sans,True)
txt(52,470,580,'23:00',47,steel,mono)
line(218,500,301,500,slate,2);path([(301,491),(313,500),(301,509)],steel)
txt(341,470,303,'23:04',47,acid,mono,True)
txt(54,562,508,'夜间接驳试运行提案    /    模拟线路',18,mist)
slide(milk,'这里只看一班地铁对应的40位换乘者。从22:56后开始记录，每个时点包含该时刻已到上车点的人。按假设，赶到即有座。图表展示累计人数而非瞬时客流。')
header('到站记录    /    一班地铁，40 名换乘者')
txt(50,103,1190,'多等四分钟，能多接上 19 人。',54,ink,sans,True)
txt(54,192,1160,'23:00 有 16 人赶到站台；到 23:04 已有 35 人。再等六分钟，只多接上 5 人。',24,slate)
# The chart uses native markers and a single true time interval (2 min).
rec(559,261,166,349,'DFE7FF')
chart=trend(S,tuple(map(I,[50,275,1184,229])),labels,cumulative,name='累计到上车点（人）',bounds=(0,46),ink=sky,point=acid,stroke=4,dot=11)
plot=chart.chart.plots[0]
plot.has_data_labels=True
dl=plot.data_labels
dl.show_value=True
dl.position=XL_LABEL_POSITION.ABOVE
dl.font.name=lat;dl.font.size=Pt(20);dl.font.bold=True;dl.font.color.rgb=rgb(ink)
for i,t in enumerate(labels):
 x=67+i*165
 txt(x,503,160,t,25,sky if i==3 else ink,mono,i in (1,3),'center')
 txt(x,545,160,'+'+str(data[i])+' 人',21,slate,sans,False,'center')

txt(54,266,357,'累计到站  /  人',17,slate)
foot('模拟到站记录    /    22:56 起，每两分钟记一次。下排为区间新增，折线是截至各时点的累计人数，含恰好踩点者。')

slide(ink,'车上有5名非换乘乘客，发车前不下车。45个座位能容纳本次全部需求。座位图是容量计数，不是客车的实际座位分布。下一班需求改变时要重算。')
header('运力核对    /    45 座，已有 5 名乘客')
txt(51,106,1190,'等到 23:04，车上还剩 5 个座位。',50,white,sans,True)
for x,c,t in [(56,steel,'已在车上'),(279,sky,'原本赶得上'),(551,acid,'等四分钟后赶上'),(900,sea,'空位')]:
 capsule(x,220,19,19,c,.2);txt(x+34,215,300,t,19,mist)
for j,(st,ct,note) in enumerate([('23:00',21,'按原时刻发车'),('23:04',40,'建议试行')]):
 a=282+j*149
 txt(55,a+2,222,st,41,acid if j else white,mono,True)
 txt(57,a+69,231,note,19,mist)
 for i in range(45):
  x=285+(i%15)*48
  y=a+(i//15)*35
  col=steel if i<5 else sky if i<21 else acid if i<ct else sea
  capsule(x,y,32,26,col,.18)
  line(x+5,y+20,x+27,y+20,ink if col!=sea else slate,1.2)
 txt(1025,a+8,201,str(ct)+' / 45',40,acid if j else white,lat,True,'right')
 txt(1025,a+69,201,'余 '+str(45-ct)+' 座',19,mist,a='right')
txt(54,581,1170,'如果等满十分钟，最后 5 名换乘者也能上车，恰好坐满。',24,white)
foot('模拟容量    /    每格代表一个座位，不代表车内实际排布。假设 5 名原乘客不下车，且没有其他客流。')

slide(milk,'以原定时刻及延后4分钟两个决策点，分别计算已到场的人额外等待多久。到站较晚的人也在等候，故分段成本仅为下界。未对错过这班车的损失定价。')
header('分段比较    /    只算已经在等的乘客')
txt(50,102,1200,'后六分钟，40 个人要一起等。',54,ink,sans,True)
txt(54,192,1156,'把等车时间加起来：前四分钟至少要等 84 人分钟，后六分钟至少再等 240 人分钟。',23,slate)
for i,(start,stop,wait,cnt,extra) in enumerate([('23:00','23:04',4,21,19),('23:04','23:10',6,40,5)]):
 y=276+i*158
 txt(55,y,272,start+' – '+stop,28,ink,mono,True)
 txt(55,y+53,238,'多接 '+str(extra)+' 人',32,sky if not i else ink,sans,True)
 txt(360,y,663,str(cnt)+' 名已到乘客 × '+str(wait)+' 分钟',22,slate)
 rec(360,y+54,wait*cnt*2.85,42,sky if not i else ink)
 txt(1037,y+43,188,str(wait*cnt),44,sky if not i else ink,lat,True,'right')
line(360,562,1044,562,steel,1)
txt(360,578,860,'累计多等时间的下限    /    单位：人分钟',17,slate)
foot('每段只计起点已在场的乘客，未计中途赶到者的等待，也未折算错过末班车的损失。不能据此认定四分钟是最优时长。')

slide(sky,'本轮只申请试运行，不直接改变正式时刻。使用同一到站口径观察12晚，记录每段新到人数、全体等候时间、未赶上者和座位余量。评估错过末班车的替代交通成本后再决定。')
header('试运行建议    /    暂不改正式时刻表')
txt(51,114,1200,'试行十二晚，再定末班车时刻。',54,white,sans,True)
txt(38,188,800,'23:04',202,acid,mono,True)
txt(60,477,610,'候选发车时间',33,white,sans,True)
for i,(u,t) in enumerate([('01','同一星期几配成一对，共六对。'),('02','每对随机选一晚延后四分钟。'),('03','记录接上几人、等了多久。'),('04','回访没赶上的人怎么回家。')]):
 y=259+69*i
 line(697,y-5,1225,y-5,mist,.8)
 txt(698,y+11,60,u,20,acid,mono,True)
 txt(764,y+9,469,t,23,white)
foot('拟议试验    /    其余六晚仍按 23:00 发车。每晚提前公布时刻；如出现满载滞留，暂停试验，先核对运力。')
P.save(str(HERE/'night.pptx'))
if '--proof' in sys.argv:
 # Change only one chart point and render this local diagnostic copy separately.
 revise(chart,[6,16,28,31,38,39,40])
 # Keep this one demonstration slide internally consistent: edit the four
 # external text fields by hand. The seven native labels receive no patch.
 for ob in P.slides[1].shapes:
  if not ob.has_text_frame:continue
  for paragraph in ob.text_frame.paragraphs:
   for r in paragraph.runs:
    v=r.text
    if v in ('+7 人','+3 人'):r.text={'+7 人':'+3 人','+3 人':'+7 人'}[v]
    elif '多接上 19 人' in v:r.text=v.replace('多接上 19 人','多接上 15 人')
    elif '已有 35 人' in v:r.text=v.replace('已有 35 人','已有 31 人').replace('只多接上 5 人','多接上 9 人')
 P.save(str(HERE/'night-proof.pptx'))
