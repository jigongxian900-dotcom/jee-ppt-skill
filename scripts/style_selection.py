"""Check the evidence and recorded decision for a three-direction preview."""
from __future__ import annotations

import hashlib
from io import BytesIO
from pathlib import Path


def text_field(record, key):
    value = record.get(key)
    return value.strip() if isinstance(value, str) else ""


def check_selection(selection, project_root, *, require_choice=False, owner=None):
    """Return actionable issues for the shared source, renders, and choice."""
    errors = []

    def problem(code, message, scope="style-selection"):
        errors.append({"code": code, "scope": scope, "message": message})

    if not isinstance(selection, dict):
        problem("style_manifest", "Provide the source and three candidate renders.")
        return errors
    root = Path(project_root).resolve()

    def artifact(record, kind, scope):
        if not isinstance(record, dict) or not isinstance(record.get("path"), str):
            problem("style_artifact_missing", f"Provide a project-relative {kind} and its SHA-256.", scope)
            return None
        try:
            relative = Path(record["path"])
            if relative.anchor:
                raise ValueError("absolute path")
            path = (root / relative).resolve()
            path.relative_to(root)
            payload = path.read_bytes()
        except (OSError, ValueError, RuntimeError):
            problem("style_artifact_unreadable", f"Place the {kind} inside the project and check the path.", scope)
            return None
        if not payload or hashlib.sha256(payload).hexdigest() != record.get("sha256"):
            problem("style_artifact_stale", f"The {kind} changed. Refresh the affected previews and records.", scope)
            return None
        return payload

    source = selection.get("source")
    artifact(source, "shared source", "source")
    overview_pages = selection.get("overview_pages")
    if "overview_pages" in selection and (
        not isinstance(overview_pages, list) or not 1 <= len(overview_pages) <= 6
        or any(not isinstance(page, str) or not page.strip() for page in overview_pages)
        or len(set(overview_pages)) != len(overview_pages)
    ):
        problem("style_overview_pages", "List one to six distinct representative page IDs in reading order.")
    candidates = selection.get("candidates")
    if not isinstance(candidates, list) or len(candidates) != 3:
        problem("style_candidate_count", "Render exactly three candidate directions from the same source.")
        return errors

    seen_ids = set()
    seen_layouts = set()
    seen_renders = set()
    verified = {}
    baseline = None
    for index, candidate in enumerate(candidates, start=1):
        scope = f"candidate-{index}"
        if not isinstance(candidate, dict):
            problem("style_candidate", "Give the candidate an ID, layout, first reading point and render.", scope)
            continue
        candidate_id = text_field(candidate, "id")
        layout = text_field(candidate, "layout").casefold()
        reading_entry = text_field(candidate, "reading_entry")
        if not candidate_id or not layout or not reading_entry:
            problem("style_candidate", "Give the candidate an ID, layout and first reading point.", scope)
            continue
        if candidate_id in seen_ids or layout in seen_layouts:
            problem("style_duplicate_direction", "Use distinct candidate IDs and describe each actual composition.", scope)
        seen_ids.add(candidate_id)
        seen_layouts.add(layout)
        if isinstance(source, dict) and candidate.get("source_sha256") != source.get("sha256"):
            problem("style_source_mismatch", "Render the candidate from the current shared source.", scope)
        render = candidate.get("render")
        payload = artifact(render, "preview PNG", scope)
        if payload is None:
            continue
        # Compare what the reader sees, including transparency. File hashes also
        # bind approvals, but compression and comments can change those hashes.
        from PIL import Image
        try:
            with Image.open(BytesIO(payload), formats=("PNG",)) as preview:
                preview.verify()
            with Image.open(BytesIO(payload), formats=("PNG",)) as preview:
                dimensions = preview.size
                pixels = hashlib.sha256(preview.convert("RGBA").convert("RGBa").tobytes()).digest()
        except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
            problem("style_invalid_png", "Export an actual PNG preview from the chosen delivery format.", scope)
            continue
        if baseline is not None and dimensions != baseline:
            problem("style_render_size", "Export all three previews at the same pixel size.", scope)
        if "overview_pages" in selection and dimensions[0] * 9 != dimensions[1] * 16:
            problem("style_overview_ratio", "Export the overview as a 16:9 canvas.", scope)
        baseline = dimensions if baseline is None else baseline
        signature = (dimensions, pixels)
        if signature in seen_renders:
            problem("style_duplicate_render", "Each candidate must have its own rendered composition.", scope)
        seen_renders.add(signature)
        verified[candidate_id] = render

    if require_choice:
        choice = selection.get("choice")
        expected_owner = owner if owner is not None else selection.get("owner")
        if (not isinstance(choice, dict) or not expected_owner
                or choice.get("approved_by") != expected_owner or not text_field(choice, "record_id")):
            problem("style_choice_pending", "Show the three rendered choices and record the user's response before expanding.")
        elif (text_field(choice, "candidate_id") not in verified
              or choice.get("render_sha256") != verified[text_field(choice, "candidate_id")]["sha256"]
              or not isinstance(source, dict) or choice.get("source_sha256") != source.get("sha256")):
            problem("style_choice_stale", "The choice must identify the approved render and current shared source.")
        elif "reference" in choice or "overview_pages" in selection:
            reference = choice.get("reference")
            approved_render = verified[text_field(choice, "candidate_id")]
            anchor = artifact(reference, "single-page style reference PNG", "choice")
            approved_pixels = artifact(approved_render, "approved overview PNG", "choice")
            if anchor is not None and approved_pixels is not None:
                region = reference.get("crop")
                if "overview_pages" in selection and "crop" not in reference:
                    problem("style_reference_region", "Measure the chosen single page in the overview.", "choice")
                elif "crop" in reference:
                    if not matching_reference_crop(approved_pixels, anchor, region):
                        problem("style_reference_crop", "The reference must match the measured crop of the approved preview.", "choice")
                elif reference["sha256"] != approved_render["sha256"]:
                    problem("style_reference_mismatch", "Use the approved single-page image or declare its measured crop.", "choice")
    return errors


def matching_reference_crop(overview, reference, region):
    from PIL import Image

    if not isinstance(region, list) or len(region) != 4 or any(type(value) is not int for value in region):
        return False
    x, y, width, height = region
    try:
        with Image.open(BytesIO(overview), formats=("PNG",)) as board, Image.open(BytesIO(reference), formats=("PNG",)) as page:
            if (x < 0 or y < 0 or width <= 0 or height <= 0 or x + width > board.width
                or y + height > board.height or page.size != (width, height)):
                return False
            expected = board.crop((x, y, x + width, y + height)).convert("RGBA").convert("RGBa")
            return expected.tobytes() == page.convert("RGBA").convert("RGBa").tobytes()
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        return False
