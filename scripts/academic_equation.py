"""Insert editable Office math into a dedicated python-pptx text box."""

from copy import deepcopy

from lxml import etree
from pptx.oxml.ns import qn


MATH = "http://schemas.openxmlformats.org/officeDocument/2006/math"
DRAWING_2010 = "http://schemas.microsoft.com/office/drawing/2010/main"


def set_equation(shape, omath):
    """Replace one empty paragraph with one native inline or display equation."""
    if not shape.has_text_frame:
        raise ValueError("Choose a dedicated text box with an empty paragraph.")
    paragraphs = shape.text_frame.paragraphs
    if len(paragraphs) != 1:
        raise ValueError("Expected a single empty paragraph.")
    paragraph = paragraphs[0]._p
    if any(node.tag not in {qn("a:pPr"), qn("a:endParaRPr")} for node in paragraph):
        raise ValueError("The destination paragraph already contains content.")
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    equation = etree.fromstring(omath, parser) if isinstance(omath, (str, bytes)) else deepcopy(omath)
    if equation.tag not in {f"{{{MATH}}}oMath", f"{{{MATH}}}oMathPara"}:
        raise ValueError("Supply an Office Math equation or math paragraph.")
    wrapper = etree.Element(f"{{{DRAWING_2010}}}m", nsmap={"a14": DRAWING_2010})
    wrapper.append(equation)
    ending = paragraph.find(qn("a:endParaRPr"))
    paragraph.insert(paragraph.index(ending) if ending is not None else len(paragraph), wrapper)
