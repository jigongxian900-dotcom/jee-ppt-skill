"""Create a first-draft project from the already approved workbench freeze."""
import argparse
from hashlib import sha256
from pathlib import Path
import json

from workflow_gate import validate
from whole_slide_gate import ROUTE
from first_draft_review import POLICY
from image_first_gate import POLICY as IMAGE_POLICY
from brand_source_gate import load_manifest


def file_record(path, root):
    path = Path(path).resolve()
    relative = path.relative_to(root)
    data = path.read_bytes()
    if not data:
        raise ValueError("Empty input artifact.")
    return {"path": relative.as_posix(), "sha256": sha256(data).hexdigest()}


def bootstrap(frozen_path, *, root, author, style_mode, reference=None, brand_audit=None):
    root = Path(root).resolve()
    frozen_path = Path(frozen_path).resolve()
    file_record(frozen_path, root)
    doc = json.loads(frozen_path.read_text(encoding="utf-8-sig"))
    if not isinstance(doc, dict) or not doc.get("snapshot") or not doc.get("pages") or not doc.get("chapter_records"):
        raise ValueError("Provide the actual frozen workbench export with its snapshot, pages and chapter records.")
    if doc.get("task_mode") not in {"full_deck", "standalone_module"}:
        raise ValueError("For inherited modules use the parent project's design and intake.")
    if not isinstance(author, str) or not author.strip():
        raise ValueError("Name the draft author; a different reviewer will be needed.")
    if "design" in doc or "visual_intake" in doc or "production" in doc:
        raise ValueError("Do not restart an existing design or production manifest.")
    if style_mode not in {"explore", "fixed"}:
        raise ValueError("Set style_mode to explore or fixed.")
    if (style_mode == "fixed") != (reference is not None):
        raise ValueError("Only fixed style requires a named, actual style reference.")
    verdict = validate(doc, "content", root)
    if verdict["status"] != "pass":
        raise ValueError("Frozen manuscript is invalid: " + json.dumps(verdict["errors"], ensure_ascii=False))
    doc["author"] = author.strip()
    doc["visual_route"] = ROUTE
    from oil_brief_profile import POLICY as PROMPT_POLICY
    doc["visual_prompt_policy"] = PROMPT_POLICY
    doc["first_draft_review_policy"] = POLICY
    doc["image_first_policy"] = IMAGE_POLICY
    doc["delivery_intent"] = "whole_images"
    doc["visual_intake"] = {
        "style_mode": style_mode,
        "first_view": "whole_image",
        "frozen_source": file_record(frozen_path, root),
        "content_sha256": doc["content"]["sha256"],
    }
    if doc.get("brand_audit_required") is True and brand_audit is None:
        raise ValueError("Real-brand design requires inspected source and a brand audit before intake.")
    if brand_audit is not None:
        brand_rec = file_record(brand_audit, root)
        brand = load_manifest(root, brand_rec, required_market=doc.get("brand_market"))
        doc["visual_intake"]["brand_audit"] = brand_rec
        doc["visual_intake"]["brand_market"] = brand["market"]
    if reference is not None:
        doc["visual_intake"]["style_reference"] = file_record(reference, root)
    return doc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("frozen", type=Path)
    ap.add_argument("--author", required=True)
    ap.add_argument("--style-mode", choices=("explore", "fixed"), required=True)
    ap.add_argument("--reference", type=Path)
    ap.add_argument("--brand-audit", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    try:
        doc = bootstrap(args.frozen, root=args.out.resolve().parent, author=args.author,
                        style_mode=args.style_mode, reference=args.reference, brand_audit=args.brand_audit)
        # Exclusive creation protects any existing project and never rewrites the source.
        with args.out.open("x", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")
    except (OSError, TypeError, ValueError, KeyError) as exc:
        ap.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
