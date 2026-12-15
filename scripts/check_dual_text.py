"""Compare visible SVG text elements with native slide and table text in slide order.

Usage: python check_dual_text.py deck.html deck.pptx
Scope: one inline SVG per section and ungrouped or grouped native text/tables.
A pass does not prove glyph visibility, value accuracy, visual parity or chart linkage.
"""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import json
import posixpath
import sys
import xml.etree.ElementTree as ET
import zipfile


def compact(s):
    return "".join(s.split())


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pages = []
        self.section = False
        self.svg = 0
        self.parts = None

    def handle_starttag(self, tag, attrs):
        if tag == "section":
            if self.section:
                raise ValueError("nested section")
            self.section = True
            self.pages.append([])
        if self.section and tag == "svg":
            self.svg += 1
        if self.svg and tag == "text":
            self.parts = []

    def handle_data(self, s):
        if self.parts is not None:
            self.parts.append(s)

    def handle_endtag(self, tag):
        if tag == "text" and self.parts is not None:
            text = compact("".join(self.parts))
            if text:
                self.pages[-1].append(text)
            self.parts = None
        if tag == "svg" and self.svg:
            self.svg -= 1
        if tag == "section":
            self.section = False


def native(z):
    rels = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
    links = {k.get("Id"): k.get("Target") for k in rels if k.get("Type", "").endswith("/slide")}
    deck = ET.fromstring(z.read("ppt/presentation.xml"))
    for sid in deck.findall("./{*}sldIdLst/{*}sldId"):
        rid = next(v for k, v in sid.attrib.items() if k.endswith("}id"))
        path = posixpath.normpath(posixpath.join("ppt", links[rid])).lstrip("/")
        slide = ET.fromstring(z.read(path))
        values = []
        for par in slide.findall(".//{*}txBody/{*}p"):
            text = compact("".join(t.text or "" for t in par.findall(".//{*}t")))
            if text:
                values.append(text)
        yield values


def compare(html, pptx):
    web = VisibleText()
    web.feed(Path(html).read_text(encoding="utf-8-sig"))
    web.close()
    with zipfile.ZipFile(pptx) as z:
        deck = list(native(z))
    if not deck or len(deck) != len(web.pages):
        raise ValueError("nonempty equal slide counts required")
    out = []
    for i, (a, b) in enumerate(zip(web.pages, deck), 1):
        if not a or not b:
            raise ValueError(f"page {i} is missing comparable text")
        left, right = Counter(a), Counter(b)
        out.append(dict(page=i, runs=len(a), html_only=dict(left-right), pptx_only=dict(right-left)))
    return out


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: check_dual_text.py deck.html deck.pptx")
    result = compare(*sys.argv[1:])
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(int(any(row["html_only"] or row["pptx_only"] for row in result)))
