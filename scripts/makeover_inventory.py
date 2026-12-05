"""Inventory an existing PowerPoint and check native charts and tables after redesign."""
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
from hashlib import file_digest
import json
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from pptx_revision import NS, RevisionError, _hash, _relationship, _rels_name, _slide_order, _xml


def paragraphs(node):
    result = []
    for paragraph in node.xpath(".//a:p", namespaces=NS):
        tokens = paragraph.xpath(".//a:t/text() | .//a:br", namespaces=NS)
        result.append("".join(item if isinstance(item, str) else "\n" for item in tokens))
    return result


def chart_record(parts, archive, slide, node):
    _, _, part = _relationship(parts, slide, node.get(f"{{{NS['r']}}}id"))
    chart = _xml(parts[part])
    series = []
    for ser in chart.xpath(".//c:ser", namespaces=NS):
        row = {}
        for key in ("tx", "cat", "val", "xVal", "yVal", "bubbleSize"):
            field = ser.find("c:" + key, NS)
            if field is None:
                continue
            points = []
            for point in field.xpath(".//c:v", namespaces=NS):
                value = point.text or ""
                if key in ("val", "xVal", "yVal", "bubbleSize"):
                    try:
                        number = Decimal(value)
                        if number.is_finite():
                            value = str(number.normalize())
                    except InvalidOperation:
                        pass
                points.append([point.getparent().get("idx"), value])
            row[key] = {"values": points, "formulas": field.xpath(".//c:f/text()", namespaces=NS)}
        series.append(row)
    workbook = None
    links = chart.find("c:externalData", NS)
    if links is not None:
        rel = links.get(f"{{{NS['r']}}}id")
        try:
            _, _, target = _relationship(parts, part, rel)
            with archive.open(target) as stream:
                workbook = {"part": target, "sha256": file_digest(stream, "sha256").hexdigest()}
        except (RevisionError, KeyError):
            workbook = {"requires_source_review": True}
    return {"part": part, "series": series, "workbook": workbook}


def type_name(element):
    return element.tag.rsplit("}", 1)[-1]


def pictures(archive, parts, slide, shape, hashes):
    entries = []
    for link in shape.xpath(".//a:blip/@r:embed | .//a:blip/@r:link", namespaces=NS):
        try:
            _, _, name = _relationship(parts, slide, link)
            if name not in hashes:
                with archive.open(name) as stream:
                    hashes[name] = file_digest(stream, "sha256").hexdigest()
            entries.append({"part": name, "sha256": hashes[name]})
        except (RevisionError, KeyError):
            entries.append({"relationship": link, "requires_source_review": True})
    return entries


def table_cells(table):
    return [[{
        "text": "\n".join(paragraphs(cell)).strip(),
        "columns": int(cell.get("gridSpan", "1")),
        "rows": int(cell.get("rowSpan", "1")),
        "merged_from_left": cell.get("hMerge") in ("1", "true"),
        "merged_from_above": cell.get("vMerge") in ("1", "true"),
    } for cell in row.findall("a:tc", NS)] for row in table.findall("a:tr", NS)]


def inventory(path):
    if path.suffix.lower() not in (".pptx", ".potx"):
        raise ValueError("Provide a PPTX deck or a POTX template")
    with path.open("rb") as stream, ZipFile(stream) as archive:
        parts = {name: archive.read(name) for name in archive.namelist() if name.endswith((".xml", ".rels"))}
        slides = []
        image_hashes = {}
        for index, part in enumerate(_slide_order(parts), 1):
            slide = _xml(parts[part])
            content = slide.find("p:cSld", NS)
            page = {"index": index, "id": content.get("name") or f"slide-{index}", "part": part,
                    "hidden": slide.get("show") in ("0", "false"), "objects": [], "notes": []}
            if _rels_name(part) in parts:
                for rel in _xml(parts[_rels_name(part)]):
                    kind = rel.get("Type", "").rsplit("/", 1)[-1]
                    if kind not in ("slideLayout", "notesSlide"):
                        continue
                    _, _, related = _relationship(parts, part, rel.get("Id"))
                    if kind == "slideLayout":
                        page["layout"] = related
                    else:
                        notes = _xml(parts[related])
                        for shape in notes.xpath('.//p:sp[p:nvSpPr/p:nvPr/p:ph[@type="body"]]', namespaces=NS):
                            page["notes"].extend(paragraphs(shape))
            shapes = content.xpath(".//p:sp | .//p:pic | .//p:graphicFrame | .//p:cxnSp | .//p:grpSp", namespaces=NS)
            for shape in shapes:
                identity = shape.xpath("./*/p:cNvPr", namespaces=NS)
                if not identity:
                    continue
                obj = {"id": identity[0].get("id"), "name": identity[0].get("name"), "kind": type_name(shape)}
                obj["container"] = shape.xpath("ancestor::p:grpSp/p:nvGrpSpPr/p:cNvPr/@id", namespaces=NS)
                obj["text"] = paragraphs(shape) if obj["kind"] != "grpSp" else []
                obj["connector_ends"] = shape.xpath(".//a:stCxn/@id | .//a:endCxn/@id", namespaces=NS) if obj["kind"] == "cxnSp" else []
                obj["graphics"] = shape.xpath("./a:graphic/a:graphicData/@uri", namespaces=NS)
                obj["box_emu"] = {type_name(node): dict(node.attrib) for node in
                    shape.xpath("./p:spPr/a:xfrm/* | ./p:xfrm/* | ./p:grpSpPr/a:xfrm/*", namespaces=NS)}
                obj["images"] = pictures(archive, parts, part, shape, image_hashes) if obj["kind"] != "grpSp" else []
                if obj["kind"] == "graphicFrame":
                    chart = shape.find(".//c:chart", NS)
                    table = shape.find(".//a:tbl", NS)
                    if chart is not None:
                        obj["chart"] = chart_record(parts, archive, part, chart)
                    if table is not None:
                        obj["table"] = table_cells(table)
                page["objects"].append(obj)
            slides.append(page)
        masters = []
        for part, blob in parts.items():
            if part.startswith(("ppt/slideMasters/", "ppt/slideLayouts/")) and "/_rels/" not in part:
                master = _xml(blob)
                content = master.find("p:cSld", NS)
                masters.append({"part": part, "name": content.get("name") if content is not None else None,
                                "placeholders": master.xpath(".//p:ph/@type", namespaces=NS)})
        stream.seek(0)
        return {"source_sha256": file_digest(stream, "sha256").hexdigest(), "slides": slides, "masters_and_layouts": masters}


def native_charts(deck):
    return [(page["index"], obj["name"], obj["chart"])
            for page in deck["slides"] for obj in page["objects"] if "chart" in obj]


def chart_key(chart):
    data = [{label: field["values"] for label, field in series.items()} for series in chart["series"]]
    if not any(row.get(label) for row in data for label in ("val", "yVal")):
        return None
    return _hash(json.dumps(data, ensure_ascii=False, sort_keys=True).encode("utf-8"))


def compare_charts(original, candidate):
    def editable(chart):
        return bool((chart["workbook"] or {}).get("sha256"))

    available = Counter((chart_key(chart), editable(chart)) for _, _, chart in native_charts(candidate))
    findings = []
    sources = native_charts(original)
    for page, shape, chart in sources:
        key = chart_key(chart)
        requires_workbook = editable(chart)
        matches = [(key, requires_workbook)] if requires_workbook else [(key, False), (key, True)]
        if key is None:
            findings.append({"page": page, "shape": shape, "status": "source_cache_needs_review"})
        else:
            match = next((item for item in matches if available[item]), None)
            if match is None:
                findings.append({"page": page, "shape": shape, "status": "native_series_or_workbook_missing_or_changed"})
            else:
                available[match] -= 1
    for slide in original["slides"]:
        for obj in slide["objects"]:
            if "chart" not in obj and any("chart" in uri.lower() for uri in obj["graphics"]):
                findings.append({"page": slide["index"], "shape": obj["name"], "status": "extended_chart_needs_review"})
    return {"status": "review" if findings else "pass" if sources else "not_applicable",
            "native_charts_checked": len(sources), "findings": findings}


def compare_tables(original, candidate):
    available = Counter(json.dumps(obj["table"], ensure_ascii=False, sort_keys=True)
                        for page in candidate["slides"] for obj in page["objects"] if "table" in obj)
    checked, findings = 0, []
    for page in original["slides"]:
        for obj in page["objects"]:
            if "table" not in obj:
                continue
            checked += 1
            key = json.dumps(obj["table"], ensure_ascii=False, sort_keys=True)
            if available[key]:
                available[key] -= 1
            else:
                findings.append({"page": page["index"], "shape": obj["name"],
                                 "status": "native_table_missing_or_cells_changed"})
    return {"status": "review" if findings else "pass" if checked else "not_applicable",
            "native_tables_checked": checked, "findings": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    if args.out.resolve() in {p.resolve() for p in (args.source, args.compare) if p is not None}:
        parser.error("Use a separate JSON path for the inventory.")
    try:
        report = inventory(args.source)
        if args.compare:
            candidate = inventory(args.compare)
            report["chart_comparison"] = compare_charts(report, candidate)
            report["table_comparison"] = compare_tables(report, candidate)
    except (BadZipFile, KeyError, OSError, RevisionError, ValueError) as exc:
        parser.exit(2, str(exc) + "\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if any(report.get(key, {}).get("status") == "review" for key in ("chart_comparison", "table_comparison")):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
