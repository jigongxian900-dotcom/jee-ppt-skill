"""Write optional native PowerPoint theme slots for newly authored decks."""
import re

from lxml import etree
from pptx.oxml.ns import qn


SLOTS = {"dk1", "lt1", "dk2", "lt2", "hlink", "folHlink", *(f"accent{i}" for i in range(1, 7))}


def apply_office_theme(presentation, config):
    """Update slide-master themes. Explicit shape colors and fonts keep their overrides."""
    if not isinstance(config, dict) or not isinstance(config.get("name"), str) or not config["name"].strip():
        raise ValueError("office_theme requires a nonempty name")
    colors = config.get("colors", {})
    if not isinstance(colors, dict) or any(
        slot not in SLOTS or not isinstance(color, str) or not re.fullmatch(r"#?[A-Fa-f0-9]{6}", color)
        for slot, color in colors.items()
    ):
        raise ValueError("office_theme colors require valid Office slots and six-digit RGB values")
    fonts = {role: config[key] for role, key in (("majorFont", "heading_font"), ("minorFont", "body_font"))
             if key in config}
    if any(not isinstance(font, str) or not font.strip() for font in fonts.values()):
        raise ValueError("office_theme fonts require nonempty font names")
    parts = {rel.target_part for master in presentation.slide_masters for rel in master.part.rels.values()
             if rel.reltype.endswith("/theme") and not rel.is_external}
    for part in parts:
        root = etree.fromstring(part.blob)
        root.set("name", config["name"])
        scheme = root.find(".//" + qn("a:clrScheme"))
        scheme.set("name", config["name"])
        for slot, color in colors.items():
            role = scheme.find(qn("a:" + slot))
            for child in list(role):
                role.remove(child)
            etree.SubElement(role, qn("a:srgbClr"), val=color.lstrip("#").upper())
        font_scheme = root.find(".//" + qn("a:fontScheme"))
        for role, font in fonts.items():
            group = font_scheme.find(qn("a:" + role))
            for face in group:
                if face.tag in {qn("a:latin"), qn("a:ea")} or face.get("script") in {"Hans", "Hant"}:
                    face.set("typeface", font)
        part._blob = etree.tostring(root, encoding="UTF-8", xml_declaration=True, standalone=True)
