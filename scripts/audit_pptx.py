#!/usr/bin/env python3
"""Read-only, standard-library audit of a PPTX package and chart/XLSX consistency.

Usage: python -B audit_pptx.py deck.pptx [--contract contract.json]
Exit codes: 0 = bounded machine checks pass; 2 = fail; 3 = not_run/incomplete.
Contract v1 accepts only schema_version (1), expected_slide_count,
min_native_charts, min_text_shapes and min_tables (non-negative integers).
No Office process, rendering, formula evaluation, network request or file write
is performed. Passing is not proof of visual quality or interactive editability.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import posixpath
import re
import sys
import zipfile
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
C = "http://schemas.openxmlformats.org/drawingml/2006/chart"
C15 = "http://schemas.microsoft.com/office/drawing/2012/chart"
C16 = "http://schemas.microsoft.com/office/drawing/2014/chart"
CHART_UNIQUE_ID_URI = "{C3380CC4-5D6E-409C-BE32-E72D297353CC}"
CHART_LEADER_LINES_URI = "{CE6537A1-D6FC-4f65-9D91-7224C49458BB}"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
S = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
NS = {"p": P, "a": A, "c": C, "r": R, "s": S}
MAX_PARTS = 10000
MAX_TOTAL = 512 * 1024 * 1024
MAX_PART = 128 * 1024 * 1024
MAX_XML = 16 * 1024 * 1024
MAX_REFERENCE_CELLS = 10000
CONTRACT_FIELDS = {
    "schema_version", "expected_slide_count", "min_native_charts",
    "min_text_shapes", "min_tables",
}


def q(namespace, local):
    return "{" + namespace + "}" + local


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


class AuditProblem(Exception):
    def __init__(self, code, message, status="fail", **location):
        super().__init__(message)
        self.code, self.status, self.location = code, status, location


def require(condition, code, message, **location):
    if not condition:
        raise AuditProblem(code, message, **location)


def unsupported(code, message, **location):
    raise AuditProblem(code, message, status="not_run", **location)


class Report:
    def __init__(self, path):
        self.data = {
            "schema_version": 1,
            "status": "not_run",
            "pptx": str(path),
            "pptx_sha256": None,
            "contract_sha256": None,
            "checker_sha256": file_sha256(__file__),
            "summary": {
                "slides": 0, "text_shapes": 0, "tables": 0, "pictures": 0,
                "native_chart_instances": 0, "classic_chart_parts": 0,
                "extended_chart_instances": 0, "embedded_workbooks": 0,
                "reconciled_chart_parts": 0, "compared_references": 0,
                "compared_values": 0, "matched_values": 0, "numeric_roundoff_matches": 0,
                "full_slide_picture_risk_slides": 0,
            },
            "slides": [], "charts": [], "issues": [],
            "checks": {},
            "limitations": [
                "This is a bounded package/data audit, not complete OOXML schema validation.",
                "Inventory counts slide-local objects in presentation order, not rendered visibility or objects inherited from masters/layouts.",
                "Chart comparison supports classic chart numRef/strRef, contiguous one-dimensional A1 ranges, finite literal numeric cells and literal text cells.",
                "Numbers use exact Decimal equality first; non-integer differences within two binary64 ULPs are accepted only with explicit roundoff warnings. Unequal integer pairs always fail. Display formats, units and business meanings are not checked.",
                "Formulas, external workbook links and multi-level categories are not evaluated.",
                "Chart extensions are supported only as exact uniqueId GUID leaves or explicit showLeaderLines=0 at bounded bar-series positions; all other extension forms remain unverified. This does not verify identity-dependent formatting or label visibility.",
                "A matching workbook and cache can both contain wrong source facts; no BI/source-data truth is established.",
                "Images, image text, rendered layout, typography, aesthetics and actual Office interaction are not verified.",
                "A large picture is only a review risk; it is not automatically an error or proof of a flattened slide.",
            ],
        }

    def issue(self, code, message, status="fail", check="package_structure", **location):
        self.data["issues"].append(
            {"code": code, "status": status, "check": check, "message": message, **location}
        )

    def problem(self, exc, check):
        self.issue(exc.code, str(exc), exc.status, check, **exc.location)

    def check(self, name, status, scope, affects_status=True):
        self.data["checks"][name] = {
            "status": status, "scope": scope, "affects_status": affects_status
        }

    def finish(self):
        statuses = [
            item["status"] for item in self.data["issues"]
            if item["status"] in {"fail", "not_run"}
        ]
        statuses += [
            item["status"] for item in self.data["checks"].values()
            if item["affects_status"]
        ]
        self.data["status"] = (
            "fail" if "fail" in statuses else
            "not_run" if "not_run" in statuses else "pass"
        )
        return self.data


class Package:
    """Never extracts ZIP members; all part references stay inside this ZIP."""

    def __init__(self, source, label):
        self.label = label
        self.zf = zipfile.ZipFile(source)
        self.xml_cache, self.rel_cache = {}, {}
        infos = self.zf.infolist()
        if len(infos) > MAX_PARTS or sum(i.file_size for i in infos) > MAX_TOTAL:
            self.zf.close()
            unsupported("package_limit", "Package exceeds bounded audit limits.", part=label)
        names = [i.filename for i in infos]
        try:
            require(len(names) == len(set(names)), "duplicate_zip_part",
                    "ZIP contains duplicate part names.", part=label)
            for info in infos:
                name = info.filename.rstrip("/")
                require(name and "\\" not in name and not name.startswith("/")
                        and posixpath.normpath(name) == name and not name.startswith("../"),
                        "invalid_part_name", "ZIP contains a noncanonical part name.", part=info.filename)
                if info.file_size > MAX_PART:
                    unsupported("part_limit", "ZIP part exceeds audit size limit.", part=info.filename)
                require(not info.flag_bits & 1, "encrypted_zip_part",
                        "Encrypted ZIP members cannot be audited.", part=info.filename)
            self.names = {i.filename for i in infos if not i.is_dir()}
            bad_crc = self.zf.testzip()
            require(bad_crc is None, "zip_crc", "ZIP CRC validation failed.", part=bad_crc)
        except Exception:
            self.zf.close()
            raise
        self.content_types = {}

    def close(self):
        self.zf.close()

    def read(self, part):
        require(part in self.names, "missing_part", "Required package part is missing.", part=part)
        return self.zf.read(part)

    def xml(self, part):
        if part not in self.xml_cache:
            data = self.read(part)
            if len(data) > MAX_XML:
                unsupported("xml_limit", "XML part exceeds audit size limit.", part=part)
            normalized = data.upper().replace(b"\x00", b"")
            require(b"<!DOCTYPE" not in normalized and b"<!ENTITY" not in normalized,
                    "xml_doctype", "DTD/entity declarations are not supported.", part=part)
            try:
                self.xml_cache[part] = ET.fromstring(data)
            except ET.ParseError as exc:
                raise AuditProblem("malformed_xml", str(exc), part=part) from exc
        return self.xml_cache[part]

    @staticmethod
    def rel_path(owner):
        if not owner:
            return "_rels/.rels"
        return posixpath.join(posixpath.dirname(owner), "_rels", posixpath.basename(owner) + ".rels")

    @staticmethod
    def resolve_target(owner, target):
        parsed = urlsplit(target)
        require(not parsed.scheme and not parsed.netloc and not parsed.query and "\\" not in target,
                "invalid_internal_target", "Internal relationship target is not a part URI.",
                part=owner, target=target)
        path = unquote(parsed.path)
        if path.startswith("/"):
            resolved = posixpath.normpath(path.lstrip("/"))
        elif path:
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(owner), path))
        else:
            resolved = owner
        require(resolved and resolved != ".." and not resolved.startswith("../")
                and "\\" not in resolved,
                "escaped_relationship", "Relationship escapes the ZIP package.",
                part=owner, target=target)
        return resolved

    def relationships(self, owner):
        if owner not in self.rel_cache:
            relpart = self.rel_path(owner)
            result = {}
            if relpart in self.names:
                root = self.xml(relpart)
                require(root.tag == q(REL, "Relationships"), "relationship_namespace",
                        "Unsupported or malformed relationship root.", part=relpart)
                for item in root:
                    require(item.tag == q(REL, "Relationship"), "relationship_element",
                            "Unexpected relationship element.", part=relpart)
                    rid, kind, target = (item.get(k) for k in ("Id", "Type", "Target"))
                    require(rid and kind and target and rid not in result, "invalid_relationship",
                            "Relationship must have a unique ID, Type and Target.", part=relpart, relationship_id=rid)
                    mode = item.get("TargetMode", "Internal")
                    require(mode in {"Internal", "External"}, "relationship_mode",
                            "Unknown TargetMode.", part=relpart, relationship_id=rid)
                    resolved = target if mode == "External" else self.resolve_target(owner, target)
                    if mode == "Internal":
                        require(resolved in self.names, "missing_relationship_target",
                                "Relationship points to a missing ZIP part.", part=owner,
                                relationship_id=rid, target=resolved)
                    result[rid] = {"type": kind, "target": resolved, "external": mode == "External"}
            self.rel_cache[owner] = result
        return self.rel_cache[owner]

    def relationship(self, owner, rid, kind=None):
        rel = self.relationships(owner).get(rid)
        require(rel is not None, "missing_relationship",
                "Referenced relationship ID is missing.", part=owner, relationship_id=rid)
        if kind:
            require(rel["type"].endswith("/" + kind), "relationship_type",
                    "Relationship type does not match the referenced object.", part=owner,
                    relationship_id=rid, expected_type=kind, actual_type=rel["type"])
        return rel

    def verify(self):
        types = self.xml("[Content_Types].xml")
        require(types.tag == q(CT, "Types"), "content_type_root",
                "Invalid content-types root.", part=self.label)
        defaults, overrides = {}, {}
        for item in types:
            if item.tag == q(CT, "Default"):
                key = item.get("Extension")
                require(key and item.get("ContentType") and key not in defaults,
                        "content_type_entry", "Invalid/duplicate default content type.", part=self.label)
                defaults[key] = item.get("ContentType")
            elif item.tag == q(CT, "Override"):
                key = unquote(item.get("PartName", "")).lstrip("/")
                require(key and item.get("ContentType") and key not in overrides,
                        "content_type_entry", "Invalid/duplicate override content type.", part=self.label)
                require(key in self.names, "content_type_target",
                        "Content-type override points to a missing part.", part=key)
                overrides[key] = item.get("ContentType")
            else:
                raise AuditProblem("content_type_entry", "Unexpected content-type element.", part=self.label)
        for part in sorted(self.names):
            if part == "[Content_Types].xml":
                continue
            ctype = overrides.get(part) or defaults.get(part.rsplit(".", 1)[-1])
            require(ctype, "missing_content_type", "Part has no content-type declaration.", part=part)
            self.content_types[part] = ctype
            if part.endswith(".rels"):
                if part == "_rels/.rels":
                    owner = ""
                else:
                    require("/_rels/" in part, "relationship_path",
                            "Relationship part has an invalid location.", part=part)
                    prefix, name = part.rsplit("/_rels/", 1)
                    owner = prefix + "/" + name[:-5]
                    require(owner in self.names, "orphan_relationship_part",
                            "Relationship owner is missing.", part=part)
                self.relationships(owner)
        require("_rels/.rels" in self.names, "missing_root_relationships",
                "Root relationships are missing.", part=self.label)

    def office_document(self):
        docs = [r for r in self.relationships("").values() if r["type"].endswith("/officeDocument")]
        require(len(docs) == 1 and not docs[0]["external"], "office_document",
                "Exactly one internal officeDocument relationship is required.", part=self.label)
        return docs[0]["target"]

    def check_xml_references(self, part, root):
        for element in root.iter():
            for name, rid in element.attrib.items():
                if name.startswith("{" + R + "}") and rid:
                    self.relationship(part, rid)


def literal_number(value, **location):
    try:
        number = Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise AuditProblem("invalid_number", "A numeric cache/cell is not a finite decimal.", **location) from exc
    require(number.is_finite(), "invalid_number", "Non-finite numeric data is not supported.", **location)
    return number


def numeric_match(cached, source):
    """Return equality and whether a tiny binary64 serialization allowance was used."""
    if cached == source:
        return True, False
    if cached == cached.to_integral_value() and source == source.to_integral_value():
        return False, False
    try:
        left, right = float(cached), float(source)
        if not (math.isfinite(left) and math.isfinite(right)):
            return False, False
        tolerance = Decimal.from_float(max(math.ulp(left), math.ulp(right))) * 2
        allowed = abs(cached - source) <= tolerance
        return allowed, allowed
    except (OverflowError, InvalidOperation):
        return False, False


class Workbook:
    def __init__(self, data, label):
        self.package = Package(io.BytesIO(data), label)
        self.label = label
        self.sheets, self.loaded_sheets, self.shared_strings = {}, {}, None
        try:
            self.package.verify()
            self.rootpart = self.package.office_document()
            root = self.package.xml(self.rootpart)
            if root.tag != q(S, "workbook"):
                unsupported("workbook_namespace", "Workbook dialect is outside this audit.", workbook=label)
            for rels in self.package.rel_cache.values():
                if any("/externalLink" in rel["type"] for rel in rels.values()):
                    unsupported("workbook_external_links", "Embedded workbook has external data links.", workbook=label)
            for item in root.findall("s:sheets/s:sheet", NS):
                name = item.get("name")
                require(name and name not in self.sheets, "worksheet_name",
                        "Worksheet names must be present and unique.", workbook=label)
                rel = self.package.relationship(self.rootpart, item.get(q(R, "id")))
                if rel["external"] or not rel["type"].endswith("/worksheet"):
                    self.sheets[name] = None
                else:
                    self.sheets[name] = rel["target"]
            self.package.check_xml_references(self.rootpart, root)
        except Exception:
            self.close()
            raise

    def close(self):
        self.package.close()

    def strings(self):
        if self.shared_strings is None:
            rels = [r for r in self.package.relationships(self.rootpart).values()
                    if r["type"].endswith("/sharedStrings")]
            require(len(rels) == 1 and not rels[0]["external"], "shared_strings_relationship",
                    "A shared-string cell needs one internal sharedStrings part.", workbook=self.label)
            root = self.package.xml(rels[0]["target"])
            require(root.tag == q(S, "sst"), "shared_strings_root",
                    "Invalid shared-string table.", workbook=self.label)
            self.shared_strings = [
                "".join(t.text or "" for t in si.findall(".//s:t", NS))
                for si in root.findall("s:si", NS)
            ]
        return self.shared_strings

    def cell(self, sheet, address):
        require(sheet in self.sheets, "missing_worksheet",
                "Chart formula names a missing worksheet.", workbook=self.label, sheet=sheet)
        part = self.sheets[sheet]
        if part is None:
            unsupported("worksheet_type", "Referenced sheet is not an internal worksheet.",
                        workbook=self.label, sheet=sheet)
        if sheet not in self.loaded_sheets:
            root = self.package.xml(part)
            require(root.tag == q(S, "worksheet"), "worksheet_root",
                    "Invalid worksheet root.", workbook=self.label, sheet=sheet)
            cells = {}
            for cell in root.findall("s:sheetData/s:row/s:c", NS):
                coordinate = cell.get("r", "")
                require(re.fullmatch(r"[A-Z]{1,3}[1-9][0-9]*", coordinate) and coordinate not in cells,
                        "cell_address", "Invalid or duplicate worksheet cell address.",
                        workbook=self.label, sheet=sheet, cell=coordinate)
                cells[coordinate] = cell
            self.loaded_sheets[sheet] = cells
        cell = self.loaded_sheets[sheet].get(address)
        if cell is None:
            return "blank", None
        if cell.find("s:f", NS) is not None:
            unsupported("worksheet_formula", "Formula cells are not evaluated, even when a cached value exists.",
                        workbook=self.label, sheet=sheet, cell=address)
        kind = cell.get("t", "n")
        if kind == "inlineStr":
            return "text", "".join(t.text or "" for t in cell.findall("s:is//s:t", NS))
        value = cell.findtext("s:v", default="", namespaces=NS)
        if kind == "s":
            try:
                index = int(value)
                require(index >= 0, "shared_string_index", "Negative shared-string index.",
                        workbook=self.label, sheet=sheet, cell=address)
                return "text", self.strings()[index]
            except (ValueError, IndexError) as exc:
                raise AuditProblem("shared_string_index", "Invalid shared-string index.",
                                   workbook=self.label, sheet=sheet, cell=address) from exc
        if kind == "str":
            return "text", value
        if kind == "n" and value == "":
            return "blank", None
        if kind == "n":
            return "number", literal_number(value, workbook=self.label, sheet=sheet, cell=address)
        unsupported("worksheet_cell_type", "Cell type is outside literal text/numeric support.",
                    workbook=self.label, sheet=sheet, cell=address, cell_type=kind)


def column_number(column):
    value = 0
    for char in column.upper():
        value = value * 26 + ord(char) - 64
    return value


def column_name(number):
    name = ""
    while number:
        number, digit = divmod(number - 1, 26)
        name = chr(65 + digit) + name
    return name


def formula_cells(formula):
    if "[" in formula or "]" in formula:
        unsupported("external_chart_formula", "External workbook formulas are not followed.", formula=formula)
    expression = formula[1:] if formula.startswith("=") else formula
    match = re.fullmatch(
        r"(?:'((?:[^']|'')+)'|([^'!\[\]:,() ]+))!"
        r"(\$?[A-Za-z]{1,3}\$?[1-9][0-9]*)(?::(\$?[A-Za-z]{1,3}\$?[1-9][0-9]*))?",
        expression,
    )
    if not match:
        unsupported("chart_formula", "Only a single sheet and contiguous one-dimensional A1 range are supported.",
                    formula=formula)
    sheet = match.group(1).replace("''", "'") if match.group(1) is not None else match.group(2)
    def parse_cell(text):
        bits = re.fullmatch(r"\$?([A-Za-z]{1,3})\$?([1-9][0-9]*)", text)
        return column_number(bits.group(1)), int(bits.group(2))
    c1, r1 = parse_cell(match.group(3))
    c2, r2 = parse_cell(match.group(4) or match.group(3))
    if not (1 <= c1 <= c2 <= 16384 and 1 <= r1 <= r2 <= 1048576):
        unsupported("chart_formula_bounds", "Reference range is outside supported Excel bounds.", formula=formula)
    if c1 != c2 and r1 != r2:
        unsupported("chart_formula_2d", "Two-dimensional chart references are not supported.", formula=formula)
    count = (c2 - c1 + 1) * (r2 - r1 + 1)
    if count > MAX_REFERENCE_CELLS:
        unsupported("reference_limit", "Reference exceeds audit cell limit.", formula=formula)
    return sheet, [column_name(c) + str(r) for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)]


def compare_reference(ref, workbook, report, chart):
    numeric = ref.tag == q(C, "numRef")
    formula = ref.findtext("c:f", default="", namespaces=NS)
    if not formula:
        unsupported("chart_formula_missing", "Reference has no formula.", chart=chart)
    sheet, cells = formula_cells(formula)
    cache = ref.find("c:numCache" if numeric else "c:strCache", NS)
    if cache is None or cache.find("c:ptCount", NS) is None:
        unsupported("chart_cache_missing", "Reference has no complete cache metadata.", chart=chart, formula=formula)
    raw_count = cache.find("c:ptCount", NS).get("val", "")
    require(re.fullmatch(r"[0-9]+", raw_count), "cache_count", "Invalid cache point count.", chart=chart, formula=formula)
    count = int(raw_count)
    require(count == len(cells), "cache_count", "Cache point count differs from referenced range.",
            chart=chart, formula=formula, cache_count=count, cell_count=len(cells))
    points = {}
    for point in cache.findall("c:pt", NS):
        raw_index = point.get("idx", "")
        require(re.fullmatch(r"[0-9]+", raw_index), "cache_index", "Invalid cache point index.", chart=chart)
        index = int(raw_index)
        require(0 <= index < count and index not in points, "cache_index",
                "Duplicate or out-of-range cache index.", chart=chart, formula=formula, index=index)
        value = point.find("c:v", NS)
        if value is None:
            unsupported("chart_cache_missing", "Cache point has no value.", chart=chart, formula=formula, index=index)
        points[index] = value.text or ""
    complete = True
    for index, address in enumerate(cells):
        location = {"chart": chart, "workbook": workbook.label, "formula": formula,
                    "sheet": sheet, "cell": address, "index": index}
        try:
            kind, source_value = workbook.cell(sheet, address)
            cached = points.get(index)
            if kind == "blank":
                match = cached is None or cached == ""
            elif cached is None:
                unsupported("chart_cache_missing", "Nonblank workbook cell has no cached point.", **location)
            elif numeric:
                if kind != "number":
                    unsupported("reference_cell_type", "Numeric reference does not point to a literal numeric cell.", **location)
                match, roundoff = numeric_match(literal_number(cached, **location), source_value)
                if roundoff:
                    report.data["summary"]["numeric_roundoff_matches"] += 1
                    report.issue("numeric_serialization_roundoff",
                                 "Non-integer values differ by at most two binary64 ULPs; accepted with this explicit warning.",
                                 "warning", "chart_cache_workbook", **location,
                                 cache_value=cached, workbook_value=str(source_value))
            else:
                if kind != "text":
                    unsupported("reference_cell_type", "String reference needs literal text; formatted numeric labels are not evaluated.", **location)
                match = cached == source_value
            report.data["summary"]["compared_values"] += 1
            if match:
                report.data["summary"]["matched_values"] += 1
            else:
                complete = False
                report.issue("cache_workbook_mismatch", "Chart cache differs from its bound workbook cell.",
                             check="chart_cache_workbook", **location,
                             cache_value=cached,
                             workbook_value=None if source_value is None else str(source_value))
        except AuditProblem as exc:
            complete = False
            report.problem(exc, "chart_cache_workbook")
    report.data["summary"]["compared_references"] += 1
    return complete


def audit_chart_extensions(root, part, report):
    """Recognize two non-value Office leaves; do not remove or skip XML subtrees.

    Scope is deliberately narrower than the complete Office extension schemas.
    uniqueId (lower-case d) is a leaf carrying a required val, as documented in
    MS-ODRAWXML 5.20 and the SDK's Office2016 UniqueIdChartUniqueID class.
    showLeaderLines is documented in MS-ODRAWXML 2.2.1.2 Datalabels and the SDK's
    Office2013 ShowLeaderLines class. Only explicit val="0" is supported here.
    https://learn.microsoft.com/en-us/openspecs/office_standards/ms-odrawxml/40b8f1fc-b266-4f1f-90ec-d8ae7bafb140
    https://learn.microsoft.com/en-us/openspecs/office_standards/ms-odrawxml/80e97775-804a-4f7e-90a1-8e87e1734d83
    """
    parents = {child: parent for parent in root.iter() for child in parent}
    base = tuple(q(C, name) for name in ("chartSpace", "chart", "plotArea", "barChart", "ser"))
    id_paths = {base + (q(C, "extLst"),), base + (q(C, "dPt"), q(C, "extLst"))}
    labels_path = base + (q(C, "dLbls"), q(C, "extLst"))
    recognized, unverified, ids = [], [], set()
    for extension_list in root.iter(q(C, "extLst")):
        # Preserve the prior behavior for a genuinely empty extension list.
        if not len(extension_list) and not extension_list.attrib and not (extension_list.text or "").strip():
            continue
        chain, current = [], extension_list
        while current is not None:
            chain.append(current.tag)
            current = parents.get(current)
        path = tuple(reversed(chain))
        location = "/".join(tag.rsplit("}", 1)[-1] for tag in path)
        reason = "Unsupported extension-list structure, attributes or text."
        if not extension_list.attrib and len(extension_list) == 1 and not (extension_list.text or "").strip():
            extension = extension_list[0]
            if (extension.tag == q(C, "ext") and set(extension.attrib) == {"uri"}
                    and len(extension) == 1 and not (extension.text or "").strip()
                    and not (extension.tail or "").strip()):
                leaf = extension[0]
                uri, value = extension.get("uri"), leaf.get("val")
                reason = "Unsupported extension URI, QName, position, value or payload."
                if (set(leaf.attrib) == {"val"} and not len(leaf)
                        and not (leaf.text or "").strip() and not (leaf.tail or "").strip()):
                    kind = None
                    if (path in id_paths and uri == CHART_UNIQUE_ID_URI
                            and leaf.tag == q(C16, "uniqueId")
                            and re.fullmatch(r"\{[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\}", value)):
                        if value.upper() not in ids:
                            ids.add(value.upper())
                            kind = "uniqueId"
                        else:
                            reason = "Repeated uniqueId GUID is outside the supported identity-metadata scope."
                    elif (path == labels_path and uri == CHART_LEADER_LINES_URI
                            and leaf.tag == q(C15, "showLeaderLines") and value == "0"):
                        kind = "showLeaderLines"
                    if kind is not None:
                        recognized.append({"kind": kind, "path": location, "uri": uri,
                                           "qname": leaf.tag, "val": value})
                        continue
        unverified.append({"path": location, "reason": reason})
    if recognized:
        report.issue("chart_known_extensions",
                     "Exact Office identity metadata and/or explicitly disabled label leader lines were checked for data reconciliation only. Identity-dependent formatting and label visibility still require rendered review.",
                     "warning", "chart_cache_workbook", chart=part, extensions=recognized)
    if unverified:
        report.issue("chart_extensions", "Chart extensions outside the exact supported forms require separate verification.",
                     "not_run", "chart_cache_workbook", chart=part, extensions=unverified)


def audit_chart(package, part, pages, workbooks, report):
    info = {"part": part, "slides": pages, "workbook": None, "references": 0, "status": "not_run"}
    report.data["charts"].append(info)
    before = len(report.data["issues"])
    try:
        root = package.xml(part)
        if root.tag != q(C, "chartSpace"):
            unsupported("chart_dialect", "Only classic DrawingML chartSpace is supported.", chart=part)
        package.check_xml_references(part, root)
        externals = root.findall("c:externalData", NS)
        if len(externals) != 1:
            unsupported("chart_workbook_binding", "Chart needs exactly one externalData binding for workbook comparison.", chart=part)
        rel = package.relationship(part, externals[0].get(q(R, "id")), "package")
        if rel["external"]:
            unsupported("chart_external_workbook", "External workbook is not fetched or trusted.", chart=part)
        info["workbook"] = target = rel["target"]
        if not target.lower().endswith(".xlsx"):
            unsupported("workbook_format", "Only embedded XLSX workbooks are supported.", chart=part, workbook=target)
        if target not in workbooks:
            workbooks[target] = Workbook(package.read(target), target)
            report.data["summary"]["embedded_workbooks"] = len(workbooks)
        workbook = workbooks[target]
        audit_chart_extensions(root, part, report)
        if root.find(".//c:multiLvlStrRef", NS) is not None:
            report.issue("multi_level_categories", "Multi-level category references are not supported.",
                         "not_run", "chart_cache_workbook", chart=part)
        if root.find(".//c:numLit", NS) is not None or root.find(".//c:strLit", NS) is not None:
            report.issue("literal_chart_data", "Literal chart data has no independently bound workbook reference.",
                         "not_run", "chart_cache_workbook", chart=part)
        refs = [e for e in root.iter() if e.tag in {q(C, "numRef"), q(C, "strRef")}]
        info["references"] = len(refs)
        if not refs or not any(e.tag == q(C, "numRef") for e in refs):
            unsupported("numeric_chart_reference_missing", "No numeric workbook reference was found.", chart=part)
        for ref in refs:
            try:
                compare_reference(ref, workbook, report, part)
            except AuditProblem as exc:
                report.problem(exc, "chart_cache_workbook")
    except AuditProblem as exc:
        report.problem(exc, "chart_cache_workbook")
    statuses = [x["status"] for x in report.data["issues"][before:]]
    info["status"] = "fail" if "fail" in statuses else "not_run" if "not_run" in statuses else "pass"
    if info["status"] == "pass":
        report.data["summary"]["reconciled_chart_parts"] += 1


def large_picture_risk(slide, width, height):
    if not width or not height:
        return False
    for picture in slide.findall("p:cSld/p:spTree/p:pic", NS):
        transform = picture.find("p:spPr/a:xfrm", NS)
        if transform is None or transform.get("rot", "0") != "0":
            continue
        off, ext = transform.find("a:off", NS), transform.find("a:ext", NS)
        if off is None or ext is None:
            continue
        try:
            x, y, w, h = int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy"))
        except (TypeError, ValueError):
            continue
        intersection = max(0, min(width, x + w) - max(0, x)) * max(0, min(height, y + h) - max(0, y))
        if intersection >= width * height * 0.90:
            return True
    return False


def validate_contract(contract):
    require(isinstance(contract, dict), "contract_type", "Contract must be a JSON object.")
    unknown = sorted(set(contract) - CONTRACT_FIELDS)
    require(not unknown, "contract_unknown_fields", "Unknown contract fields are not ignored.", fields=unknown)
    for name, value in contract.items():
        require(type(value) is int and value >= 0, "contract_value",
                "Contract values must be non-negative integers (not booleans).", field=name)
    require(contract.get("schema_version", 1) == 1, "contract_version", "Only contract schema_version 1 is supported.")


def audit_pptx(path, contract=None, contract_sha256=None):
    report = Report(path)
    report.data["contract_sha256"] = contract_sha256
    package, workbooks = None, {}
    report.check("package_structure", "not_run", "ZIP CRC, content-type entries, internal relationship targets, required roots and ordered slide references.")
    report.check("chart_cache_workbook", "not_run", "Classic chart formula caches compared to their own bound embedded XLSX literal cells.", False)
    report.check("editability_contract", "not_run", "Optional minimum native-object counts; does not prove interactive Office editing.", False)
    for name, scope in {
        "rendered_layout": "No rendering or visual inspection is performed.",
        "office_editability": "No PowerPoint/Office interaction is performed.",
        "business_facts": "No comparison against BI or authoritative business sources is performed.",
    }.items():
        report.check(name, "not_run", scope, False)
    try:
        if contract is not None:
            validate_contract(contract)
        path = Path(path)
        with path.open("rb") as stream:
            pptx_bytes = stream.read(MAX_TOTAL + 1)
        if len(pptx_bytes) > MAX_TOTAL:
            unsupported("package_limit", "PPTX exceeds bounded audit size.")
        report.data["pptx_sha256"] = hashlib.sha256(pptx_bytes).hexdigest()
        package = Package(io.BytesIO(pptx_bytes), str(path))
        package.verify()
        presentation_part = package.office_document()
        presentation = package.xml(presentation_part)
        if presentation.tag != q(P, "presentation"):
            unsupported("presentation_dialect", "Only transitional PresentationML is supported.", part=presentation_part)
        package.check_xml_references(presentation_part, presentation)
        size = presentation.find("p:sldSz", NS)
        width = int(size.get("cx", "0")) if size is not None else 0
        height = int(size.get("cy", "0")) if size is not None else 0
        require(width > 0 and height > 0, "slide_size", "Presentation must declare positive slide dimensions.")
        chart_pages, seen_ids = {}, set()
        for index, entry in enumerate(presentation.findall("p:sldIdLst/p:sldId", NS), 1):
            sid = entry.get("id")
            require(sid and sid not in seen_ids, "slide_id", "Slide IDs must be present and unique.", slide=index)
            seen_ids.add(sid)
            rel = package.relationship(presentation_part, entry.get(q(R, "id")), "slide")
            require(not rel["external"], "external_slide", "Slide relationship must be internal.", slide=index)
            slide = package.xml(rel["target"])
            require(slide.tag == q(P, "sld"), "slide_root", "Invalid slide root.", slide=index, part=rel["target"])
            require(slide.find("p:cSld/p:spTree", NS) is not None, "slide_tree", "Slide has no shape tree.", slide=index)
            package.check_xml_references(rel["target"], slide)
            charts = slide.findall(".//c:chart", NS)
            item = {
                "index": index, "slide_id": sid, "part": rel["target"],
                "hidden": slide.get("show") == "0",
                "text_shapes": sum(1 for e in slide.findall(".//p:sp", NS) if e.find(".//a:t", NS) is not None),
                "tables": len(slide.findall(".//a:tbl", NS)),
                "pictures": len(slide.findall(".//p:pic", NS)),
                "native_chart_instances": len(charts), "chart_parts": [],
                "full_slide_picture_risk": large_picture_risk(slide, width, height),
            }
            for chart in charts:
                chart_rel = package.relationship(rel["target"], chart.get(q(R, "id")), "chart")
                require(not chart_rel["external"], "external_chart_part",
                        "Chart XML must be internal.", slide=index)
                chart_part = chart_rel["target"]
                item["chart_parts"].append(chart_part)
                chart_pages.setdefault(chart_part, []).append(index)
            for element in slide.iter():
                namespace, _, local = element.tag[1:].partition("}") if element.tag.startswith("{") else ("", "", element.tag)
                if local == "chart" and "chartex" in namespace.lower():
                    report.data["summary"]["extended_chart_instances"] += 1
                    report.issue("extended_chart", "ChartEx data comparison is not supported.",
                                 "not_run", "chart_cache_workbook", slide=index)
            if item["full_slide_picture_risk"]:
                report.data["summary"]["full_slide_picture_risk_slides"] += 1
                report.issue("large_picture_layer", "A picture covers at least 90% of the slide; inspect its role visually.",
                             "warning", "picture_risk", slide=index)
            report.data["slides"].append(item)
            for key in ("text_shapes", "tables", "pictures", "native_chart_instances"):
                report.data["summary"][key] += item[key]
        summary = report.data["summary"]
        summary["slides"] = len(report.data["slides"])
        summary["classic_chart_parts"] = len(chart_pages)
        report.check("package_structure", "pass", "ZIP CRC, content-type entries, internal relationship targets, required roots and ordered slide references.")
        for part, pages in chart_pages.items():
            audit_chart(package, part, pages, workbooks, report)
        if chart_pages or summary["extended_chart_instances"]:
            chart_statuses = [i["status"] for i in report.data["issues"] if i["check"] == "chart_cache_workbook"]
            state = "fail" if "fail" in chart_statuses else "not_run" if "not_run" in chart_statuses else "pass"
            report.check("chart_cache_workbook", state, "Classic chart formula caches compared to their own bound embedded XLSX literal cells.")
        if contract is not None:
            actual = {
                "expected_slide_count": summary["slides"],
                "min_native_charts": summary["native_chart_instances"],
                "min_text_shapes": summary["text_shapes"],
                "min_tables": summary["tables"],
            }
            passed = True
            for name, value in contract.items():
                if name == "schema_version":
                    continue
                ok = actual[name] == value if name == "expected_slide_count" else actual[name] >= value
                if not ok:
                    passed = False
                    report.issue("contract_mismatch", "Native-object contract was not met.",
                                 check="editability_contract", field=name, expected=value, actual=actual[name])
            report.check("editability_contract", "pass" if passed else "fail", "Optional count contract checked against actual PPTX parts; Office interaction remains unverified.")
    except AuditProblem as exc:
        report.problem(exc, "package_structure")
    except (OSError, zipfile.BadZipFile, ET.ParseError, ValueError, LookupError, RuntimeError) as exc:
        report.issue("input_or_package_error", str(exc), exception_type=type(exc).__name__)
    finally:
        for workbook in workbooks.values():
            workbook.close()
        if package is not None:
            package.close()
    return report.finish()


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise AuditProblem("arguments", message)


def main(argv=None):
    parser = JsonArgumentParser(description=__doc__)
    parser.add_argument("pptx")
    parser.add_argument("--contract", metavar="JSON_PATH")
    args = None
    try:
        args = parser.parse_args(argv)
        contract = None
        contract_sha256 = None
        if args.contract:
            contract_file = Path(args.contract)
            with contract_file.open("rb") as stream:
                contract_bytes = stream.read(1024 * 1024 + 1)
            require(len(contract_bytes) <= 1024 * 1024, "contract_limit", "Contract exceeds 1 MiB.")
            contract_sha256 = hashlib.sha256(contract_bytes).hexdigest()
            contract = json.loads(contract_bytes.decode("utf-8-sig"))
            validate_contract(contract)
        result = audit_pptx(args.pptx, contract, contract_sha256)
    except (AuditProblem, OSError, ValueError) as exc:
        report = Report(args.pptx if args else "")
        if isinstance(exc, AuditProblem):
            report.problem(exc, "editability_contract" if args and args.contract else "input")
        else:
            report.issue("input_error", str(exc), check="input", exception_type=type(exc).__name__)
        result = report.finish()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return {"pass": 0, "fail": 2, "not_run": 3}[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
