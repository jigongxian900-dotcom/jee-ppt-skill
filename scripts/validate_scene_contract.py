#!/usr/bin/env python3
"""Validate Page Spec + Scene cross-references and geometry. No rendering is performed."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any


def validate_documents(page_spec: dict[str, Any], scenes: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    if page_spec.get("schema_version") != "slide-master/page-spec-v1":
        errors.append("page_spec: unsupported schema_version")
    deck_id = page_spec.get("deck_id")
    if not isinstance(deck_id, str) or not deck_id:
        errors.append("page_spec: deck_id is required")
    sources = page_spec.get("sources")
    pages = page_spec.get("pages")
    if not isinstance(sources, list) or not isinstance(pages, list) or not pages:
        return errors + ["page_spec: sources and non-empty pages arrays are required"]

    def unique(values: list[Any], label: str) -> set[str]:
        found: set[str] = set()
        for value in values:
            if not isinstance(value, str) or not value:
                errors.append(f"{label}: empty or non-string ID")
            elif value in found:
                errors.append(f"{label}: duplicate ID {value}")
            else:
                found.add(value)
        return found

    source_ids = unique([s.get("source_id") for s in sources if isinstance(s, dict)], "source_id")
    page_ids = unique([p.get("page_id") for p in pages if isinstance(p, dict)], "page_id")
    claim_ids: set[str] = set()
    element_ids: set[str] = set()
    page_elements: dict[str, set[str]] = {}

    for page in pages:
        if not isinstance(page, dict):
            errors.append("page_spec: page entry must be an object")
            continue
        page_id = page.get("page_id")
        if not page.get("page_job"):
            errors.append(f"{page_id}: page_job is required")
        if not page.get("takeaway"):
            errors.append(f"{page_id}: takeaway is required")
        claims = page.get("claims", [])
        elements = page.get("elements", [])
        if not isinstance(claims, list) or not isinstance(elements, list):
            errors.append(f"{page_id}: claims and elements must be arrays")
            continue
        for claim in claims:
            if not isinstance(claim, dict):
                errors.append(f"{page_id}: claim entry must be an object")
                continue
            cid = claim.get("claim_id")
            if not isinstance(cid, str) or not cid or cid in claim_ids:
                errors.append(f"{page_id}: missing or duplicate claim_id {cid!r}")
            else:
                claim_ids.add(cid)
            refs = claim.get("source_refs", [])
            if not isinstance(refs, list):
                errors.append(f"{page_id}/{cid}: source_refs must be an array")
                continue
            for ref in refs:
                if ref not in source_ids:
                    errors.append(f"{page_id}/{cid}: unknown source_ref {ref}")
            if claim.get("status") in {"verified", "derived"} and not refs:
                errors.append(f"{page_id}/{cid}: {claim.get('status')} claim requires source_refs")
            if claim.get("status") == "derived" and not claim.get("formula"):
                errors.append(f"{page_id}/{cid}: derived claim requires formula")

        local_elements: set[str] = set()
        for element in elements:
            if not isinstance(element, dict):
                errors.append(f"{page_id}: element entry must be an object")
                continue
            eid = element.get("element_id")
            if not isinstance(eid, str) or not eid or eid in element_ids:
                errors.append(f"{page_id}: missing or duplicate element_id {eid!r}")
            else:
                element_ids.add(eid)
                local_elements.add(eid)
            for field in ("source_refs", "data_refs"):
                refs = element.get(field, [])
                if not isinstance(refs, list):
                    errors.append(f"{page_id}/{eid}: {field} must be an array")
                    continue
                for ref in refs:
                    if field == "source_refs" and ref not in source_ids:
                        errors.append(f"{page_id}/{eid}: unknown source_ref {ref}")
                    if field == "data_refs" and ref not in source_ids and ref not in {c.get("claim_id") for c in claims if isinstance(c, dict)}:
                        errors.append(f"{page_id}/{eid}: unknown data_ref {ref}")
            if element.get("on_change") not in {"recompute", "rebuild_geometry", "recheck_claim", "rebuild_asset", "manual_review", "none"}:
                errors.append(f"{page_id}/{eid}: on_change is missing or unsupported")
        page_elements[page_id] = local_elements

    all_refs = claim_ids | element_ids
    for page in pages:
        if not isinstance(page, dict):
            continue
        page_id = page.get("page_id")
        for element in page.get("elements", []):
            if isinstance(element, dict):
                for ref in element.get("depends_on", []):
                    if ref not in all_refs:
                        errors.append(f"{page_id}/{element.get('element_id')}: unknown dependency {ref}")
        notes = page.get("speaker_notes", {})
        if isinstance(notes, dict):
            for ref in notes.get("depends_on", []):
                if ref not in all_refs:
                    errors.append(f"{page_id}: speaker_notes has unknown dependency {ref}")

    scene_ids: set[str] = set()
    for scene in scenes:
        if not isinstance(scene, dict):
            errors.append("scene: entry must be an object")
            continue
        if scene.get("schema_version") != "slide-master/scene-v1":
            errors.append("scene: unsupported schema_version")
        if scene.get("deck_id") != deck_id:
            errors.append(f"scene: deck_id mismatch {scene.get('deck_id')!r}")
        page_id = scene.get("page_id")
        if page_id not in page_ids:
            errors.append(f"scene: unknown page_id {page_id!r}")
        canvas = scene.get("canvas", {})
        try:
            width, height = float(canvas["width"]), float(canvas["height"])
            if not math.isfinite(width) or not math.isfinite(height) or width <= 0 or height <= 0:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            errors.append(f"{page_id}: canvas width and height must be finite positive numbers")
            continue
        local_objects: set[str] = set()
        objects = scene.get("objects", [])
        if not isinstance(objects, list):
            errors.append(f"{page_id}: objects must be an array")
            continue
        for obj in objects:
            if not isinstance(obj, dict):
                errors.append(f"{page_id}: scene object must be an object")
                continue
            oid = obj.get("object_id")
            if not isinstance(oid, str) or not oid or oid in scene_ids:
                errors.append(f"{page_id}: missing or duplicate object_id {oid!r}")
            else:
                scene_ids.add(oid)
                local_objects.add(oid)
            element_ref = obj.get("element_ref")
            if element_ref not in page_elements.get(page_id, set()):
                errors.append(f"{page_id}/{oid}: element_ref {element_ref!r} does not exist on this page")
            bbox = obj.get("bbox")
            if not isinstance(bbox, list) or len(bbox) != 4:
                errors.append(f"{page_id}/{oid}: bbox must be [x, y, width, height]")
                continue
            try:
                x, y, w, h = [float(v) for v in bbox]
                if not all(math.isfinite(v) for v in (x, y, w, h)) or w <= 0 or h <= 0:
                    raise ValueError
                if x < 0 or y < 0 or x + w > width or y + h > height:
                    errors.append(f"{page_id}/{oid}: bbox is outside the canvas")
            except (TypeError, ValueError):
                errors.append(f"{page_id}/{oid}: bbox values must be finite numbers with positive size")
            for ref in obj.get("source_refs", []):
                if ref not in source_ids:
                    errors.append(f"{page_id}/{oid}: unknown source_ref {ref}")
            for ref in obj.get("data_refs", []):
                if ref not in source_ids and ref not in claim_ids:
                    errors.append(f"{page_id}/{oid}: unknown data_ref {ref}")
        for edge in scene.get("relationships", []):
            if not isinstance(edge, dict):
                errors.append(f"{page_id}: relationship entry must be an object")
            elif edge.get("from") not in local_objects or edge.get("to") not in local_objects:
                errors.append(f"{page_id}: relationship references unknown object")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--page-spec", required=True, type=Path)
    parser.add_argument("--scene", action="append", default=[], type=Path, help="Scene JSON; repeat for multiple pages")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    report: dict[str, Any] = {"schema": "slide-master/contract-audit-v1", "inputs": [], "status": "not_run", "errors": []}
    try:
        docs = []
        for path in [args.page_spec, *args.scene]:
            raw = path.read_bytes()
            docs.append(json.loads(raw.decode("utf-8-sig")))
            report["inputs"].append({"path": str(path), "sha256": hashlib.sha256(raw).hexdigest()})
        errors = validate_documents(docs[0], docs[1:])
        report["errors"] = errors
        report["status"] = "fail" if errors else "pass"
    except Exception as exc:
        report["status"] = "fail"
        report["errors"] = [f"input_error: {type(exc).__name__}: {exc}"]
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if report["status"] == "pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())
