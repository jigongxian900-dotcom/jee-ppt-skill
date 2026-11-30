from pathlib import Path
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.chart.data import CategoryChartData
from pptx.oxml.xmlchemy import OxmlElement
import json, csv, math, sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
p.mkdir(exist_ok=True)
P=Presentation(); P.slide_width=Inches(13.333333); P.slide_height=Inches(7.5)
W,H=1600,900
paper="#F4F3ED"; deep="#112D35"; muted="#4E6267"; teal="#007E79"; light="#CCE3D8"; pale="#DEE8E2"; rust="#B64438"; pink="#F0DBD3"; gold="#D69A43"; white="#FFFFFF"; line="#B9C8C4"; dark="#0D3038"
apr,mar,plan,ly=1920,1850,1960,1780; shops=108; store_days=3150; mar_days=3220
regions=[["沪杭",36,680,700,653],["苏皖",30,490,500,453],["甬绍",22,410,420,402],["闽南",20,340,340,342]]
months=["25.05","06","07","08","09","10","11","12","26.01","02","03","04"]
series=[5530,5620,5535,5790,6080,6025,6175,6310,5940,5485,mar/mar_days*1e4,apr/store_days*1e4]
items=[["鲜食主餐",818,774,62,62],["饮品",460,432,51,53],["烘焙轻食",330,315,61,61],["配餐小食",195,199,72,72],["其他零售",117,130,37,40]]
hours=[["07–10",38,5],["10–14",174,24],["14–17",55,12],["17–20",102,16],["20–22",33,9]]
cohorts=[["两月均营业",100,1740,1840,3100,3000],["仅3月营业",6,110,0,120,0],["4月新营业",8,0,80,0,150]]
stores=[["H19","沪杭",3,4210,-4.9,"退租测算"],["H25","沪杭",4,4380,-2.1,"排班复核"],["S08","苏皖",2,3990,-5.2,"退租测算"],["S27","苏皖",3,4700,-1.4,"缩短晚班"],["N22","甬绍",5,4880,0.8,"控损试点"],["M04","闽南",1,5250,1.0,"保留观察"]]
milestones=[["A","沪杭／苏皖","区域负责人","两周修复试点","12店日店均较第0周 +5%","5月15日"],["B","试点门店","商品负责人","晚间分时补货","晚档每百单损耗降至 ≤21元","5月19日"],["C","H19／S08","拓展负责人","提交退租或保留选择","保留情景现金贡献不低于退出","5月20日"]]
gm=lambda n:sum(x[n]*x[n+2]/100 for x in items)/(apr if n==1 else mar)
assert sum(x[2] for x in regions)==apr and sum(x[3] for x in regions)==plan and sum(x[4] for x in regions)==mar
assert sum(x[1] for x in regions)==shops and sum(x[1] for x in items)==apr and sum(x[2] for x in items)==mar
assert sum(x[1] for x in hours)==402 and sum(x[2] for x in hours)==66
assert [sum(x[n] for x in cohorts) for n in range(2,6)]==[mar,apr,mar_days,store_days]
source={"case":"岸线鲜食｜2026年4月华东经营复盘","status":"全量合成，虚构机构和门店；仅用于展示","money_unit":"万元人民币","store_days":"营业店日；日店均 = 营业额人民币 / 营业店日","time":"2026-04; 本期30天，2026-03为31天","monthly":[{"month":k,"revenue_per_open_store_day":v} for k,v in zip(months,series)],"headline":{"april_revenue":apr,"mar_revenue":mar,"apr_budget":plan,"apr_2025_revenue":ly,"ending_open_stores":shops,"apr_store_days":store_days,"mar_store_days":mar_days},"regional_columns":["区域","期末营业门店","4月","4月指标","3月"],"regional":regions,"cohort_columns":["组别","门店","3月营业额","4月营业额","3月营业店日","4月营业店日"],"cohorts":cohorts,"item_columns":["品类","4月额","3月额","4月毛利率%","3月毛利率%"],"items":items,"intraday_columns":["段","订单_千笔","损耗_千元"],"intraday":hours,"store_triage_columns":["门店","区域","距续租月数","4月日店均_元","门店现金贡献率_pct","下轮动作"],"store_triage":stores,"action_register":milestones}
(p/"经营案例数据.json").write_text(json.dumps(source,ensure_ascii=False,indent=2),encoding="utf-8")
with (p/"经营案例数据.csv").open("w",encoding="utf-8-sig",newline="") as fo:
    w=csv.writer(fo)
    for h,rows in [("区域",regions),("存量与流动",cohorts),("品类",items),("时段",hours),("应对候选",stores),("时序",list(zip(months,series)))]:
        w.writerow([h]);w.writerows(rows);w.writerow([])
def u(n):return Inches(n/120)
def rgb(h):return RGBColor.from_string(h.lstrip("#"))
def sh(s,x,y,w,h,c,stroke=None):
    o=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,u(x),u(y),u(w),u(h));o.fill.solid();o.fill.fore_color.rgb=rgb(c)
    if stroke:o.line.color.rgb=rgb(stroke);o.line.width=Pt(.6)
    else:o.line.fill.background()
    for v in o._element.xpath("./p:style"):v.getparent().remove(v)
    return o
def t(s,txt,x,y,w,h,z=24,c=deep,weight=False,font=None,a="l"):
    o=s.shapes.add_textbox(u(x),u(y),u(w),u(h));o.name=txt.replace("\n"," ")[:150]; f=o.text_frame
    f.margin_left=f.margin_right=f.margin_top=f.margin_bottom=Pt(0); f.word_wrap=True; f.vertical_anchor=MSO_ANCHOR.MIDDLE
    for i,ln in enumerate(txt.split("\n")):
        para=f.paragraphs[0] if i==0 else f.add_paragraph();para.alignment={"l":PP_ALIGN.LEFT,"c":PP_ALIGN.CENTER,"r":PP_ALIGN.RIGHT}[a]
        run=para.add_run();run.text=ln;run.font.name=font or "Microsoft YaHei";run.font.size=Pt(z*.60);run.font.bold=weight;run.font.color.rgb=rgb(c)
    return o
def step(s,y,text,c=teal):sh(s,72,y,6,22,c);t(s,text,88,y-6,1440,34,21,c,True)
def h(s,txt,x,y,w=900):t(s,txt,x,y,w,40,25,deep,True)
def deck(n,sect,title,kicker,d=False):
    s=P.slides.add_slide(P.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=rgb(dark if d else paper)
    cc="#C5E2D5" if d else muted; fg=white if d else deep
    t(s,"SHORELINE  /  REGIONAL OPERATIONS",72,35,650,24,14,cc,True,"Arial")
    t(s,"岸线鲜食   /   华东区域   /   2026·04",812,35,716,24,17,cc,False,a="r")
    sh(s,72,73,1456,1,"#42636A" if d else line)
    t(s,sect,72,86,1300,28,17,"#A4D7C4" if d else teal,True)
    t(s,title,72,121,1456,78,53,fg,True)
    t(s,kicker,76,206,1448,54,24,cc)
    sh(s,72,839,1456,1,"#42636A" if d else line)
    t(s,"岸线鲜食 · 华东经营复盘",74,852,850,22,15,cc,False)
    t(s,f"Jee吉吉     {n:02d} / 09",1193,852,335,22,15,cc,True,a="r")
    return s
def notes(s,x):s.notes_slide.notes_text_frame.text=x+"\n数据：随稿《经营案例数据.json》，全部虚构，仅作案例。"
def rules(s,x,y,w):sh(s,x,y,w,1,line)
def tbl(s,x,y,widths,headers,rows,sizes=None,hi=(),row_h=54):
    tot=sum(widths);sh(s,x,y,tot,43,deep)
    A=x
    for j,(wi,head) in enumerate(zip(widths,headers)):
        t(s,head,A+12,y,wi-24,43,18,white,True,a="l" if j==0 else "c");A+=wi
    for i,row in enumerate(rows):
        Y=y+43+i*row_h; sh(s,x,Y,tot,row_h,light if i in hi else ("#FDFDF8" if i%2==0 else "#EAEFEB"))
        A=x
        for j,(wi,value) in enumerate(zip(widths,row)):
            v=str(value); t(s,v,A+12,Y+1,wi-24,row_h-2,(sizes[j] if sizes else 20),rust if v.startswith("−") else deep,j==0 or i in hi,a="l" if j==0 else "c");A+=wi
def legend(s,items,x,y):
    for name,col in items:sh(s,x,y+7,36,6,col);t(s,name,x+46,y,142,24,17,muted);x+=185
def chart(s,kind,x,y,w,h,cats,seq,lo,hi,step=None,lab=18):
    D=CategoryChartData(); D.categories=cats
    for nm,values,cc in seq:D.add_series(nm,values)
    c=s.shapes.add_chart(kind,u(x),u(y),u(w),u(h),D).chart
    c.has_legend=False;c.has_title=False
    ca=c.category_axis;va=c.value_axis
    for ax in (ca,va):
        ax.tick_labels.font.name="Microsoft YaHei";ax.tick_labels.font.size=Pt(lab*.6);ax.tick_labels.font.color.rgb=rgb(muted)
        ax.format.line.color.rgb=rgb(line);ax.format.line.width=Pt(.55)
    va.minimum_scale=lo;va.maximum_scale=hi
    if step: va.major_unit=step
    va.has_major_gridlines=False
    if kind==XL_CHART_TYPE.LINE_MARKERS:
        for ser,(_,values,col) in zip(c.series,seq):
            ser.format.line.color.rgb=rgb(col);ser.format.line.width=Pt(2.8 if col==teal else 1.4)
            ser.marker.style=XL_MARKER_STYLE.CIRCLE;ser.marker.size=4;ser.marker.format.fill.solid();ser.marker.format.fill.fore_color.rgb=rgb(col);ser.marker.format.line.color.rgb=rgb(col)
    else:
        c.plots[0].gap_width=66 if len(seq)>1 else 92
        for ser,(_,values,col) in zip(c.series,seq):
            ser.format.fill.solid();ser.format.fill.fore_color.rgb=rgb(col);ser.format.line.fill.background()
    for el in [c._element,c._element.chart.plotArea]:
        prop=OxmlElement("c:spPr");prop.append(OxmlElement("a:noFill"));el.append(prop)
    return c
# 1 / board summary
s=deck(1,"00  /  结果与决策","营业额回升，但缺口集中在沪杭和苏皖","4月区域月会  ｜  先把资源投向店效修复，再决策两家续租。",True)
kpis=[(f"{apr:,}","营业额 · 万元",f"较3月 +{(apr/mar-1)*100:.1f}%  /  同比 +{(apr/ly-1)*100:.1f}%"),(f"{apr/plan*100:.1f}%","月度目标达成","计划 1,960万元  /  尚差 40万"),(f"{apr/store_days*1e4:,.0f}","日店均 · 元",f"3月 {mar/mar_days*1e4:,.0f}元  /  环比 +{(apr/store_days/(mar/mar_days)-1)*100:.1f}%"),(f"{gm(1)*100:.1f}%","综合毛利率",f"3月 {gm(2)*100:.1f}%  /  {((gm(1)-gm(2))*100):.1f}个百分点")]
for i,(v,l,desc) in enumerate(kpis):
    x=74+i*366
    if i:sh(s,x-10,292,1,145,"#42636A")
    t(s,l,x,283,350,36,18,"#AAD5C5",True);t(s,v,x,325,350,75,61,white,True,"Arial")
    t(s,desc,x,409,350,35,17,"#D1DDD8")
sh(s,72,471,1456,1,"#42636A")
t(s,"30 / 40",74,516,422,107,78,"#EAC278",True,"Arial")
t(s,"万元区域缺口，来自沪杭和苏皖",81,632,500,49,24,white,True)
t(s,"先启动12店两周日店均试点；续租判断独立核现金贡献。",81,693,540,75,23,"#D1DDD8")
for j,(tag,topic,detail) in enumerate([("01","优先投放","沪杭／苏皖试点；以同店同星期为对照"),("02","收紧损耗","先做晚档分时补货，不全面减SKU"),("03","单独拍板","H19、S08分别交退出／保留的测算")]):
    y=511+j*91
    t(s,tag,671,y,55,46,23,"#EAC278",True,"Arial");t(s,topic,739,y,197,46,26,white,True)
    t(s,detail,926,y,589,46,22,"#D1DDD8");sh(s,669,y+56,849,1,"#42636A")
notes(s,"1,920万元为四区域合计；1,960万元为月预算。营业额较3月增加70万元，沪杭−20、苏皖−10、甬绍−10、闽南0为预算偏差。日店均分母为当月实际营业店日。")
# 2 / monthly trend
s=deck(2,"01  /  经营恢复","日店均回到6,095元，仍未越过去冬高点","近12个月每营业店日营业额｜元／店日。以每月实际营业店日为分母。")
h(s,"日店均：2月见底后连续修复",78,282,950)
chart(s,XL_CHART_TYPE.LINE_MARKERS,76,332,1092,377,months,[("实际",series,teal)],5000,6600,400,16)
for i,(m,v,sub) in enumerate([("2025·12","6,310","近12月高点"),("2026·02","5,485","期内低点"),("2026·04","6,095","较2月 +11.1%")]):
    y=314+i*122;sh(s,1198,y,320,107,light if i==2 else "#E7EBE5")
    t(s,m,1214,y+6,284,22,16,muted,True,"Arial");t(s,v,1214,y+28,160,57,42,deep,True,"Arial")
    t(s,sub,1357,y+40,154,33,17,teal if i==2 else muted,True)
step(s,761,"经营动作：5月先维持本月修复节奏，用试点同店日店均验证，不把春节月份当常态基准。")
notes(s,"4月6095.238元、3月5745.342元。4月较2月增长约11.1%；较2025年12月仍低214.762元。月趋势原值在数据的 monthly 中。")
# 3 / regions
s=deck(3,"02  /  区域差距","沪杭、苏皖贡献了75%的目标缺口","总缺口40万元。闽南达到月目标，但4月营业额仍比3月少2万元。")
h(s,"实际与目标｜万元",78,279,580)
vals=[v[2]/v[3]*100 for v in regions]
chart(s,XL_CHART_TYPE.COLUMN_CLUSTERED,75,330,575,353,[r[0] for r in regions],[("实际",[r[2] for r in regions],teal),("目标",[r[3] for r in regions],"#94AAA8")],0,800,200,18)
legend(s,[("实际",teal),("目标","#94AAA8")],85,695)
h(s,"四区原值｜万元",687,276,815)
rr=[[a,b,c,d,f"−{d-c}" if c<d else "0",f"{c/e-1:+.1%}"] for a,b,c,d,e in regions]
tbl(s,688,334,[140,128,127,127,140,164],["区域","营业门店","4月实际","4月目标","差额","环比"],rr,hi=(0,1),row_h=61)
t(s,"沪杭优先：单区比预算少20万元，占区域总缺口50%。",699,645,813,42,22,rust,True)
step(s,760,"资源排序：沪杭和苏皖先做12店试点；甬绍继续按周追10万元缺口，闽南保留标准动作。")
notes(s,"预算完成率取实际/预算（沪杭97.14%、苏皖98%、甬绍97.62%、闽南100%）。实际与预算柱从零起，达成与缺口以右侧同序表为准。")
# 4 / contribution bridge
s=deck(4,"03  /  营业额桥","存量门店和新店增量，都先填补了退出缺口","3月至4月净增70万元。跨两期均营业的100家店增加100万元，新营业8家带来80万元。")
h(s,"月营业额贡献桥｜万元",76,280,980)
cats=["3月实际","存量门店","4月新店","仅3月营业","4月实际"]; base=[0,1850,1950,1920,0]
c=chart(s,XL_CHART_TYPE.COLUMN_STACKED,73,344,1006,351,cats,[("悬浮底座",base,"#F4F3ED"),("增量",[0,100,80,0,0],teal),("退出",[0,0,0,110,0],rust),("月实际",[1850,0,0,0,1920],deep)],1600,2100,100,17)
c.series[0].format.fill.background();c.series[0].format.line.fill.background()
t(s,"+100 / +80 / −110",1150,332,364,75,40,deep,True,"Arial")
t(s,"万元",1151,407,140,29,19,muted)
rules(s,1149,451,369)
t(s,"70万元净增中，没有任何一项可单独解释整月变化。",1150,480,365,98,23,deep,True)
t(s,"店效、开闭店各用相同门店口径与营业店日对照，下页展开。",1150,592,369,124,20,muted)
step(s,772,"拆分核对：1,850 + 100 + 80 − 110 = 1,920万元。")
notes(s,"原生堆积柱使用悬浮底座呈现贡献桥；右侧算式为独立文字。改数需同步调整底座、增量／退出与总量；分组只表示算术构成，不能解读为因果。")
# 5 / cohort
s=deck(5,"04  /  门店效率","存量日店均提高9.3%，新店仍比存量低13.0%","分开看跨两期持续营业的100家与4月新营业的8家，避免把开店天数误读成店况。")
h(s,"日店均｜元／店日",72,281,770)
c=chart(s,XL_CHART_TYPE.COLUMN_CLUSTERED,78,350,760,340,["存量 3月","存量 4月","4月新门店"],[("元／店日",[1740/3100*1e4,1840/3000*1e4,80/150*1e4],teal)],0,7000,1000,18)
h(s,"门店组拆分｜营业额万元／营业店日",889,281,626)
tbl(s,883,337,[240,143,133,130],["组别","门店","4月营业额","营业店日"],[[a,b,d,f] for a,b,_,d,_,f in cohorts if f],sizes=[22,22,22,20],hi=(1,),row_h=67)
rules(s,888,538,626)
t(s,"1,840万 / 3,000店日",892,552,616,46,27,deep,True,"Arial")
t(s,"存量门店平均6,133元／日。新店贡献80万营业额，但平均5,333元／日。",892,603,614,87,22,muted)
step(s,765,"经营动作：新店按首14日与第15–30日独立追踪，既检查订单也检查开门时段。")
notes(s,"存量日店均：1840万/3000=6133元，对比1740万/3100=5613元。新店80万/150=5333元，较存量低13.043%。4月分组不含仅3月营业的门店。")
# 6 / mix & margin
s=deck(6,"05  /  商品毛利","饮品营业额增加28万元，但毛利率下滑2个百分点","区域综合毛利率从3月59.3%降至4月58.7%；鲜食主餐仍贡献42.6%的营业额。")
h(s,"4月营业额结构｜万元",76,276,620)
c=chart(s,XL_CHART_TYPE.BAR_CLUSTERED,76,332,643,374,[x[0] for x in items[::-1]],[("4月营业额",[x[1] for x in items[::-1]],teal)],0,900,200,19)
h(s,"五类经营明细",752,276,772)
r=[[nm,f"{a:,}",f"{a-b:+}",f"{u}%",f"{v}%",f"−{v-u}" if u<v else "0"] for nm,a,b,u,v in items]
tbl(s,746,338,[156,124,122,122,122,122],["品类","4月额","额环比","4月毛率","3月毛率","变动·pp"],r,hi=(1,),row_h=56)
t(s,"按4月饮品规模，2个百分点对应9.2万元毛利差。",751,673,760,50,22,rust,True)
step(s,768,"经营动作：只把午晚档的现制饮品送入成本核查，分开核配方、促销让利和弃单损耗。")
notes(s,"GM=∑(各品类营业额×其毛利率)/总营业额。4月1126.75/1920=58.685%；3月按各品类3月原值复算。饮品9.2万元为固定4月营业额下的2个百分点差异，非因果。")
# 7 / dayparts
s=deck(7,"06  /  分时补货","20点后每百单损耗27.3元，是午高峰的近2倍","晚档订单只占8.2%，发生了13.6%的报损金额。减少夜间批量，不减午间供给。")
h(s,"每百单报损｜元",75,280,880)
dr=[round(w/o*100,1) for _,o,w in hours]
c=chart(s,XL_CHART_TYPE.COLUMN_CLUSTERED,72,339,853,348,[x[0] for x in hours],[("元／百单",dr,teal)],0,32,8,18)
try:
    point=c.series[0].points[-1];point.format.fill.solid();point.format.fill.fore_color.rgb=rgb(rust);point.format.line.fill.background()
except (IndexError,AttributeError):pass
h(s,"时段原值",962,281,543)
rt=[[k,f"{o}k",f"{w}",f"{w/o*100:.1f}"] for k,o,w in hours]
tbl(s,964,337,[143,119,144,143],["时段","订单","报损·千元","元／百单"],rt,hi=(4,),row_h=55)
step(s,762,"经营动作：晚档改为小批补货；同时保持缺货率不高于基线，周复核“售罄＋报损”。")
notes(s,"每百单报损=（损耗千元÷订单千笔）×100。20–22时段9千元/33千笔=27.273元/百单；10–14时段24/174×100=13.793元/百单。两项不构成补货策略的因果证据。")
# 8 / store specific
s=deck(8,"07  /  门店分诊","H19和S08先做退租测算，其余门店不一刀切","两店同时满足现金贡献率低于−4%、续租窗口≤3个月。现阶段提交两种情景测算，不直接关店。")
h(s,"六家待观察门店｜只做本轮分诊",72,277,1054)
table_rows=[[k,ar,r,f"{rps:,}",f"{g:+.1f}%",a] for k,ar,r,rps,g,a in stores]
tbl(s,73,336,[130,145,141,190,183,240],["门店","区域","距续租·月","日店均·元","现金贡献率","本轮动作"],table_rows,hi=(0,2),row_h=49)
sh(s,1132,333,387,368,light)
t(s,"决策条件",1153,354,344,56,37,deep,True)
t(s,"① 保留情景下一步能否停止现金消耗；\n② 退出一次性赔付和可回收资产；\n③ 重回正现金需要的日店均。",1156,425,338,170,23,muted)
t(s,"三项必须同一测算周期。",1156,617,338,46,20,teal,True)
step(s,766,"同步安排：两家续租先看情景，另外四家按各自问题验证；新店样本不混入口径。")
notes(s,"现金贡献率为合成门店样例指标，指该门店口径的经营现金贡献/营业额。H19和S08只是进入财务测算；无授权的关店或退租操作。")
# 9 / decision
s=deck(9,"08  /  下月经营承诺","5月先跑三件事，用两周可验指标决定是否扩","会议只拍资源、负责人和判停条件。指标不足以支持扩店时，不追加投入。",True)
hdr=[("对象",73,220),("负责人",298,200),("动作",506,284),("验收门槛",800,500),("复核",1313,199)]
for label,x,ww in hdr:t(s,label,x,280,ww,38,17,"#A6D5C1",True)
for i,(code,target,leader,act,barrier,due) in enumerate(milestones):
    y=335+i*116; sh(s,72,y,1456,1,"#42636A")
    t(s,target,75,y+11,218,88,24,white,True);t(s,leader,298,y+11,203,88,22,"#D1DDD8")
    t(s,act,506,y+11,285,88,24,white,True);t(s,barrier,800,y+11,494,88,23,"#D1DDD8")
    t(s,due,1310,y+11,209,88,24,"#EAC278",True)
sh(s,72,690,1456,1,"#42636A")
t(s,"先批准12店试点，不先追加预算。",73,714,1445,65,35,white,True)
notes(s,"两周试点需一致的门店样本和可比星期，不对新店与存量混算。另监控晚档缺货率。H19和S08分别出具现金情景；5月20日仅提交供区域负责人决策。")
if len(P.slides)!=9:raise RuntimeError("Wrong slide count")
P.save(p/"岸线鲜食_华东区域经营复盘_2026年04月.pptx")
print("Built 9 slides; original synthetic data reconciled to the deck.")
