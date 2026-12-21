"""Editable line and part-to-whole marks for a previously approved slide composition.

Geometry is native Office chart XML. The caller supplies verified values, physical
bounds in EMU, and the actual palette read from the visual. No project presets.
"""
from math import isfinite
import re
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE as Type, XL_MARKER_STYLE
from pptx.util import Pt
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn


def _rgb(code):
    if not isinstance(code, str) or not re.fullmatch(r'[a-fA-F0-9]{6}', code):
        raise ValueError('Supply each ink as six hex digits.')
    return RGBColor.from_string(code.upper())


def _data(name, labels, values, ring=False, bounds=None):
    if not isinstance(name, str) or not name.strip():
        raise ValueError('Name the measure and unit.')
    if len(values) != len(labels) or not 2 <= len(values):
        raise ValueError('Provide two or more one-to-one observations.')
    if not all(isinstance(v, str) and v.strip() for v in labels) or len(set(labels)) != len(labels):
        raise ValueError('Use unique, explicit category names.')
    if not all(type(v) in (int, float) and isfinite(v) for v in values):
        raise ValueError('Resolve missing and nonfinite observations before plotting.')
    if ring and (any(v <= 0 for v in values) or len(values) > 5):
        raise ValueError('Use 2–5 positive parts. For signed changes use a shared baseline.')
    if not ring:
        if bounds is None or len(bounds) != 2 or not all(isfinite(n) for n in bounds):
            raise ValueError('Give the actual shared scale.')
        if not (bounds[0] < bounds[1] and bounds[0] <= min(values) <= max(values) <= bounds[1]):
            raise ValueError('Scale would hide a point. Recompose before editing.')
    data = CategoryChartData()
    data.categories = list(labels)
    data.add_series(name, list(values))
    return data


def _child(node, tag, before=()):
    part = node.find(qn(tag))
    if part is None:
        part = OxmlElement(tag)
        marker = next((z for z in node if z.tag in {qn(t) for t in before}), None)
        if marker is None:
            node.append(part)
        else:
            node.insert(node.index(marker), part)
    return part


def _prepare(slide, box, kind, data, name):
    if len(box) != 4 or min(box[:2]) < 0 or min(box[2:]) <= 0:
        raise ValueError('Supply a real plot rectangle in EMU.')
    obj = slide.shapes.add_chart(kind, *box, data)
    obj.name = name
    chart = obj.chart
    chart.has_title = chart.has_legend = False
    for el in (chart._chartSpace, chart._chartSpace.chart.plotArea):
        sp = _child(el, 'c:spPr', ('c:txPr','c:externalData','c:printSettings','c:extLst'))
        _child(sp, 'a:noFill', ('a:ln',))
        _child(_child(sp, 'a:ln'), 'a:noFill')
    return obj


def trend(slide, box, labels, values, *, name, bounds, ink, point, stroke=5, dot=14, expected_periods=None):
    """Consecutive, equally spaced periods. Place readable labels after rendering."""
    if expected_periods is not None:
        labels = list(labels)
        if isinstance(expected_periods, str) or labels != list(expected_periods):
            raise ValueError("Labels must match the complete ordered periods")
    line, center = _rgb(ink), _rgb(point)
    if not (0 < stroke <= 24 and type(dot) is int and 2 <= dot <= 72):
        raise ValueError('Check line and marker sizes in points.')
    data = _data(name, labels, values, bounds=bounds)
    ob = _prepare(slide, box, Type.LINE_MARKERS, data, name)
    ch = ob.chart
    for ax in (ch.category_axis, ch.value_axis):
        ax.visible = False
        ax.has_major_gridlines = ax.has_minor_gridlines = False
    ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = bounds
    series = ch.series[0]
    series.smooth = False
    series.format.line.color.rgb = line
    series.format.line.width = Pt(stroke)
    m = series.marker
    m.style = XL_MARKER_STYLE.CIRCLE
    m.size = dot
    m.format.fill.solid()
    m.format.fill.fore_color.rgb = center
    m.format.line.color.rgb = line
    m.format.line.width = Pt(max(1, stroke * .56))
    return ob


def composition(slide, box, labels, values, *, name, inks, paper, hole=55, start=0, gap=1.5):
    """Non-overlapping complete parts in reading order. Zero starts at twelve o'clock."""
    data = _data(name, labels, values, ring=True)
    colors = [_rgb(c) for c in inks]
    border = _rgb(paper)
    if len(set(colors)) != len(values) or len(colors) != len(values):
        raise ValueError('Provide a distinct colour per part and repeat the category names in text.')
    if type(hole) is not int or not 10 <= hole <= 80 or type(start) is not int or not 0 <= start < 360 or not 0 <= gap <= 8:
        raise ValueError('Check hole percentage, rotation in degrees and separator width.')
    obj = _prepare(slide, box, Type.DOUGHNUT, data, name)
    chart = obj.chart
    node = chart.plots[0]._element
    _child(node,'c:firstSliceAng',('c:holeSize','c:extLst')).set('val',str(start))
    _child(node,'c:holeSize',('c:extLst',)).set('val',str(hole))
    for part, rgb in zip(chart.series[0].points, colors):
        part.format.fill.solid()
        part.format.fill.fore_color.rgb = rgb
        if gap:
            part.format.line.color.rgb = border
            part.format.line.width = Pt(gap)
        else:
            part.format.line.fill.background()
    return obj


def revise(obj, values):
    """Value-only edit on a copy. Caller rebinds all external labels and narrative."""
    ch = obj.chart
    if ch.chart_type not in (Type.DOUGHNUT, Type.LINE_MARKERS, Type.LINE) or len(ch.series)!=1:
        raise ValueError('Only use on a single line or a single complete ring.')
    ring = ch.chart_type == Type.DOUGHNUT
    bounds = None if ring else (ch.value_axis.minimum_scale, ch.value_axis.maximum_scale)
    labels = [str(c.label) for c in ch.plots[0].categories]
    ch.replace_data(_data(ch.series[0].name, labels, values, ring, bounds))
