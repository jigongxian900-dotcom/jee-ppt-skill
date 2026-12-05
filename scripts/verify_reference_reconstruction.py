"""Validate that a human/agent fidelity review refers to the actual reviewed files."""
import argparse
import hashlib
import json
import re
from pathlib import Path

REQUIRED_FILE_ROLES = {"source", "reference", "html", "office", "pptx"}
CROP_ROLES = ("reference", "html", "office")
DIGEST = re.compile(r"[0-9a-f]{64}")

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def criterion_sha(rule):
    frozen = {k: rule[k] for k in ("id", "region", "expect", "return_if")}
    if "crop_fraction" in rule:
        frozen["crop_fraction"] = rule["crop_fraction"]
    return hashlib.sha256(json.dumps(frozen, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()


def crop_fraction(rule):
    box = rule["crop_fraction"]
    if (not isinstance(box, list) or len(box) != 4
            or not all(type(value) in (int, float) and 0 <= value <= 1 for value in box)
            or box[2] <= 0 or box[3] <= 0 or box[0] + box[2] > 1 or box[1] + box[3] > 1):
        raise ValueError("crop_fraction needs [left, top, width, height] inside the slide, using fractions from 0 to 1")
    return box


def make_region_previews(manifest, out_dir):
    from PIL import Image, ImageDraw, ImageOps

    root = manifest.resolve().parent
    spec = json.loads(manifest.read_text(encoding="utf-8-sig"))
    if spec.get("schema") != "slide-master/reference-fidelity-v1":
        raise ValueError("Unknown reference-fidelity manifest")
    previews = []
    for index, page in enumerate(spec["pages"], 1):
        regions = [(number, rule) for number, rule in enumerate(page["criteria"], 1) if "crop_fraction" in rule]
        if not regions:
            continue
        images = []
        for role in CROP_ROLES:
            entry = page["files"][role]
            rel = Path(entry["path"])
            path = (root / rel).resolve()
            if rel.is_absolute() or not path.is_relative_to(root) or sha(path) != entry["sha256"]:
                raise ValueError(f"{page['id']}: stale or invalid {role} image")
            with Image.open(path) as image:
                images.append(ImageOps.exif_transpose(image).convert("RGB"))
        width, height = max((image.size for image in images), key=lambda size: size[0])
        if any(abs(image.height - image.width * height / width) > 1 for image in images):
            raise ValueError(f"{page['id']}: crop comparison needs matching slide aspect ratios")
        scaled = [image.resize((width, height), Image.Resampling.LANCZOS) for image in images]
        for number, rule in regions:
            x, y, w, h = crop_fraction(rule)
            crop = (round(x*width), round(y*height), round((x+w)*width), round((y+h)*height))
            pane_width, pane_height = crop[2] - crop[0], crop[3] - crop[1]
            if min(pane_width, pane_height) < 1:
                raise ValueError(f"{page['id']}/{rule['id']}: crop is smaller than a pixel")
            pane = Image.new("RGB", (pane_width*3 + 24, pane_height + 26), "#eceff2")
            labels = ImageDraw.Draw(pane)
            for column, (image, role) in enumerate(zip(scaled, ("Reference", "Browser", "PowerPoint"))):
                offset = column * (pane_width + 12)
                labels.text((offset + 4, 7), role, fill="#17212f")
                pane.paste(image.crop(crop), (offset, 26))
            path = out_dir / f"p{index:02d}-region{number:02d}.png"
            out_dir.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                pane.save(stream, format="PNG")
            previews.append({"page": page["id"], "criterion": rule["id"], "file": str(path)})
    return previews


def check(manifest):
    root = manifest.resolve().parent
    spec = json.loads(manifest.read_text(encoding="utf-8-sig"))
    errors, pending, seen = [], [], set()
    if spec.get("schema") != "slide-master/reference-fidelity-v1":
        return 2, {"errors": ["unknown schema"], "pending": []}
    pages = spec.get("pages", [])
    if not pages:
        errors.append("no pages")
    for row in pages:
        page = row.get("id")
        if not isinstance(page, str) or not page or page in seen:
            errors.append(f"invalid or repeated page id: {page!r}")
            continue
        seen.add(page)
        files = row.get("files", {})
        for role in sorted(REQUIRED_FILE_ROLES):
            entry = files.get(role)
            if not entry:
                pending.append(f"{page}: missing {role}")
                continue
            rel = Path(entry["path"])
            dest = (root / rel).resolve()
            digest = entry.get("sha256", "")
            if rel.is_absolute() or not dest.is_relative_to(root) or not DIGEST.fullmatch(digest):
                errors.append(f"{page}: invalid {role} mapping")
            elif not dest.is_file() or sha(dest) != digest:
                errors.append(f"{page}: stale or missing {role}")
        criteria = row.get("criteria", [])
        ids = [rule.get("id") for rule in criteria]
        if not ids or any(not isinstance(k, str) or not k.strip() for k in ids) or len(ids) != len(set(ids)):
            errors.append(f"{page}: empty or duplicate criteria")
        for rule in criteria:
            label = f"{page}/{rule.get('id')}"
            if not all(isinstance(rule.get(k), str) and rule[k].strip() for k in ("region", "expect", "return_if")):
                errors.append(f"{label}: missing region, expected relationship, or return condition")
            if "crop_fraction" in rule:
                try:
                    crop_fraction(rule)
                except ValueError as exc:
                    errors.append(f"{label}: {exc}")
            for stage in ("html", "office"):
                observed = rule.get(stage, {})
                status = observed.get("status", "not_run")
                if status not in ("pass", "fail", "not_run"):
                    errors.append(f"{label}: invalid {stage} status")
                elif status == "not_run":
                    pending.append(f"{label}: {stage} not_run")
                else:
                    if not all(isinstance(observed.get(k), str) and observed[k].strip() for k in ("reviewer", "method", "observation")):
                        errors.append(f"{label}: {stage} review lacks observation, reviewer or method")
                    # Each stage's decision is tied to its own screenshot and the original crop/source.
                    roles = {"source", "reference", "html"} if stage == "html" else REQUIRED_FILE_ROLES
                    expected = {role: files.get(role, {}).get("sha256") for role in roles}
                    if (None in expected.values() or observed.get("hashes") != expected
                        or observed.get("criterion_sha256") != criterion_sha(rule)):
                        errors.append(f"{label}: {stage} review belongs to a different build")
                    if status == "fail":
                        errors.append(f"{label}: {stage} observed fail")
    return (2 if errors else 3 if pending else 0), {"errors": errors, "pending": pending}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("--regions-out", type=Path, help="Save equal-scale crops of the reference and both actual renders")
    args = ap.parse_args()
    try:
        code, result = check(args.manifest)
        if args.regions_out:
            result["region_previews"] = make_region_previews(args.manifest, args.regions_out)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        code, result = 2, {"errors": [str(exc)], "pending": []}
    print(json.dumps({"status": {0: "pass", 2: "fail", 3: "not_run"}[code], **result}, ensure_ascii=False))
    return code

if __name__ == "__main__":
    raise SystemExit(main())
