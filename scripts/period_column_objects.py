"""Turn one period_columns figure into editable native_pptx text and rectangles."""
from xml.etree import ElementTree as ET

from visual_evidence_contract import _width, svg


def objects(spec, *, prefix, x, y, width):
    """Return native primitive operations in slide pixels. Rebuild from source after data edits."""
    if spec.get("label_mode") != "period_columns":
        raise ValueError("native conversion requires period_columns")
    if not prefix or width <= 0:
        raise ValueError("provide a figure prefix and a positive width")
    root = ET.fromstring(svg(spec))
    scale = width / float(root.get("width"))
    ops = []
    for node in root[0]:
        kind = node.tag.rsplit("}", 1)[-1]
        key = f"{prefix}-{kind}-{len(ops)+1}"
        a = node.attrib
        if kind == "text":
            size = float(a["font-size"])
            sample = "100.0%" if node.text.endswith("%") and a["text-anchor"] == "middle" else node.text
            span = max(_width(node.text, size), _width(sample, size)) + 4
            left = float(a["x"]) - {"middle": span / 2, "end": span, "start": 0}[a["text-anchor"]]
            ops.append(dict(id=key, kind="text", text=node.text, single_line=True,
                            x=x+left*scale, y=y+(float(a["y"])-size*1.08)*scale,
                            w=span*scale, h=size*scale*1.5, size=size*scale,
                            bold=int(a["font-weight"]) >= 600, color=a["fill"],
                            align={"middle": "center", "end": "right", "start": "left"}[a["text-anchor"]]))
        elif kind == "line":
            if a["y1"] != a["y2"]:
                raise ValueError("this adapter supports horizontal rules only")
            thickness = float(a["stroke-width"])
            ops.append(dict(id=key, kind="rect", x=x+float(a["x1"])*scale,
                            y=y+(float(a["y1"])-thickness/2)*scale,
                            w=(float(a["x2"])-float(a["x1"]))*scale,
                            h=thickness*scale, color=a["stroke"]))
        elif kind == "rect":
            if float(a["width"]) > 0:
                ops.append(dict(id=key, kind="rect", x=x+float(a["x"])*scale,
                                y=y+float(a["y"])*scale, w=float(a["width"])*scale,
                                h=float(a["height"])*scale, color=a["fill"]))
        else:
            raise ValueError(f"unhandled figure element: {kind}")
    return ops
