"""Image-first formal production boundary. Validates records and actual bytes, not provenance attestations."""
from pathlib import Path
from first_draft_review import _artifact

POLICY = "whole_image_before_native_v1"
STANDARDS = {"render_review_v1", "source_exact_v1", POLICY}


def requires_formal_route(source):
    if (source.get("visual_route") == "whole_slide_v1" or source.get("image_first_policy") == POLICY
        or "reconstruction_lock_sha256" in source or source.get("first_draft_standard") in STANDARDS):
        return True
    return any(isinstance(p, dict) and (p.get("visual_route") == "whole_slide_v1"
               or p.get("first_draft_standard") in STANDARDS)
               for p in source.get("pages", []))


def generation_errors(project, root, page_ids):
    policy = project.get("image_first_policy")
    if policy is None:
        return []
    def err(code, scope, message):
        return {"code": code, "scope": scope, "message": message}
    if policy != POLICY:
        return [err("image_first_policy", "project", "Unknown image-first workflow policy.")]
    root = Path(root).resolve()
    errors = []
    intent = project.get("delivery_intent")
    if intent not in {"whole_images", "editable_after_visual"}:
        errors.append(err("image_first_intent", "project", "Use whole images or approved editable reconstruction."))
    for page in project.get("pages", []):
        if page.get("slide_id") not in page_ids:
            continue
        sid = page["slide_id"]
        sel = page.get("selected_visual") or {}
        gen = sel.get("generation")
        req = sel.get("request_record") or {}
        if not isinstance(gen, dict) or (gen.get("medium") != "image_generation"
            or gen.get("canvas") != "whole_slide" or not isinstance(gen.get("backend"), str)
            or not gen["backend"].strip() or gen.get("request_sha256") != req.get("sha256")
            or gen.get("output_sha256") != sel.get("sha256")):
            errors.append(err("original_image_receipt_missing", sid,
                "Register the generated full-slide image and its actual request. Office/HTML screenshots and chart tests are not originals."))
            continue
        try:
            _artifact(root, gen.get("raw_output"))
            _artifact(root, req)
            if gen["raw_output"]["sha256"] != gen["output_sha256"]:
                raise ValueError("selected file differs from registered image")
        except (OSError, ValueError, TypeError, RuntimeError):
            errors.append(err("original_image_changed", sid,
                "Selected design needs the same current bytes as the registered generated image."))
    return errors


def validate_native_handoff(project, root):
    """Native output is optional; it is never the first-look artifact for formal image-first work."""
    if project.get("image_first_policy") != POLICY:
        raise ValueError("New formal source requires an image-first project.")
    if project.get("engineering_only") or project.get("experiment_only"):
        raise ValueError("Technical or experimental evidence cannot authorize a formal build.")
    if project.get("delivery_intent") != "editable_after_visual":
        raise ValueError("Image-only delivery does not authorize an editable build.")
    oversight = project.get("editable_handoff")
    if not isinstance(oversight, dict) or oversight.get("approved") is not True or not project.get("owner") or (
        oversight.get("by") != project["owner"] or not isinstance(oversight.get("record_id"), str)
        or not oversight["record_id"].strip()):
        raise ValueError("No confirmed request to reconstruct these visual drafts as editable.")
    manifest = [{"slide_id":p.get("slide_id"),"image_sha256":(p.get("selected_visual") or {}).get("sha256")}
                for p in project.get("pages",[])]
    if not manifest or oversight.get("selected_visuals") != manifest:
        raise ValueError("Editable confirmation does not match the current ordered visual designs.")
    errors = generation_errors(project, root, {p["slide_id"] for p in manifest})
    if errors:
        raise ValueError("Editable build lacks original generated visuals: " +
                         "; ".join(x["scope"]+" "+x["code"] for x in errors))


def main():
    import argparse
    import json
    from zipfile import BadZipFile
    import reconstruction_evidence as proof

    parser = argparse.ArgumentParser(description="Lock generated pages before reconstruction or verify an internal experiment.")
    parser.add_argument("command", choices=("coverage", "freeze", "experiment"))
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--source", type=Path, help="Original task text for coverage")
    parser.add_argument("--briefs", type=Path, help="Ordered slide briefs for coverage")
    args = parser.parse_args()
    try:
        if args.command == "coverage":
            from brief_coverage import check
            if not args.source or not args.briefs:
                raise ValueError("Coverage needs --source and --briefs")
            result = check(args.source, args.manifest, args.briefs)
            print(json.dumps(result))
            return 2 if result["missing"] else 0
        if args.source or args.briefs:
            raise ValueError("Use coverage to compare the original task. For freeze, register coverage in inputs.")
        result = proof.freeze(args.manifest) if args.command == "freeze" else proof.experiment(args.manifest)
    except (OSError, KeyError, ValueError, TypeError, AttributeError, IndexError, BadZipFile, ImportError) as exc:
        print(json.dumps({"status": "blocked", "ready": False, "error": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
