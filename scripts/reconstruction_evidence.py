"""Offline evidence for the full-image, clean-plate and editable-text workflow.

Checks the order and binding of local files. It cannot identify a generator,
certify an observation, or authenticate a user.
"""
from hashlib import sha256
import json
from pathlib import Path
import re
from time import time_ns
from unicodedata import normalize

from PIL import Image
from first_draft_review import _artifact, _present

SCHEMA = "jee-ppt/reconstruction-v1"


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def compact(text):
    return "".join(normalize("NFKC", text).split())


def local(root, name):
    need(_present(name) and not Path(name).is_absolute(), "Expected relative evidence path")
    file = (root / name).resolve()
    need(file.is_relative_to(root) and file.is_file(), f"Missing or nonlocal evidence: {name}")
    return file


def record(file, root):
    data = file.read_bytes()
    need(data, f"Empty file: {file.name}")
    return {"path": file.relative_to(root).as_posix(), "sha256": sha256(data).hexdigest()}


def raster(file):
    with Image.open(file) as image:
        need(image.format in ("PNG", "JPEG", "WEBP") and image.width >= 1200
             and abs(image.width / image.height - 16 / 9) < .02,
             f"Expected an actual full-size 16:9 still image: {file.name}")
        return sha256(image.convert("RGB").tobytes()).hexdigest()


def snapshot(path, *, creating=False):
    """Bind input paths, current bytes and copy, in reading order."""
    root = path.parent
    plan = load(path)
    need(_present(plan["run_id"]), "Missing run ID")
    backend = plan["backend"]
    need(_present(backend) and not re.search(
        r"html|browser|chrom(e|ium)|playwright|svg|screenshot|render|engineering|preview|powerpoint|office|pptx|canvas|native",
        backend, re.I), "Expected the image-generation backend, not a preview or renderer")
    need(not plan.get("engineering_only") and plan.get("medium", "image_generation") == "image_generation"
         and plan.get("canvas", "whole_slide") == "whole_slide", "Expected whole-slide generation")
    source = local(root, plan["source"])
    refs = load(source)
    if isinstance(refs, dict):
        need(not refs.get("engineering_only"), "Engineering source cannot be a production receipt")
        refs = refs["pages"]
    pages = plan["pages"]
    need(isinstance(pages, list) and pages and len(refs) == len(pages), "Source coverage mismatch")
    coverage = {}
    if "coverage" in plan:
        from brief_coverage import check
        task, rules = (local(root, plan["coverage"][k]) for k in ("task", "requirements"))
        result = check(task, rules, source)
        need(not result["missing"], "Uncovered source requirements: " + json.dumps(
            result["missing"], ensure_ascii=False))
        coverage["coverage"] = {"task": record(task, root), "requirements": record(rules, root),
                                "checked": len(result["checked"])}
    ordered, ids, images, plates = [], set(), set(), set()
    for page, brief in zip(pages, refs):
        sid = page["slide_id"]
        need(_present(sid) and sid == brief["id"] and sid not in ids, "Stale or duplicate slide ID")
        need(not brief.get("engineering_only") and not page.get("engineering_only")
             and page.get("canvas", "whole_slide") == "whole_slide"
             and page.get("medium", "image_generation") == "image_generation",
             "Engineering pages cannot serve as original images")
        ids.add(sid)
        files = {key: local(root, page[key]) for key in ("request", "raw", "plate_request", "plate")}
        raw, plate = files["raw"], files["plate"]
        if creating:
            need(max(source.stat().st_mtime_ns, files["request"].stat().st_mtime_ns)
                 <= raw.stat().st_mtime_ns <= plate.stat().st_mtime_ns
                 and files["plate_request"].stat().st_mtime_ns <= plate.stat().st_mtime_ns,
                 f"{sid}: source or request newer than original, or plate predates generation")
        copy = brief["on_slide"]
        prompt = compact(files["request"].read_text(encoding="utf-8-sig"))
        removal = compact(files["plate_request"].read_text(encoding="utf-8-sig"))
        need(isinstance(copy, list) and copy and all(_present(t) and compact(t) in prompt for t in copy),
             f"{sid}: submitted request lacks source copy")
        need(removal and removal != prompt, f"{sid}: expected a separate clean-plate request")
        raw_pixels, plate_pixels = raster(raw), raster(plate)
        need(raw_pixels != plate_pixels and raw_pixels not in (images | plates) and plate_pixels not in images,
             f"{sid}: original reused as plate or across pages")
        images.add(raw_pixels)
        plates.add(plate_pixels)
        ordered.append({"slide_id": sid, "on_slide": copy,
                        **{k: record(v, root) for k, v in files.items()}})
    return {"schema": SCHEMA, "run_id": plan["run_id"], "backend": backend,
            "inputs": record(path, root), "source": record(source, root), "pages": ordered, **coverage}


def freeze(path):
    path = path.resolve()
    dest = path.with_suffix(".lock.json")
    need(not dest.exists(), "Lock exists. Keep the previous run and use a new input name")
    lock = snapshot(path, creating=True)
    lock["locked_ns"] = time_ns()
    with dest.open("x", encoding="utf-8") as stream:
        json.dump(lock, stream, ensure_ascii=False, indent=2)
    return {"status": "inputs_locked", "lock": record(dest, path.parent), "ready": False}


def read_lock(path):
    frozen = load(path)
    stamp = frozen.pop("locked_ns")
    need(type(stamp) is int and 0 < stamp <= time_ns(), "Invalid lock time")
    current = snapshot(local(path.parent, frozen["inputs"]["path"]))
    need(frozen == current, "Input, request, image or plate changed since freeze")
    return current, stamp


def verify_project_lock(project, root, source):
    """Protect the approved order and actual prompt before a formal native build."""
    path, _ = _artifact(Path(root).resolve(), project.get("reconstruction_lock"))
    need(source.get("reconstruction_lock_sha256") == project["reconstruction_lock"]["sha256"],
         "Bind the production source to the same pre-build lock")
    frozen, _ = read_lock(path)
    need(len(frozen["pages"]) == len(project["pages"]), "Reconstruction lock page count changed")
    for row, approved in zip(frozen["pages"], project["pages"]):
        visual = approved["selected_visual"]
        receipt, _ = _artifact(Path(root).resolve(), visual["request_record"])
        need(approved["slide_id"] == row["slide_id"] and visual["sha256"] == row["raw"]["sha256"]
             and visual["generation"]["backend"] == frozen["backend"]
             and load(receipt)["prompt_sha256"] == row["request"]["sha256"],
             f"{row['slide_id']}: lock differs from the approved generation")


def shapes_in(shapes):
    for shape in shapes:
        if shape._element.xpath("./*/p:cNvPr[@hidden='1' or @hidden='true']"):
            continue
        if hasattr(shape, "shapes"):
            yield from shapes_in(shape.shapes)
        else:
            yield shape


def native_text(prs, index, page):
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    width, height = prs.slide_width, prs.slide_height
    sid = page["slide_id"]
    need(abs(width / height - 16 / 9) < .02, "PPTX canvas differs from selected images")
    text, plates = {}, 0
    for shape in shapes_in(prs.slides[index].shapes):
        if not (shape.width > 0 and shape.height > 0 and shape.left < width and shape.top < height
                and shape.left + shape.width > 0 and shape.top + shape.height > 0):
            continue
        if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
            digest = sha256(shape.image.blob).hexdigest()
            need(digest != page["raw"]["sha256"], f"{sid}: generated page pasted into PPTX")
            if (shape.left <= width * .02 and shape.top <= height * .02
                    and shape.left + shape.width >= width * .98 and shape.top + shape.height >= height * .98):
                need(digest == page["plate"]["sha256"], f"{sid}: unregistered full-page image")
                plates += 1
        elif shape.has_text_frame and compact(shape.text):
            text[shape.shape_id] = compact(shape.text)
        elif shape.has_table:
            text[shape.shape_id] = compact("".join(c.text for c in shape.table.iter_cells()))
    need(plates == 1, f"{sid}: expected the locked clean plate as the full-page image")
    need(text, f"{sid}: no native editable text")
    return text


def changed_text(row, original, edited):
    sid = row["slide_id"]
    edits = row["changes"]
    need(isinstance(edits, list) and edits, f"{sid}: missing saved edit")
    for change in edits:
        before, after = compact(change["before"]), compact(change["after"])
        need(before and after and before != after and any(
            before in text and after in edited.get(key, "") and edited[key] != text
            and edited[key].count(after) > text.count(after) for key, text in original.items()),
            f"{sid}: edit not found on the same reopened object: {before} -> {after}")


def experiment(path, *, formal=None):
    """Check evidence only. This path does not create or consume owner approval."""
    from pptx import Presentation
    from pptx.exc import PackageNotFoundError
    from lxml.etree import XMLSyntaxError
    from chart_edit_evidence import direct_labels, page_edits
    path = path.resolve()
    root, plan = path.parent, load(path)
    need(not plan.get("engineering_only"), "Engineering previews are not reconstructions")
    lockfile = local(root, plan["lock"])
    frozen, stamp = read_lock(lockfile)
    lockhash = record(lockfile, root)["sha256"]
    for field in ("renderer", "editor", "author", "reviewer"):
        need(_present(plan[field]), f"Missing {field}")
    need(plan["reviewer"].strip().casefold() != plan["author"].strip().casefold(),
         "Independent observations required")
    need(not re.search(r"html|browser|chrom(e|ium)|svg|playwright|engineering|preview", plan["renderer"], re.I),
         "Review a real slide render")
    files = [_artifact(root, plan[role])[0] for role in ("pptx", "edited")]
    for file in files:
        need(file.suffix.casefold() == ".pptx" and file.stat().st_mtime_ns >= stamp,
             "Expected a PPTX created after the lock")
        product = file.parent / "production.json"
        if product.exists():
            need(not load(product).get("engineering_only"), "Engineering-only production folder")
    need(plan["pptx"]["sha256"] != plan["edited"]["sha256"], "Unchanged edit copy")
    try:
        original, edited = (Presentation(file) for file in files)
    except (PackageNotFoundError, XMLSyntaxError) as exc:
        raise ValueError("Unreadable PPTX or edited copy") from exc
    need(original.core_properties.identifier == lockhash, "Deck lacks this pre-build lock identifier")
    need(edited.core_properties.identifier == lockhash, "Edited deck lost its pre-build lock identifier")
    pages = plan["pages"]
    need(len(pages) == len(frozen["pages"]) == len(original.slides) == len(edited.slides),
         "Missing slides or observations")
    if formal:
        need(formal["lock"] == lockhash and formal["pptx"] == plan["pptx"]["sha256"]
             and formal["renders"] == [p["render"]["sha256"] for p in pages],
             "Different formal lock, deck or render set")
    scores, seen, deck_rating = [], set(), plan.get("aesthetic")
    chart_edits, unchecked, edited_renders = [], [], []
    has_bars = False
    for i, (page, row) in enumerate(zip(frozen["pages"], pages)):
        sid = page["slide_id"]
        need(row["slide_id"] == sid, "Slide order changed")
        old, new = native_text(original, i, page), native_text(edited, i, page)
        all_text = "".join(old.values())
        for label in page["on_slide"]:
            need(compact(label) in all_text, f"{sid}: missing editable source copy: {label}")
        changed_text(row, old, new)
        render, _ = _artifact(root, row["render"])
        need(render.stat().st_mtime_ns >= files[0].stat().st_mtime_ns,
             f"{sid}: rendered image predates the current PPTX")
        pixels = raster(render)
        sources = {raster(local(lockfile.parent, page[key]["path"])) for key in ("raw", "plate")}
        need(pixels not in seen and pixels not in sources,
             f"{sid}: render duplicates another page, original or plate")
        seen.add(pixels)
        changed = None
        if "edited_render" in row:
            changed, _ = _artifact(root, row["edited_render"])
            need(changed.stat().st_mtime_ns >= files[1].stat().st_mtime_ns,
                 f"{sid}: edited render predates the edited PPTX")
            revised = raster(changed)
            need(revised not in seen and revised not in sources,
                 f"{sid}: edited render repeats the original or another artifact")
            with Image.open(render) as a, Image.open(changed) as b:
                need(a.size == b.size, f"{sid}: different original and edited render sizes")
            seen.add(revised)
            edited_renders.append({"slide_id": sid, "sha256": row["edited_render"]["sha256"]})
        try:
            verified, skipped, eligible = page_edits(original, edited, i, render, changed)
            has_bars |= eligible
            if "chart_source_rows" in row:
                direct_labels(row["chart_source_rows"], page["on_slide"], new, verified)
        except (ValueError, XMLSyntaxError, NotImplementedError) as exc:
            raise ValueError(f"{sid}: native chart: {exc}") from exc
        chart_edits.extend(dict(entry, slide_id=sid) for entry in verified)
        unchecked.extend({"slide_id": sid, "shape_id": key} for key in skipped)
        if row.get("chart_edits_required"):
            need(verified, f"{sid}: no verified native chart edit")
        need(_present(row["plate_review"]) and row.get("background_has_no_old_ink") is True,
             f"{sid}: require an observation of the actual clean plate and absence of old ink")
        rating = row["aesthetic"]
        score = rating.get("score")
        need(_present(rating["observation"]) and ((deck_rating is not None and score is None)
             or (type(score) in (int, float) and 0 <= score <= 10)),
             f"{sid}: rate the actual render with a separate score and specific observation")
        scores.append({"slide_id": sid, "score": score, "observation": rating["observation"],
                       "render_sha256": row["render"]["sha256"], "saved_edits": len(row["changes"])})
    if deck_rating is not None:
        value = deck_rating["score"]
        need(type(value) in (int, float) and 0 <= value <= 10 and _present(deck_rating["observation"]),
             "Invalid deck aesthetic assessment")
    else:
        value = min(s["score"] for s in scores)
    target = plan.get("aesthetic_target")
    need(target is None or (type(target) in (int, float) and 0 <= target <= 10), "Invalid aesthetic target")
    if plan.get("chart_edits_required") or has_bars:
        need(chart_edits, "No verified native bar/column edit. Check workbook, cache and both renders.")
    return {"status": "reconstruction_evidence_bound", "run_id": frozen["run_id"],
            "source_coverage": frozen.get("coverage"),
            "lock_sha256": lockhash, "pptx_sha256": plan["pptx"]["sha256"],
            "edited_sha256": plan["edited"]["sha256"], "edited_renders": edited_renders,
            "chart_edits": chart_edits, "charts_without_edit_proof": unchecked,
            "renderer": plan["renderer"], "editor": plan["editor"], "reviewer": plan["reviewer"],
            "aesthetic": {"pages": scores, "scope": "deck" if deck_rating else "per_page",
                          "deck": deck_rating, "minimum": None if deck_rating else value, "target": target,
                          "target_met": value >= target if target is not None else None},
            "owner_approval": "not_inferred", "formal_delivery": "not_inferred",
            "limits": "Only listed chart_edits reconcile workbook, cache and rendered length changes. "
                      "Review source facts, separate labels, generation, plate, fidelity, renderer and scores independently."}
