"""Explicitly restyle imported native charts, retaining their original data.

Called only for a source fragment that requests chart_style. This does not select
colors or infer a chart's business meaning; the page designer declares those.
"""
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Pt
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

def _walk(shapes):
    for s in shapes:
        yield s
        if s.shape_type==6:yield from _walk(s.shapes)

def _snapshot(chart):return [(s.name,tuple(s.values)) for s in chart.series]

def restyle_imported_charts(pptx,requests):
    if not requests:return []
    prs=Presentation(pptx);receipts=[]
    for request in requests:
        slides=[s for s in prs.slides if s._element.find(qn('p:cSld')).get('name')==request['page_id']]
        if len(slides)!=1:raise ValueError('Imported chart style page is ambiguous')
        prefix=request['component_id']+'--';style=request['style'];charts=[s for s in _walk(slides[0].shapes) if s.has_chart and s.name.startswith(prefix)]
        if not charts:raise ValueError('No imported native chart matches requested style')
        for shape in charts:
            chart=shape.chart;before=_snapshot(chart);chart.has_legend=style.get('legend',False)
            for axis in (chart.category_axis,chart.value_axis):
                axis.tick_labels.font.name=style.get('font','Microsoft YaHei')
                axis.tick_labels.font.size=Pt(style.get('axis_font_size',14))
                axis.tick_labels.font.color.rgb=RGBColor.from_string(style.get('label_color','#53676A').lstrip('#'))
                axis.has_major_gridlines=False;axis.has_minor_gridlines=False
            for key,attr in [('value_min','minimum_scale'),('value_max','maximum_scale')]:
                if key in style:setattr(chart.value_axis,attr,style[key])
            for series in chart.series:
                if series.name not in style.get('colors',{}):continue
                series.format.fill.solid();series.format.fill.fore_color.rgb=RGBColor.from_string(style['colors'][series.name].lstrip('#'))
                series.invert_if_negative=False
                labels=series._element.get_or_add_dLbls()
                for child in list(labels):labels.remove(child)
                nf=OxmlElement('c:numFmt');nf.set('formatCode',('-#,##0;-#,##0;' if series.name in style.get('negative_series',[]) else '#,##0;-#,##0;'));nf.set('sourceLinked','0');labels.append(nf)
                tx=OxmlElement('c:txPr');tx.append(OxmlElement('a:bodyPr'));tx.append(OxmlElement('a:lstStyle'));p=OxmlElement('a:p');pp=OxmlElement('a:pPr');rp=OxmlElement('a:defRPr');rp.set('sz',str(round(style.get('label_font_size',16)*100)));rp.set('b','1');fill=OxmlElement('a:solidFill');col=OxmlElement('a:srgbClr');col.set('val',style.get('data_label_color','#FFFFFF').lstrip('#'));fill.append(col);rp.append(fill)
                for tag in ('latin','ea'):font=OxmlElement('a:'+tag);font.set('typeface',style.get('font','Microsoft YaHei'));rp.append(font)
                pp.append(rp);p.append(pp);tx.append(p);labels.append(tx)
                pos=OxmlElement('c:dLblPos');pos.set('val','ctr');labels.append(pos)
                for name,value in [('showLegendKey','0'),('showVal','1'),('showCatName','0'),('showSerName','0'),('showPercent','0'),('showBubbleSize','0')]:node=OxmlElement('c:'+name);node.set('val',value);labels.append(node)
            if _snapshot(chart)!=before:raise ValueError('Chart style altered original observations')
            receipts.append({'page_id':request['page_id'],'shape':shape.name,'status':'styled','observations_unchanged':True,'visual_acceptance':'actual Office render required'})
    prs.save(pptx)
    return receipts
