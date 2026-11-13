#!/usr/bin/env python3
"""Synthetic regression fixtures only; none are real business data.

Run from the workspace: python -B shared/skills/slide-master/scripts/test_audit_pptx.py -v
Fixtures are created under workspace scratch/ and removed by each test.
These tests verify the bounded XML/data auditor, not Office rendering.
"""
import base64
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import audit_pptx as audit

P, A, C, R, S, REL, CT = audit.P, audit.A, audit.C, audit.R, audit.S, audit.REL, audit.CT
q = audit.q
ET.register_namespace("p", P)
ET.register_namespace("a", A)
ET.register_namespace("c", C)
ET.register_namespace("r", R)


def node(parent, namespace, local_name, text=None, **attrs):
    element = ET.SubElement(parent, q(namespace, local_name), {k: str(v) for k, v in attrs.items()})
    if text is not None:
        element.text = str(text)
    return element


def xml_bytes(element):
    return ET.tostring(element, encoding="utf-8", xml_declaration=True)


def relationships(entries):
    root = ET.Element(q(REL, "Relationships"))
    for rid, kind, target, external in entries:
        attributes = {"Id": rid, "Type": R + "/" + kind, "Target": target}
        if external:
            attributes["TargetMode"] = "External"
        ET.SubElement(root, q(REL, "Relationship"), attributes)
    return xml_bytes(root)


def zip_package(parts):
    types = ET.Element(q(CT, "Types"))
    for ext, kind in {
        "rels": "application/vnd.openxmlformats-package.relationships+xml",
        "xml": "application/xml",
        "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "png": "image/png",
    }.items():
        ET.SubElement(types, q(CT, "Default"), Extension=ext, ContentType=kind)
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", xml_bytes(types))
        for name, value in parts.items():
            zf.writestr(name, value)
    return data.getvalue()


def workbook(values=(10, 20, 30), labels=("A", "B", "C"), series="Synthetic series",
             sheet="Data", formula_cell=None, shared=False, external_link=False):
    root = ET.Element(q(S, "workbook"))
    sheets = node(root, S, "sheets")
    entry = node(sheets, S, "sheet", name=sheet, sheetId="1")
    entry.set(q(R, "id"), "rIdSheet")
    worksheet = ET.Element(q(S, "worksheet"))
    data = node(worksheet, S, "sheetData")
    strings = []
    def add_cell(row, address, value):
        if value is None:
            return
        cell = node(row, S, "c", r=address)
        if address == formula_cell:
            node(cell, S, "f", text="10+10")
        if isinstance(value, str):
            if shared:
                cell.set("t", "s")
                strings.append(value)
                node(cell, S, "v", text=len(strings) - 1)
            else:
                cell.set("t", "inlineStr")
                node(node(cell, S, "is"), S, "t", text=value)
        else:
            node(cell, S, "v", text=value)
    header = node(data, S, "row", r=1)
    add_cell(header, "A1", "Synthetic category")
    add_cell(header, "B1", series)
    for index, (label, value) in enumerate(zip(labels, values), 2):
        row = node(data, S, "row", r=index)
        add_cell(row, "A" + str(index), label)
        add_cell(row, "B" + str(index), value)
    rels = [("rIdSheet", "worksheet", "worksheets/sheet1.xml", False)]
    parts = {
        "_rels/.rels": relationships([("rRoot", "officeDocument", "xl/workbook.xml", False)]),
        "xl/workbook.xml": xml_bytes(root),
        "xl/worksheets/sheet1.xml": xml_bytes(worksheet),
    }
    if shared:
        table = ET.Element(q(S, "sst"))
        for string in strings:
            node(node(table, S, "si"), S, "t", text=string)
        parts["xl/sharedStrings.xml"] = xml_bytes(table)
        rels.append(("rStrings", "sharedStrings", "sharedStrings.xml", False))
    if external_link:
        parts["xl/externalLinks/externalLink1.xml"] = xml_bytes(ET.Element(q(S, "externalLink")))
        rels.append(("rExternal", "externalLink", "externalLinks/externalLink1.xml", False))
        parts["xl/externalLinks/_rels/externalLink1.xml.rels"] = relationships([
            ("rExternalPath", "externalLinkPath", "https://example.invalid/source.xlsx", True)
        ])
    parts["xl/_rels/workbook.xml.rels"] = relationships(rels)
    return zip_package(parts)


def chart(values=(10, 20, 30), labels=("A", "B", "C"), series="Synthetic series",
          sheet="Data", formula=None, missing_cache=False, point_count=None, extension=False,
          transform=None):
    root = ET.Element(q(C, "chartSpace"))
    plot = node(node(root, C, "chart"), C, "plotArea")
    graph = node(plot, C, "barChart")
    ser = node(graph, C, "ser")
    node(ser, C, "idx", val=0)
    node(ser, C, "order", val=0)
    quoted = "'" + sheet.replace("'", "''") + "'"
    def add_ref(parent, kind, formula_text, data_values, missing=False, count=None):
        ref = node(parent, C, kind + "Ref")
        node(ref, C, "f", text=formula_text)
        if missing:
            return
        cache = node(ref, C, kind + "Cache")
        node(cache, C, "ptCount", val=len(data_values) if count is None else count)
        for index, value in enumerate(data_values):
            if value is not None:
                node(node(cache, C, "pt", idx=index), C, "v", text=value)
    add_ref(node(ser, C, "tx"), "str", quoted + "!$B$1", [series])
    add_ref(node(ser, C, "cat"), "str", quoted + "!$A$2:$A$4", labels)
    add_ref(node(ser, C, "val"), "num", formula or quoted + "!$B$2:$B$4",
            values, missing_cache, point_count)
    external = node(root, C, "externalData")
    external.set(q(R, "id"), "rIdBook")
    if extension:
        node(node(root, C, "extLst"), C, "ext", uri="synthetic-extension")
    if transform is not None:
        transform(root)
    return xml_bytes(root)


def office_extensions(root, kinds=("series", "point", "labels")):
    """Known Office-save forms, with independent literal namespace/URI fixtures."""
    series = root.find(".//c:barChart/c:ser", audit.NS)
    made = {}
    for kind in kinds:
        if kind == "series":
            parent = series
        else:
            parent = ET.Element(q(C, "dPt" if kind == "point" else "dLbls"))
            if kind == "point":
                node(parent, C, "idx", val=0)
            series.insert(list(series).index(series.find("c:cat", audit.NS)), parent)
        extension_list = node(parent, C, "extLst")
        if kind == "labels":
            extension = node(extension_list, C, "ext", uri="{CE6537A1-D6FC-4f65-9D91-7224C49458BB}")
            leaf = node(extension, "http://schemas.microsoft.com/office/drawing/2012/chart", "showLeaderLines", val="0")
        else:
            extension = node(extension_list, C, "ext", uri="{C3380CC4-5D6E-409C-BE32-E72D297353CC}")
            guid = "{00000001-8741-4E0D-99FB-908A9C7D975B}" if kind == "series" else "{00000002-8741-4E0D-99FB-908A9C7D975B}"
            leaf = node(extension, "http://schemas.microsoft.com/office/drawing/2014/chart", "uniqueId", val=guid)
        made[kind] = {"parent": parent, "list": extension_list, "extension": extension, "leaf": leaf}
    return made


def slide(chart_ids=(), picture=False, extended=False):
    root = ET.Element(q(P, "sld"))
    tree = node(node(root, P, "cSld"), P, "spTree")
    shape = node(tree, P, "sp")
    node(node(node(node(shape, P, "txBody"), A, "p"), A, "r"), A, "t", text="SYNTHETIC TEST DATA")
    for rid in chart_ids:
        gd = node(node(node(tree, P, "graphicFrame"), A, "graphic"), A, "graphicData", uri=C)
        item = node(gd, C, "chart")
        item.set(q(R, "id"), rid)
    if extended:
        namespace = "http://schemas.microsoft.com/office/drawing/2014/chartex"
        gd = node(node(node(tree, P, "graphicFrame"), A, "graphic"), A, "graphicData", uri=namespace)
        node(gd, namespace, "chart")
    if picture:
        pic = node(tree, P, "pic")
        blip = node(node(pic, P, "blipFill"), A, "blip")
        blip.set(q(R, "embed"), "rImage")
        transform = node(node(pic, P, "spPr"), A, "xfrm")
        node(transform, A, "off", x=0, y=0)
        node(transform, A, "ext", cx=12192000, cy=6858000)
    return xml_bytes(root)


def deck(charts=None, order=(1,), picture=False, extended=False,
         missing_chart_rel=False, external=False, broken_xml=False, missing_part=False):
    charts = [{"cache": {}, "book": {}}] if charts is None else charts
    root = ET.Element(q(P, "presentation"))
    roster = node(root, P, "sldIdLst")
    node(root, P, "sldSz", cx=12192000, cy=6858000)
    parts = {"_rels/.rels": relationships([("root", "officeDocument", "ppt/presentation.xml", False)])}
    presentation_rels = []
    for index, number in enumerate(order, 1):
        relid = "rSlide" + str(number)
        item = node(roster, P, "sldId", id=256 + number)
        item.set(q(R, "id"), relid)
        presentation_rels.append((relid, "slide", "slides/slide" + str(number) + ".xml", False))
        ids = ["rChart" + str(i) for i in range(1, len(charts) + 1)] if index == 1 else []
        parts["ppt/slides/slide" + str(number) + ".xml"] = slide(ids, picture, extended)
        rels = [(rid, "chart", "../charts/chart" + str(i) + ".xml", False)
                for i, rid in enumerate(ids, 1)]
        if missing_chart_rel:
            rels = []
        if picture:
            rels.append(("rImage", "image", "../media/picture.png", False))
        if rels:
            parts["ppt/slides/_rels/slide" + str(number) + ".xml.rels"] = relationships(rels)
    parts["ppt/presentation.xml"] = b"<broken" if broken_xml else xml_bytes(root)
    parts["ppt/_rels/presentation.xml.rels"] = relationships(presentation_rels)
    for index, options in enumerate(charts, 1):
        parts["ppt/charts/chart" + str(index) + ".xml"] = chart(**options.get("cache", {}))
        parts["ppt/charts/_rels/chart" + str(index) + ".xml.rels"] = relationships([
            ("rIdBook", "package", "https://example.invalid/book.xlsx" if external
             else "../embeddings/book" + str(index) + ".xlsx", external)
        ])
        if not external:
            parts["ppt/embeddings/book" + str(index) + ".xlsx"] = workbook(**options.get("book", {}))
    if picture:
        parts["ppt/media/picture.png"] = base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jA6sAAAAASUVORK5CYII="
        )
    if missing_part:
        del parts["ppt/charts/chart1.xml"]
        del parts["ppt/charts/_rels/chart1.xml.rels"]
    return zip_package(parts)


class AuditTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[4]
        scratch = root / "scratch"
        scratch.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="slide-master-audit-tests-", dir=scratch)
        self.folder = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def run_audit(self, content=None, contract=None, **options):
        path = self.folder / "synthetic.pptx"
        path.write_bytes(content if content is not None else deck(**options))
        return audit.audit_pptx(path, contract)

    def assert_status(self, result, expected, code=None):
        self.assertEqual(result["status"], expected, result["issues"])
        if code:
            self.assertIn(code, [x["code"] for x in result["issues"]], result["issues"])

    def test_correct_native_chart_and_shared_strings(self):
        for shared in (False, True):
            with self.subTest(shared=shared):
                result = self.run_audit(charts=[{"book": {"shared": shared}}],
                                        contract={"schema_version": 1, "expected_slide_count": 1, "min_native_charts": 1})
                self.assert_status(result, "pass")
                self.assertEqual(result["summary"]["compared_values"], 7)
                self.assertEqual(result["summary"]["matched_values"], 7)
                self.assertEqual(result["summary"]["reconciled_chart_parts"], 1)
                self.assertEqual(len(result["pptx_sha256"]), 64)
                self.assertEqual(result["checks"]["office_editability"]["status"], "not_run")

    def test_only_cache_changes(self):
        self.assert_status(self.run_audit(charts=[{"cache": {"values": (10, 999, 30)}}]),
                           "fail", "cache_workbook_mismatch")

    def test_only_workbook_changes(self):
        self.assert_status(self.run_audit(charts=[{"book": {"values": (10, 999, 30)}}]),
                           "fail", "cache_workbook_mismatch")

    def test_category_and_series_mismatches(self):
        for option in ({"labels": ("A", "Wrong", "C")}, {"series": "Wrong"}):
            with self.subTest(option=option):
                self.assert_status(self.run_audit(charts=[{"cache": option}]),
                                   "fail", "cache_workbook_mismatch")

    def test_workbooks_are_not_mixed(self):
        result = self.run_audit(charts=[
            {"cache": {"values": (10, 20, 30)}, "book": {"values": (10, 20, 30)}},
            {"cache": {"values": (10, 20, 30)}, "book": {"values": (300, 400, 500)}},
        ])
        self.assert_status(result, "fail", "cache_workbook_mismatch")
        errors = [x for x in result["issues"] if x["code"] == "cache_workbook_mismatch"]
        self.assertTrue(all(x["workbook"] == "ppt/embeddings/book2.xlsx" for x in errors))
        self.assertEqual(result["summary"]["embedded_workbooks"], 2)
        self.assertEqual(result["charts"][0]["status"], "pass")
        self.assertEqual(result["charts"][1]["status"], "fail")

    def test_external_workbook_is_not_run(self):
        self.assert_status(self.run_audit(external=True), "not_run", "chart_external_workbook")

    def test_external_link_inside_workbook_is_not_run(self):
        self.assert_status(self.run_audit(charts=[{"book": {"external_link": True}}]),
                           "not_run", "workbook_external_links")

    def test_unsupported_formula_is_not_run(self):
        self.assert_status(self.run_audit(charts=[{"cache": {"formula": "SUM(Data!B2:B4)"}}]),
                           "not_run", "chart_formula")

    def test_formula_cell_with_matching_cache_is_not_run(self):
        self.assert_status(self.run_audit(charts=[{"book": {"formula_cell": "B3"}}]),
                           "not_run", "worksheet_formula")

    def test_missing_cache_is_not_run(self):
        self.assert_status(self.run_audit(charts=[{"cache": {"missing_cache": True}}]),
                           "not_run", "chart_cache_missing")

    def test_missing_relationship_fails(self):
        self.assert_status(self.run_audit(missing_chart_rel=True), "fail", "missing_relationship")

    def test_missing_relationship_target_fails(self):
        self.assert_status(self.run_audit(missing_part=True), "fail", "missing_relationship_target")

    def test_shapes_cannot_satisfy_native_chart_contract(self):
        result = self.run_audit(charts=[], contract={"min_native_charts": 1})
        self.assert_status(result, "fail", "contract_mismatch")
        self.assertEqual(result["summary"]["native_chart_instances"], 0)

    def test_unknown_contract_fields_fail(self):
        self.assert_status(self.run_audit(contract={"min_native_chart": 1}), "fail", "contract_unknown_fields")

    def test_boolean_contract_value_fails(self):
        self.assert_status(self.run_audit(contract={"min_native_charts": True}), "fail", "contract_value")

    def test_actual_presentation_order(self):
        result = self.run_audit(order=(9, 2), contract={"expected_slide_count": 2})
        self.assert_status(result, "pass")
        self.assertEqual([x["part"] for x in result["slides"]],
                         ["ppt/slides/slide9.xml", "ppt/slides/slide2.xml"])
        self.assertEqual(result["charts"][0]["slides"], [1])

    def test_full_page_picture_is_only_warning(self):
        result = self.run_audit(charts=[], picture=True)
        self.assert_status(result, "pass", "large_picture_layer")
        self.assertEqual(result["summary"]["full_slide_picture_risk_slides"], 1)

    def test_extended_chart_is_not_run(self):
        self.assert_status(self.run_audit(charts=[], extended=True), "not_run", "extended_chart")

    def test_chart_extension_is_not_run(self):
        self.assert_status(self.run_audit(charts=[{"cache": {"extension": True}}]), "not_run", "chart_extensions")

    def test_known_unique_id_at_series_and_point_is_explicit(self):
        for kind in ("series", "point"):
            with self.subTest(kind=kind):
                result = self.run_audit(charts=[{"cache": {"transform": lambda root: office_extensions(root, (kind,))}}])
                self.assert_status(result, "pass", "chart_known_extensions")
                warning = next(x for x in result["issues"] if x["code"] == "chart_known_extensions")
                self.assertEqual(warning["status"], "warning")
                self.assertEqual(warning["extensions"][0]["kind"], "uniqueId")
                self.assertEqual(result["summary"]["matched_values"], 7)

    def test_disabled_leader_lines_is_explicit(self):
        result = self.run_audit(charts=[{"cache": {"transform": lambda root: office_extensions(root, ("labels",))}}])
        self.assert_status(result, "pass", "chart_known_extensions")
        warning = next(x for x in result["issues"] if x["code"] == "chart_known_extensions")
        self.assertEqual(warning["status"], "warning")
        self.assertEqual(warning["extensions"][0]["val"], "0")
        self.assertIn("rendered review", warning["message"])

    def test_mixed_known_extensions_pass_with_warning(self):
        result = self.run_audit(charts=[{"cache": {"transform": office_extensions}}])
        self.assert_status(result, "pass", "chart_known_extensions")
        warning = next(x for x in result["issues"] if x["code"] == "chart_known_extensions")
        self.assertEqual(len(warning["extensions"]), 3)
        self.assertEqual(result["summary"]["reconciled_chart_parts"], 1)
        self.assertEqual(result["summary"]["compared_values"], 7)
        self.assertEqual(result["summary"]["matched_values"], 7)
        self.assertEqual(result["checks"]["rendered_layout"]["status"], "not_run")
        self.assertEqual(result["checks"]["office_editability"]["status"], "not_run")

    def test_known_extension_unknown_uri_is_not_run(self):
        def change(root):
            office_extensions(root)["series"]["extension"].set("uri", "{00000000-0000-0000-0000-000000000000}")
        self.assert_status(self.run_audit(charts=[{"cache": {"transform": change}}]), "not_run", "chart_extensions")

    def test_known_extension_unknown_child_is_not_run(self):
        for mode in ("replace", "append", "inside_leaf"):
            with self.subTest(mode=mode):
                def change(root):
                    item = office_extensions(root)["series"]
                    if mode == "replace":
                        item["leaf"].tag = q("http://schemas.microsoft.com/office/drawing/2014/chart", "filteredLitCache")
                    else:
                        node(item["extension"] if mode == "append" else item["leaf"], C, "numCache")
                self.assert_status(self.run_audit(charts=[{"cache": {"transform": change}}]), "not_run", "chart_extensions")

    def test_known_extension_unknown_attributes_are_not_run(self):
        for level in ("list", "extension", "leaf"):
            with self.subTest(level=level):
                def change(root):
                    office_extensions(root)["series"][level].set("extra", "1")
                self.assert_status(self.run_audit(charts=[{"cache": {"transform": change}}]), "not_run", "chart_extensions")

    def test_known_extension_wrong_position_is_not_run(self):
        for kind in ("series", "point", "labels"):
            with self.subTest(kind=kind):
                def change(root):
                    item = office_extensions(root, (kind,))[kind]
                    item["parent"].remove(item["list"])
                    root.append(item["list"])
                self.assert_status(self.run_audit(charts=[{"cache": {"transform": change}}]), "not_run", "chart_extensions")

    def test_known_extension_other_chart_type_is_not_run(self):
        def change(root):
            office_extensions(root)
            root.find(".//c:barChart", audit.NS).tag = q(C, "lineChart")
        self.assert_status(self.run_audit(charts=[{"cache": {"transform": change}}]), "not_run", "chart_extensions")

    def test_known_extension_wrong_case_or_namespace_is_not_run(self):
        for tag in (q("http://schemas.microsoft.com/office/drawing/2014/chart", "uniqueID"),
                    q("http://schemas.microsoft.com/office/drawing/2014/chart/", "uniqueId"),
                    q(C, "uniqueId")):
            with self.subTest(tag=tag):
                def change(root):
                    office_extensions(root)["series"]["leaf"].tag = tag
                self.assert_status(self.run_audit(charts=[{"cache": {"transform": change}}]), "not_run", "chart_extensions")

    def test_known_extension_invalid_or_missing_values_are_not_run(self):
        for kind, value in (("series", "not-a-guid"), ("series", "00000001-8741-4E0D-99FB-908A9C7D975B"),
                            ("series", None), ("labels", "1"), ("labels", "true"),
                            ("labels", "false"), ("labels", ""), ("labels", None)):
            with self.subTest(kind=kind, value=value):
                def change(root):
                    leaf = office_extensions(root, (kind,))[kind]["leaf"]
                    if value is None:
                        del leaf.attrib["val"]
                    else:
                        leaf.set("val", value)
                self.assert_status(self.run_audit(charts=[{"cache": {"transform": change}}]), "not_run", "chart_extensions")

    def test_known_extension_duplicate_guid_is_not_run(self):
        def change(root):
            made = office_extensions(root)
            made["point"]["leaf"].set("val", made["series"]["leaf"].get("val").lower())
        self.assert_status(self.run_audit(charts=[{"cache": {"transform": change}}]), "not_run", "chart_extensions")

    def test_known_extension_text_payload_is_not_run(self):
        for level in ("list", "extension", "leaf"):
            with self.subTest(level=level):
                def change(root):
                    office_extensions(root)["series"][level].text = "unexpected payload"
                self.assert_status(self.run_audit(charts=[{"cache": {"transform": change}}]), "not_run", "chart_extensions")

    def test_mixed_known_and_unknown_extensions_is_not_run(self):
        for same_list in (False, True):
            with self.subTest(same_list=same_list):
                def change(root):
                    made = office_extensions(root)
                    target = made["series"]["list"] if same_list else node(root, C, "extLst")
                    node(target, C, "ext", uri="unknown-extension")
                result = self.run_audit(charts=[{"cache": {"transform": change}}])
                self.assert_status(result, "not_run", "chart_extensions")
                self.assertIn("chart_known_extensions", [x["code"] for x in result["issues"]])
                self.assertEqual(result["summary"]["reconciled_chart_parts"], 0)

    def test_known_extensions_do_not_mask_data_mismatch(self):
        result = self.run_audit(charts=[{"cache": {"transform": office_extensions, "values": (10, 999, 30)}}])
        self.assert_status(result, "fail", "cache_workbook_mismatch")
        self.assertIn("chart_known_extensions", [x["code"] for x in result["issues"]])
        self.assertEqual(result["summary"]["compared_values"], 7)
        self.assertEqual(result["summary"]["matched_values"], 6)

    def test_wrong_cache_count_fails(self):
        self.assert_status(self.run_audit(charts=[{"cache": {"point_count": 2}}]), "fail", "cache_count")

    def test_empty_workbook_cells_and_cache_gaps(self):
        values = (10, None, 30)
        self.assert_status(self.run_audit(charts=[{"cache": {"values": values}, "book": {"values": values}}]), "pass")

    def test_quoted_sheet_name(self):
        options = {"sheet": "O'Brien data"}
        self.assert_status(self.run_audit(charts=[{"cache": options, "book": options}]), "pass")

    def test_nonfinite_cache_fails(self):
        self.assert_status(self.run_audit(charts=[{"cache": {"values": (10, "NaN", 30)}}]), "fail", "invalid_number")

    def test_numeric_serialization_roundoff_is_explicit(self):
        result = self.run_audit(charts=[{
            "cache": {"values": (10, "1.9519999999999997", 30)},
            "book": {"values": (10, 1.952, 30)},
        }])
        self.assert_status(result, "pass", "numeric_serialization_roundoff")
        self.assertEqual(result["summary"]["numeric_roundoff_matches"], 1)

    def test_two_ulp_boundary_is_accepted_with_warning(self):
        result = self.run_audit(charts=[{
            "cache": {"values": (10, "1.500000000000000444089209850062616169452667236328125", 30)},
            "book": {"values": (10, 1.5, 30)},
        }])
        self.assert_status(result, "pass", "numeric_serialization_roundoff")
        self.assertEqual(result["summary"]["numeric_roundoff_matches"], 1)

    def test_three_ulp_difference_fails(self):
        self.assert_status(self.run_audit(charts=[{
            "cache": {"values": (10, "1.5000000000000006661338147750939242541790008544921875", 30)},
            "book": {"values": (10, 1.5, 30)},
        }]), "fail", "cache_workbook_mismatch")

    def test_material_numeric_difference_is_not_roundoff(self):
        self.assert_status(self.run_audit(charts=[{
            "cache": {"values": (10, "1.95201", 30)},
            "book": {"values": (10, 1.952, 30)},
        }]), "fail", "cache_workbook_mismatch")

    def test_large_unequal_integers_fail(self):
        self.assert_status(self.run_audit(charts=[{
            "cache": {"values": (10, 9007199254740992, 30)},
            "book": {"values": (10, 9007199254740993, 30)},
        }]), "fail", "cache_workbook_mismatch")

    def test_broken_zip_and_xml_return_json_failure(self):
        self.assert_status(self.run_audit(content=b"not a zip"), "fail", "input_or_package_error")
        self.assert_status(self.run_audit(broken_xml=True), "fail", "malformed_xml")

    def test_cli_exit_codes_and_hash_binding(self):
        script = str(Path(audit.__file__).resolve())
        contract_bytes = b'{"schema_version":1,"min_native_charts":1}\n'
        contract = self.folder / "contract.json"
        contract.write_bytes(contract_bytes)
        for options, expected in (({}, 0), ({"missing_chart_rel": True}, 2), ({"external": True}, 3)):
            with self.subTest(expected=expected):
                path = self.folder / "cli.pptx"
                content = deck(**options)
                path.write_bytes(content)
                process = subprocess.run([sys.executable, "-B", script, str(path), "--contract", str(contract)],
                                         capture_output=True, encoding="utf-8", timeout=30)
                self.assertEqual(process.returncode, expected, process.stderr + process.stdout)
                result = json.loads(process.stdout)
                self.assertEqual(result["pptx_sha256"], hashlib.sha256(content).hexdigest())
                self.assertEqual(result["contract_sha256"], hashlib.sha256(contract_bytes).hexdigest())
                self.assertEqual(result["checker_sha256"], hashlib.sha256(Path(script).read_bytes()).hexdigest())
                self.assertNotIn("Traceback", process.stderr)

    def test_cli_null_contract_is_not_treated_as_absent(self):
        path = self.folder / "cli.pptx"
        path.write_bytes(deck())
        contract = self.folder / "null.json"
        contract.write_text("null", encoding="utf-8")
        process = subprocess.run([sys.executable, "-B", str(Path(audit.__file__).resolve()),
                                  str(path), "--contract", str(contract)],
                                 capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual(process.returncode, 2)
        self.assert_status(json.loads(process.stdout), "fail", "contract_type")
        self.assertNotIn("Traceback", process.stderr)

    def test_cli_bad_contract_has_no_traceback(self):
        path = self.folder / "cli.pptx"
        path.write_bytes(deck())
        contract = self.folder / "bad.json"
        contract.write_text("{bad", encoding="utf-8")
        process = subprocess.run([sys.executable, "-B", str(Path(audit.__file__).resolve()),
                                  str(path), "--contract", str(contract)],
                                 capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual(process.returncode, 2)
        self.assertEqual(json.loads(process.stdout)["status"], "fail")
        self.assertNotIn("Traceback", process.stderr)


if __name__ == "__main__":
    unittest.main()
