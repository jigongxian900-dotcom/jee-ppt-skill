from pathlib import Path
import csv, numpy as np
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.chart import XL_CHART_TYPE,XL_LEGEND_POSITION,XL_TICK_MARK,XL_TICK_LABEL_POSITION
from pptx.chart.data import CategoryChartData
P=Path(__file__).parent
prs=Presentation();prs.slide_width=Inches(13.33333);prs.slide_height=Inches(7.5)
navy='112E52';blue='2358A4';ink='20364C';light='E9F1FA';rule='CEDCEF';gray='536C85';white='FFFFFF';red='B85746'
rr=np.random.default_rng(20261130);x=np.arange(80)/79
fractions=[.2,.35,.5,.65]; methods=['线性插值','谐波回归','局部核回归'];groups=['分散缺失','连续缺失'];raw=[]
for rep in range(40):
 phase=rr.uniform(-.4,.4)
 y=np.sin((x+phase)*2*np.pi)+.35*np.cos(4*np.pi*x)+.65*np.exp(-((x-.64)/.055)**2)
 obs=y+rr.normal(0,.09,80)
 for g in range(2):
  for f in fractions:
   k=round(f*80)
   if g==0: mask=rr.choice(np.arange(1,79),k,replace=False)
   else:
    start=int(rr.integers(2,78-k));mask=np.arange(start,start+k)
   keep=np.setdiff1d(np.arange(80),mask)
   mat=np.stack([np.ones(80),np.sin(2*np.pi*x),np.cos(2*np.pi*x),np.sin(4*np.pi*x),np.cos(4*np.pi*x)],1)
   pred=[np.interp(x,x[keep],obs[keep]),mat@np.linalg.lstsq(mat[keep],obs[keep],rcond=None)[0]]
   K=np.exp(-.5*((x[:,None]-x[None,:])/.105)**2)
   pred.append(K[:,keep]@np.linalg.solve(K[np.ix_(keep,keep)]+np.eye(len(keep))*.07,obs[keep]))
   for m,a in zip(methods,pred):
    err=np.sqrt(np.mean((a[mask]-y[mask])**2))
    raw.append((rep,groups[g],f,m,round(float(err),6)))
   if rep==0 and g==1 and f==.35: case=(y.copy(),pred,mask.copy())
with (P/'trial-rmse.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['repeat','missingness','missing_rate','method','rmse']);w.writerows(raw)
def bs(g,f,m):
 a=[r[-1] for r in raw if r[1:4]==(g,f,m)]
 return [round(float(z),3) for z in np.quantile(a,[.25,.5,.75])]
def rgb(a):return RGBColor(*bytes.fromhex(a))
u=Inches
def rect(s,x,y,w,h,col):
 a=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,u(x),u(y),u(w),u(h));a.fill.solid();a.fill.fore_color.rgb=rgb(col);a.line.fill.background()
 st=a._element.find('{http://schemas.openxmlformats.org/presentationml/2006/main}style')
 if st is not None:st.getparent().remove(st)
 return a
def t(s,v,x,y,w,h,n=15,col=ink,b=False):
 a=s.shapes.add_textbox(u(x),u(y),u(w),u(h));a.text_frame.word_wrap=True
 a.text_frame.margin_left=a.text_frame.margin_right=a.text_frame.margin_top=0
 for i,z in enumerate(v.split('|')):
  p=a.text_frame.paragraphs[0] if not i else a.text_frame.add_paragraph();q=p.add_run();q.text=z;q.font.name='Microsoft YaHei';q.font.bold=b;q.font.size=Pt(n);q.font.color.rgb=rgb(col)
  el=OxmlElement('a:ea');el.set('typeface','Microsoft YaHei');q._r.get_or_add_rPr().append(el)
 return a
def header(i,section,title,deck,notes):
 s=prs.slides.add_slide(prs.slide_layouts[6]);rect(s,0,0,13.333,7.5,'F7FAFE');rect(s,0,0,13.333,.11,blue)
 t(s,section,.59,.30,8,.35,11,blue,True)
 t(s,title,.56,.70,12.1,.60,29,navy,True)
 t(s,deck,.59,1.33,12,.48,13,gray)
 rect(s,.59,1.86,12.15,.018,rule);rect(s,.59,7.06,12.15,.014,rule)
 t(s,'Jee吉吉  /  研究简报',.60,7.14,9,.25,9,gray);t(s,f'{i:02}',11.95,7.12,.8,.28,9,gray,True)
 s.notes_slide.notes_text_frame.text=notes
 return s
def label(s,txt,x,y,w):
 rect(s,x,y,w,.33,blue);t(s,txt,x+.14,y+.037,w-.25,.30,10,white,True)
def chart(s,x,y,w,h,cats,series,kind=XL_CHART_TYPE.LINE_MARKERS,legend=True):
 d=CategoryChartData();d.categories=cats
 for name,values in series:d.add_series(name,values)
 ch=s.shapes.add_chart(kind,u(x),u(y),u(w),u(h),d).chart
 ch.has_legend=legend
 if legend:
  ch.legend.position=XL_LEGEND_POSITION.BOTTOM;ch.legend.include_in_layout=False;ch.legend.font.name='Microsoft YaHei';ch.legend.font.size=Pt(10)
 for a in (ch.category_axis,ch.value_axis):
  a.tick_labels.font.name='Microsoft YaHei';a.tick_labels.font.size=Pt(10);a.major_tick_mark=XL_TICK_MARK.NONE
 if 'RMSE' not in [i[0] for i in series] and min(v for _,arr in series for v in arr)>=0:ch.value_axis.minimum_scale=0
 ch.value_axis.has_major_gridlines=True
 ch.value_axis.major_gridlines.format.line.color.rgb=rgb(rule)
 ch.category_axis.tick_label_position=XL_TICK_LABEL_POSITION.LOW
 for i,ser in enumerate(ch.series):
  col=[blue,red,'219082',gray][i%4]
  if 'LINE' in str(kind):ser.format.line.color.rgb=rgb(col);ser.format.line.width=Pt(2.5);ser.marker.format.fill.solid();ser.marker.format.fill.fore_color.rgb=rgb(col);ser.marker.format.line.color.rgb=rgb(col)
  else:ser.format.fill.solid();ser.format.fill.fore_color.rgb=rgb(col)
 return ch
def box(s,x,y,w,h,title,copy):
 rect(s,x,y,w,h,light);rect(s,x,y,.05,h,blue);t(s,title,x+.20,y+.19,w-.36,.45,16,navy,True);t(s,copy,x+.20,y+.72,w-.39,h-.78,14,ink)
def foot(s,a):
 rect(s,.59,6.48,12.15,.42,light);t(s,a,.76,6.55,11.82,.29,12,navy,True)
pct=[f'{f:.0%}' for f in fractions]
def med(g,m):return [bs(g,f,m)[1] for f in fractions]
s=prs.slides.add_slide(prs.slide_layouts[6]);rect(s,0,0,13.333,7.5,navy);rect(s,.74,.62,1.35,.07,'81BCFF')
t(s,'Jee吉吉  /  研究简报',.74,.83,6,.33,12,'B7D8FC',True)
t(s,'稀疏观测下的|信号重建边界',.74,1.61,7.5,2.4,48,white,True)
t(s,'同样缺失率，不同的缺失形状',.79,4.55,7,.5,20,'B7D8FC')
t(s,'一维信号 · 合成对照实验 · 源码与逐次结果可复核',.8,6.71,8,.35,13,'B7D8FC')
t(s,'观测位置与缺失段',8.46,2.03,4,.4,15,'B7D8FC',True)
for j in range(26):
 yy=3.53+.65*np.sin(j*.42)+.13*np.cos(j*.95)
 xx=8.50+j*.14
 rect(s,xx,yy,.084,.084,'446C9C' if 9<=j<16 else 'C0E0FF')
rect(s,9.75,4.50,.98,.02,'81BCFF')
t(s,'连续缺口',9.77,4.63,1.2,.3,11,'B7D8FC')
t(s,'80 个采样位置   /   40 次重复   /   3 种方法',8.48,5.39,4,.30,12,white)

s.notes_slide.notes_text_frame.text='合成实验；不是实测或已发表论文。目标是展示缺失形态会如何改变一维信号重建，而非预测任何现实数据集。'
s=header(2,'研究问题','缺失率相同，重建难度会一样吗？','把缺失点数量固定，只改变位置。','首先建立对照：缺失率固定，检验分散缺失与连续缺失的误差。此页点阵仅示意，真实评测用 80 点。')
for k,name in enumerate(groups):
 yy=2.33+k*1.64;label(s,name,.62,yy,2.1)
 for j in range(30):
  gap= j in {1,4,7,9,11,15,18,21,25,29} if k==0 else 10<=j<20
  rect(s,.63+.396*j,yy+.64,.29,.49,'E0E7EF' if gap else blue)
 t(s,'灰色 = 未观测',.64,yy+1.15,3,.29,10,gray)
foot(s,'核心比较：令缺失率相同，观察恢复误差在两种布局之间如何变化。')
s=header(3,'模型与机制','一种局部规则，两种跨区约束','三种方法只用保留点拟合；缺失位置仅用于评分。','线性：邻接观测线段。谐波：固定一阶二阶基函数。核回归：高斯核 ℓ=0.105，岭参数 0.07。三种方案对参数设定均未调优。')
for i,(a,b,d) in enumerate(zip(methods,['用缺口两端连线','用两阶周期基拟合','用高斯核平滑插值'],['假设局部接近直线','假设主形态近似周期','假设邻近位置高度相似'])):
 xx=.64+i*4.09;label(s,f'0{i+1}  {a}',xx,2.27,3.86);box(s,xx,2.83,3.86,2.37,b,d)
foot(s,'强约束带来稳定性，也可能丢掉信号中不符合假设的尖峰。')
s=header(4,'实验设计','只在缺失点上评分','40 个重复 × 2 种缺失形态 × 4 档比例 × 3 种方法。','随机种子 20261130；位置是 [0,1] 的等距 80 点。生成真值后对观测加入高斯噪声 σ=0.09。每次排除两端，再随机抽取散点或连续段。')
for i,(a,b) in enumerate([('生成','构造周期成分与局部峰值，并给观测加入噪声。'),('遮盖','在内部位置模拟分散或连续缺失。'),('拟合','同一保留样本分别送入三种方法。'),('评价','对照缺失点真值计算 RMSE，汇总中位数与四分位。')]):
 xx=.63+i*3.09;label(s,a,xx,2.42,2.85);box(s,xx,3.0,2.85,2.35,a,b)
foot(s,'误差只用被遮盖的位置计算，不能通过平滑训练点来“刷低”分数。')
s=header(5,'主结果','重建误差对比','各点为 40 次重复得到的缺失位 RMSE 中位数。越低越好。','两张图纵轴上限设置相同，避免视觉误读。原生工作簿含各点中位数，可追溯到 trial-rmse.csv 的逐次原始结果。')
maxv=max(v for g in groups for m in methods for v in med(g,m));top=np.ceil(maxv*10)/10
for k,g in enumerate(groups):
 xx=.62+k*6.20;label(s,g,xx,2.13,5.88);a=chart(s,xx,2.56,5.88,3.72,pct,[(m,med(g,m)) for m in methods]);a.value_axis.maximum_scale=top
foot(s,f'65% 连续缺失：局部核回归 {med(groups[1],methods[2])[-1]:.3f}，低于线性插值 {med(groups[1],methods[0])[-1]:.3f} 与谐波回归 {med(groups[1],methods[1])[-1]:.3f}。')
s=header(6,'失败形态','连续缺口下的失效形态','单次示例帮助解释误差，不当作稳定性的证据。','展示第 0 次重复的 35% 连续缺失。曲线按隔点抽样用于展示，RMSE 仍使用所有缺失点。此例用于解释，而非代表最差或最好一例。')
y,p,mask=case;ii=np.arange(0,80,3)
label(s,'真值与重建曲线',.62,2.08,8.07)
chart(s,.62,2.55,8.07,3.70,[str(i+1) for i in ii],[('真值',[round(float(n),3) for n in y[ii]])]+[(m,[round(float(n),3) for n in a[ii]]) for m,a in zip(methods,p)])
box(s,8.95,2.58,3.78,3.30,'如何读这张图',f'未观测位置：第 {mask[0]+1} 到 {mask[-1]+1} 点。|连续区间的估计更依赖模型形状。')
foot(s,'如果局部细节很重要，优先补采关键区，而不是只换一种插值算法。')
s=header(7,'稳健性','同一个中位数，背后可以有不同波动','显示连续缺失 50% 时的中位数和四分位范围。','原生三列指标来自重复运行的分位数。四分位区间描述重复实验分布，不是误差均值的置信区间。')
for i,m in enumerate(methods):
 lo,mid,hi=bs(groups[1],.5,m);xx=.63+i*4.10;label(s,m,xx,2.34,3.84);t(s,f'{mid:.3f}',xx+.13,3.06,3.57,1.0,45,navy,True)
 t(s,f'中位数 RMSE|四分位范围 {lo:.3f} – {hi:.3f}',xx+.15,4.29,3.54,1.38,16,ink)
foot(s,'用分布排查对缺失位置的敏感性，不只汇报一个平均值。')
s=header(8,'结论与后续','先保护观测位置，再讨论算法','本实验给出方法判断，不把合成结果外推为现实行业结论。','限制：一维、固定周期与单峰形式、固定噪声；方法未经系统调参。后续扩展先加非平稳、多峰和非均匀采样，再用真实数据复验。')
for i,(a,b) in enumerate([('01  设计采集','把容易形成连续缺口的位置纳入采样优先级。'),('02  选择方法','根据周期性、局部性及缺口长度选约束，并保留简单基线。'),('03  报告误差','同时标缺失形态、中位数、分位范围，保留逐次结果。')]):
 xx=.63+i*4.10;box(s,xx,2.50,3.84,3.16,a,b)
foot(s,'下一阶段：用非平稳、多峰和真实观测验证结论适用的边界。')
prs.save(P/'Jee吉吉-稀疏观测下的信号重建边界.pptx')
