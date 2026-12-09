#!/usr/bin/env python3
"""Resolve declared downstream dependencies after a source, claim, or element changes."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict, deque
from pathlib import Path
from typing import Any


def resolve_impact(page_spec: dict[str, Any], changed_refs: list[str], scenes: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    sources = {s["source_id"] for s in page_spec.get("sources", []) if isinstance(s, dict) and s.get("source_id")}
    known: set[str] = set(sources)
    reverse: dict[str, set[str]] = defaultdict(set)
    node_info: dict[str, dict[str, Any]] = {}

    for page in page_spec.get("pages", []):
        if not isinstance(page, dict):
            continue
        page_id = page.get("page_id")
        for claim in page.get("claims", []):
            if not isinstance(claim, dict) or not claim.get("claim_id"):
                continue
            cid = claim["claim_id"]
            known.add(cid)
            node_info[cid] = {"kind": "claim", "page_id": page_id, "status": claim.get("status")}
            for ref in claim.get("source_refs", []):
                reverse[ref].add(cid)
        for element in page.get("elements", []):
            if not isinstance(element, dict) or not element.get("element_id"):
                continue
            eid = element["element_id"]
            known.add(eid)
            node_info[eid] = {
                "kind": "element",
                "page_id": page_id,
                "element_kind": element.get("kind"),
                "on_change": element.get("on_change", "manual_review")
            }
            dependencies = set(element.get("source_refs", [])) | set(element.get("data_refs", [])) | set(element.get("depends_on", []))
            for ref in dependencies:
                reverse[ref].add(eid)
        notes = page.get("speaker_notes", {})
        if isinstance(notes, dict) and notes.get("depends_on"):
            note_id = f"notes:{page_id}"
            known.add(note_id)
            node_info[note_id] = {"kind": "speaker_notes", "page_id": page_id}
            for ref in notes.get("depends_on", []):
                reverse[ref].add(note_id)

    unknown = [ref for ref in changed_refs if ref not in known]
    if unknown:
        raise ValueError("Unknown changed reference(s): " + ", ".join(unknown))

    # Include the edited node itself even if nothing depends on it.
    affected: set[str] = set(changed_refs).intersection(node_info)
    queue = deque(changed_refs)
    visited = set(changed_refs)
    while queue:
        ref = queue.popleft()
        for downstream in reverse.get(ref, set()):
            if downstream not in affected:
                affected.add(downstream)
            if downstream not in visited:
                visited.add(downstream)
                queue.append(downstream)

    page_map: dict[str, dict[str, Any]] = {}
    for ref in affected:
        info = node_info.get(ref, {})
        page_id = info.get("page_id")
        if not page_id:
            continue
        bucket = page_map.setdefault(page_id, {"claims": [], "elements": [], "speaker_notes": False})
        if info.get("kind") == "claim":
            bucket["claims"].append(ref)
        elif info.get("kind") == "element":
            bucket["elements"].append({
                "element_id": ref,
                "kind": info.get("element_kind"),
                "on_change": info.get("on_change")
            })
        elif info.get("kind") == "speaker_notes":
            bucket["speaker_notes"] = True

    scene_objects = []
    for scene in scenes or []:
        page_id = scene.get("page_id")
        affected_ids = {e["element_id"] for e in page_map.get(page_id, {}).get("elements", [])}
        for obj in scene.get("objects", []):
            if obj.get("element_ref") in affected_ids:
                scene_objects.append({
                    "page_id": page_id,
                    "object_id": obj.get("object_id"),
                    "element_ref": obj.get("element_ref")
                })

    return {
        "schema": "slide-master/impact-report-v1",
        "changed_refs": changed_refs,
        "untraced_changed_sources": sorted(ref for ref in set(changed_refs) & sources if not reverse.get(ref)),
        "affected_pages": [
            {
                "page_id": page_id,
                "claims": sorted(info["claims"]),
                "elements": sorted(info["elements"], key=lambda x: x["element_id"]),
                "speaker_notes": info["speaker_notes"]
            }
            for page_id, info in sorted(page_map.items())
        ],
        "affected_scene_objects": sorted(scene_objects, key=lambda x: (x["page_id"], x["object_id"] or "")),
        "notice": "This is a declared-dependency impact list, not proof that all semantic effects were registered. If a dependency is missing or ambiguous, expand review to the full page or deck. No files are rebuilt."
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--page-spec", required=True, type=Path)
    parser.add_argument("--changed", action="append", required=True, help="Changed source_id, claim_id, or element_id; repeat as needed")
    parser.add_argument("--scene", action="append", default=[], type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        page_spec = json.loads(args.page_spec.read_text(encoding="utf-8-sig"))
        scenes = [json.loads(p.read_text(encoding="utf-8-sig")) for p in args.scene]
        result = resolve_impact(page_spec, args.changed, scenes)
        result["status"] = "pass"
    except Exception as exc:
        result = {"schema": "slide-master/impact-report-v1", "status": "fail", "error": f"{type(exc).__name__}: {exc}"}
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if result.get("status") == "pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())
