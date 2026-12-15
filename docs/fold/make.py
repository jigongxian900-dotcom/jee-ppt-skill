"""FOLD 01 / a six-slide fictional exhibition proposal. Requires the Jee PPT 0.119.2 production helpers."""
from pathlib import Path
import sys
from math import sin,cos,pi
from pptx import Presentation
from pptx.util import Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_AUTO_SIZE
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent.parent/'scripts'))
from native_pptx import add_text,add_command_path,clear_effects,I,rgb
from story_charts import composition,revise
P=Presentation();P.slide_width=I(1280);P.slide_height=I(720)
P.core_properties.author='Jee PPT';P.core_properties.last_modified_by='Jee PPT';P.core_properties.title='一张纸的音量 · 互动展览提案';P.core_properties.subject='虚构场景，全部试展数据为模拟记录'
ink='25180F';tom='EB381E';cream='F7E9D8';peach='FFE1CB';wine='762522';fog='B49F8F';white='FFFEF8'
ser='STZhongsong';sans='Microsoft YaHei';lat='Times New Roman';mono='Consolas'
def slide(bg,speaker):
 global S,n,back
 S=P.slides.add_slide(P.slide_layouts[6]);n=len(P.slides);back=bg
 S.background.fill.solid();S.background.fill.fore_color.rgb=rgb(bg);S.notes_slide.notes_text_frame.text=speaker
def txt(x,y,w,body,z=20,c=ink,f=sans,b=False,a='left',it=False):
 obj=add_text(S,dict(id=str(body)[:39],x=x,y=y,w=w,h=z*1.42,text=str(body),size=z,color='#'+c,font=f,align=a,bold=b,italic=it,single_line=True))
 obj.text_frame.auto_size=MSO_AUTO_SIZE.NONE
 return obj
def path(pts,fill,stroke=None,sw=0.8,name='折面',close=True):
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
def fold(x0,y0,x1,y1,width=150,N=33,angle=.7,amp=90,cols=None):
 # Parametric creases. Projected as two panels per facet: a ridge and a shadow.
 reds=cols or ('FF822B','F62813','BF1713','6C121F','FFAA52')
 def pt(i,t):
  u=i/N
  x=x0+(x1-x0)*u;y=y0+(y1-y0)*u-amp*sin(u*pi*2.1)
  a=angle+.68*sin(u*2*pi-.9)
  scale=(1.07+.22*cos(u*2*pi))*(width if i%2==0 else width*.79)
  return (x+t*scale*cos(a),y+t*scale*sin(a)+(0 if i%2==0 else width*.26))
 for i in range(N):
  side=i%2; A,B,C,D=pt(i,-1),pt(i+1,-1),pt(i+1,1),pt(i,1)
  q=path([A,B,C,D],reds[1],name='纸面 %02d'%(i+1))
  if side:gradient(q,reds[3],reds[2],348)
  else:gradient(q,reds[0],reds[1],23)
  if not side:line(A[0],A[1],D[0],D[1],reds[4],.65)
def head(k,topic,dark=False):
 c=cream if dark else ink
 txt(48,25,420,'FOLD  /  01',21,c,lat);txt(460,27,360,topic,15,c,sans,a='center')
 txt(1030,26,202,str(n).zfill(2)+'   /   06',17,c,mono,a='right');line(48,66,1232,66,c,.8)
def foot(t,dark=False):
 c=cream if dark else ink
 line(48,648,1232,648,c,.8);txt(48,665,1080,t,15,c);txt(1120,662,110,'Jee PPT',18,c,lat,a='right',it=True)
def stamp(x,y,no,title,expl):
 txt(x,y,95,no,44,tom,lat,it=True)
 txt(x+78,y+7,290,title,29,ink,ser)
 txt(x+78,y+57,485,expl,18,ink)
slide(peach,'这是一场虚构的互动展。讲解从同一支笔在两种纸面上发出的声音开始。现场图形是原生矢量示意，并非成品照片。')
fold(-80,727,1390,117,188,48,.97,111)
txt(45,25,390,'FOLD  /  01',28,ink,lat)
txt(41,80,915,'一张纸的音量',117,ink,ser)
txt(909,598,317,'一场可以动手的声音展',24,ink,ser,a='right')
txt(860,643,366,'PAPER  /  ACOUSTIC STUDIES',17,ink,mono,a='right')

slide(cream,'两名观众各拿一张同规格的纸，一张保留平面，一张折成风琴。用同一支笔在表面慢慢划过，不比较分贝，先听节奏。')
head(2,'展项设计  /  触觉与听觉')
txt(48,100,1180,'一支笔滑过去，折痕有了节奏。',56,ink,ser)
txt(50,193,1160,'两张同样的纸，一支钝头木笔。先听平面，再把同样的动作放到折面上。',23)
gradient(path([(73,414),(428,316),(602,385),(247,484)],tom), 'FF7950','EE2716',40)
for i in range(17):
 x=167+18*i;y=430-5*i
 line(x,y,x+9,y-2.5,'FFDFB7',1.6)
fold(692,449,1110,336,91,24,.68,4)
for x,y in [(382,372),(984,370)]:
 gradient(path([(x,y),(x+96,y-116),(x+113,y-108),(x+14,y+4)],ink),'63301E','200D0A',35)
 circ(x+6,y+2,7,'FAC783')
stamp(63,516,'A','平纸','从左到右，听一声连续的摩擦。')
stamp(664,516,'B','折纸','每过一道折脊，听一声短促的轻响。')
foot('装置示意   /   A3 纸沿长边反复折叠，山折与谷折交替。')
slide(ink,'这页是导览和动线。访客先听示范，再动手。第三段设在回望处，这样出口不必和试音人群争用一张桌子。')
head(3,'观众动线  /  6 米长桌',True)
txt(48,99,1170,'把六米长桌分成三段。',56,cream,ser)
for i,(x,z,no,nm,verb) in enumerate([(48,296,'01','听','先听一遍示范。'),(344,592,'02','试','并排放两张纸，自己试一次。'),(936,296,'03','留','留下一张节奏谱。')]):
 line(x,226,x,562,'8C7A6C',.7)
 txt(x+17,224,232,no+'   /   '+('1.5' if z==296 else '3')+' m',18,'F8B18C',mono)
 txt(x+17,253,160,nm,40,cream,ser);txt(x+17,548,z-15,verb,19,cream)
line(1232,226,1232,562,'8C7A6C',.7)
for i in range(38):
 x=68+i*6.5;h=6+64*sin(pi*i/37)**.8*abs(cos(i*.48))
 line(x,421-h,x,421+h,('FF4729' if i%5 else 'FFB53F'),3.1)
fold(428,458,823,367,76,30,.99,20)
for t in range(5):line(962,373+22*t,1208,373+22*t,'B89674',.8)
for i in range(12):circ(974+i*19.8,373+[3,1,2,4,3,3,1,0,2,3,4,1][i]*22,6.4,('FEDC9D' if i%3 else 'FD522B'))
foot('布局建议   /   两侧留通道；中段设两个平行操作位，出口单独收作品。',True)
slide(cream,'三组各16人，分时段入场，尝试同一组操作。场次并非随机，结果只帮助选择下一轮试法。先把每一种提示的分母摆出来。')
head(4,'试展记录  /  第一次尝试')
txt(48,98,1190,'看完一次示范，16 人里有 13 人做完。',52,ink,ser)
txt(50,184,1190,'同一张长桌，三场各用一种提示。完成指独立划过两张纸，并留下一张节奏谱。',21)
for i,(label,k) in enumerate([('只给文字',6),('增加图示',10),('现场示范',13)]):
 y=295+i*96;cc=tom if i==2 else '8D7A67'
 txt(48,y-4,220,label,27,ink,ser)
 for j in range(16):
  xx=273+j*44
  path([(xx,y+45),(xx+9,y+3),(xx+39,y-3),(xx+29,y+38)],cc if j<k else 'E4D6C2')
  if j<k:path([(xx+9,y+3),(xx+39,y-3),(xx+29,y+38)],wine if i==2 else '675042')
 txt(1001,y-12,116,str(k)+' / 16',38,cc,lat,a='right')
 txt(1110,y-4,117,('%g%%'%(k/16*100)),22,ink,mono,a='right')
txt(269,242,680,'每一折代表 1 人      深色：完成      浅色：未完成',16,'665342')
line(48,567,1232,567,'CABEAD',1)
txt(48,588,1180,'下一轮在不同时段轮换提示方式，减少客群差异的影响。',25,ink,ser)
foot('模拟试展   /   合计 48 人，完成 29 人。三组按时段分配，不能把差异直接归因于示范。')
slide(peach,'把没有完成的人按最先停下的环节分组，每人只记一次。先帮助没有起步的人，再决定是否增加操作位。')
head(5,'试展记录  /  流失位置')
txt(47,98,1200,'19 人没做完，9 人停在动手之前。',53,ink,ser)
ring=composition(S,tuple(map(I,[76,208,399,399])),['未开始','只试一张纸','未留节奏谱'],[9,6,4],name='首次停下的位置（人）',inks=[tom,wine,'B98359'],paper=peach,hole=61,gap=2)
txt(160,338,231,'19',88,ink,lat,a='center')
txt(160,453,231,'未完成人数',17,ink,sans,a='center')
for i,(nm,ct,h) in enumerate([('未开始',9,'在入口先演示一遍。'),('只试了一张纸',6,'把两张纸并排固定。'),('没有留下节奏谱',4,'把记录纸移到出口一侧。')]):
 y=255+114*i;c=[tom,wine,'B98359'][i]
 circ(576,y+23,8,c);txt(603,y-7,320,nm,27,ink,ser);txt(601,y+44,535,h,19,ink)
 txt(970,y-15,126,str(ct)+' 人',34,c,ser,a='right');txt(1101,y-6,126,'%0.1f%%'%(100*ct/19),23,ink,mono,a='right');line(564,y+88,1226,y+88,'B79A85',.8)
foot('模拟试展   /   按最先停下的环节互斥计数，分母为未完成的 19 人。')
slide(tom,'建议先批准两场进一步试展。每场均以30人作为固定观察窗口，达到24人即八成完成。未过线不增加桌子，先复查最早停顿处。')
head(6,'下一场  /  确认试展',True)
txt(49,102,1160,'连过两场，再加第二张桌。',59,cream,ser)
txt(52,242,497,'24',190,cream,lat)
txt(263,347,263,'/ 30 人',55,cream,ser)
txt(56,478,530,'每场至少八成观众能独立完成',27,cream,ser)
fold(590,503,1272,255,106,36,.9,77,('FFF8D0','F8BD88','D3734D','793023','FFF5CF'))
foot('试展目标   /   两场都过线，再增设一张桌。任一场未达标，先复查访客停下的位置。',True)
P.save(str(HERE/'fold.pptx'))
if '--proof' in sys.argv:
 # This is intentionally chart-only. External text does not follow chart data.
 revise(ring,[6,9,4]);P.save(str(HERE/'fold-proof.pptx'))
