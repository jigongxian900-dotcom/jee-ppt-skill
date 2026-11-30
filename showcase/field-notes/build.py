from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.chart import XL_CHART_TYPE,XL_LEGEND_POSITION
from pptx.chart.data import CategoryChartData
from pptx.enum.text import MSO_ANCHOR
import json, random, math, sys
from playwright.sync_api import sync_playwright
d=Path(sys.argv[1]);d.mkdir(exist_ok=True)
source=dict(title="Let the marsh",title2="fill back in.",subtitle="FIELD NOTES  /  07",values=[39,58,72],labels=["NORTH","CENTER","SOUTH"],evidence="VEGETATION COVER / %",footer="Fictional field trial • 3 transects • month 6")
(d/"source.json").write_text(json.dumps(source,ensure_ascii=False,indent=2),encoding="utf-8")
W,H=1600,900
dark="#122D28";cream="#EDE8CF";gold="#DBA54C";muted="#BCCBAB"
rng=random.Random(43); tex=Image.new("RGB",(800,900),dark);tx=ImageDraw.Draw(tex)
for yy in range(900):
    for xx in range(800):
        shade=int(5*math.sin(xx/210)+3*math.cos(yy/93)+rng.random()*5)
        tx.point((xx,yy),fill=(18+shade,45+shade,40+shade))
for i in range(42):
    ph=rng.random()*5
    coords=[(x, int(80+i*18+24*math.sin(x/140+ph)+13*math.sin(x/55+ph))) for x in range(0,800,5)]
    tx.line(coords,fill=(39,71,56),width=1)
tex.save(d/"terrain.png")
serif="C:/Windows/Fonts/georgia.ttf"; sans="C:/Windows/Fonts/arial.ttf"
def font(f,z):return ImageFont.truetype(f,z)
im=Image.new("RGB",(W,H),dark); im.paste(tex,(800,0)); p=ImageDraw.Draw(im)
def txt(x,y,t,z,c=cream,f=sans):p.text((x,y),t,font=font(f,z),fill=c,anchor="lt")
def line(x1,y1,x2,y2,c):p.line((x1,y1,x2,y2),fill=c,width=2)
txt(80,78,source["subtitle"],26,gold);line(80,125,1520,125,"#587365")
txt(80,206,source["title"],111,cream,serif);txt(80,334,source["title2"],111,cream,serif)
txt(80,590,"ONE FIELD",22,gold);txt(80,632,"Three transects. One survey.",35)
txt(855,197,source["evidence"],24,gold)
for i,(label,v) in enumerate(zip(source["labels"],source["values"])):
    y=295+i*115
    txt(855,y,label,19,muted);p.rectangle((1000,y+1,1000+v*6.0,y+29),fill=gold);txt(1470,y-6,str(v),31)
line(80,805,1520,805,"#587365");txt(80,827,source["footer"],22,muted)
im.save(d/"reference.png")
header='<meta charset=utf-8><style>*{box-sizing:border-box}body{margin:0;background:#122D28;color:#EDE8CF;font:22px Arial}main{width:1600px;height:900px;position:relative;background:url(terrain.png) right center/800px 900px no-repeat}main>*{position:absolute}.gold{color:#DBA54C}.muted{color:#BCCBAB}.rule{left:80px;width:1440px;height:2px;background:#587365}</style><main>'
def htext(t,x,y,z,css="",extra=""):
    return f'<span class="{css}" style="left:{x}px;top:{y}px;font-size:{z}px;{extra}">{t}</span>'
pieces=[header,htext(source["subtitle"],80,73,26,"gold"),'<i class=rule style=top:125px></i>',htext(source["title"],80,185,111,extra="font-family:Georgia"),
htext(source["title2"],80,313,111,extra="font-family:Georgia"),htext("ONE FIELD",80,586,22,"gold"),htext("Three transects. One survey.",80,625,35),
htext(source["evidence"],855,192,24,"gold")]
for i,(label,v) in enumerate(zip(source["labels"],source["values"])):
    y=295+i*115
    pieces.extend([htext(label,855,y-3,19,"muted"),f'<i style="left:1000px;top:{y+1}px;width:{v*6}px;height:29px;background:#DBA54C"></i>',htext(str(v),1470,y-12,31)])
pieces.extend(['<i class=rule style=top:805px></i>',htext(source["footer"],80,821,22,"muted"),"</main>"])
(d/"preview.html").write_text("".join(pieces),encoding="utf-8")
with sync_playwright() as w:
    b=w.chromium.launch(executable_path="C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",headless=True)
    page=b.new_page(viewport={"width":W,"height":H},device_scale_factor=1)
    page.goto((d/"preview.html").resolve().as_uri())
    page.screenshot(path=d/"html.png");b.close()
ppt=Presentation();ppt.slide_width=Inches(1600/120);ppt.slide_height=Inches(900/120)
s=ppt.slides.add_slide(ppt.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=RGBColor.from_string(dark[1:])
def u(n):return Inches(n/120)
def co(s):return RGBColor.from_string(s[1:])
s.shapes.add_picture(str(d/"terrain.png"),u(800),u(0),u(800),u(900))
def t(v,x,y,z,c=cream,f="Arial",w=720,h=None):
    o=s.shapes.add_textbox(u(x),u(y),u(w),u(h or z*1.7));o.name=v
    tf=o.text_frame;tf.margin_left=0;tf.margin_right=0;tf.margin_top=0;tf.margin_bottom=0;tf.vertical_anchor=MSO_ANCHOR.TOP
    p=tf.paragraphs[0]; run=p.add_run();run.text=v;run.font.name=f;run.font.size=Pt(z*.6);run.font.color.rgb=co(c)
    return o
def bar(x,y,w,h,c):
    o=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,u(x),u(y),u(w),u(h));o.fill.solid();o.fill.fore_color.rgb=co(c);o.line.fill.background();return o
t(source["subtitle"],80,72,26,gold);bar(80,125,1440,2,"#587365")
t(source["title"],80,185,111,f="Georgia");t(source["title2"],80,313,111,f="Georgia")
t("ONE FIELD",80,586,22,gold);t("Three transects. One survey.",80,625,35)
t(source["evidence"],855,192,24,gold,w=560)
from pptx.oxml.xmlchemy import OxmlElement
data=CategoryChartData();data.categories=list(reversed(source["labels"]));data.add_series("Vegetation cover (%)",list(reversed(source["values"])))
chart=s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED,u(982),u(233),u(518),u(388),data).chart
chart.has_legend=False;chart.has_title=False
chart.category_axis.visible=False;chart.value_axis.visible=False
chart.value_axis.minimum_scale=0;chart.value_axis.maximum_scale=80;chart.value_axis.has_major_gridlines=False
chart.plots[0].gap_width=295;chart.series[0].format.fill.solid();chart.series[0].format.fill.fore_color.rgb=co(gold)
chart.series[0].format.line.fill.background()
for ctag in ("c:plotArea","c:chartSpace"):
    area=chart._element if ctag=="c:chartSpace" else chart._element.chart.plotArea
    sp=OxmlElement("c:spPr");sp.append(OxmlElement("a:noFill"));area.append(sp)
for layout in chart._element.xpath(".//c:plotArea/c:layout"):
    for child in list(layout): layout.remove(child)
    manual=OxmlElement("c:manualLayout"); target=OxmlElement("c:layoutTarget");target.set("val","inner");manual.append(target)
    for k,v in (("xMode","edge"),("yMode","edge"),("wMode","factor"),("hMode","factor"),("x","0"),("y","0"),("w","1"),("h","1")):
        n=OxmlElement("c:"+k);n.set("val",v);manual.append(n)
    layout.append(manual)
for i,(label,v) in enumerate(zip(source["labels"],source["values"])):
    y=295+i*115;t(label,855,y-4,19,muted,w=140);t(str(v),1470,y-12,31,w=100)
bar(80,805,1440,2,"#587365");t(source["footer"],80,821,22,muted)
s.notes_slide.notes_text_frame.text="Synthetic data. No scientific outcome claimed. Data source: source.json. Value labels are separate editable shapes; if workbook values are edited, update the labels together."
ppt.save(d/"reconstructed.pptx")
