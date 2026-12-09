"""Validate the new-project intake across approval stages."""
from first_draft_review import POLICY, _artifact
from pathlib import Path
from brand_source_gate import load_manifest


def intake_errors(project, phase, base):
    spec = project.get("visual_intake")
    if spec is None:
        return []
    errors = []
    def fail(code, message):
        errors.append({"code": code, "scope": "visual-intake", "message": message})
    if (not isinstance(spec, dict) or project.get("visual_route") != "whole_slide_v1"
        or project.get("first_draft_review_policy") != POLICY):
        fail("visual_intake_policy", "The formal intake cannot downgrade the actual-render review policy.")
        return errors
    if spec.get("content_sha256") != (project.get("content") or {}).get("sha256"):
        fail("visual_intake_content_stale", "Refresh intake after the approved manuscript changes.")
    base = Path(base).resolve()
    try:
        _artifact(base, spec.get("frozen_source"))
    except (OSError, ValueError, RuntimeError):
        fail("visual_intake_source_stale", "Restore or re-freeze the exact approved manuscript.")
    if spec.get("first_view") == "whole_image" and project.get("image_first_policy") != "whole_image_before_native_v1":
        fail("visual_intake_image_first_missing", "Restore the first-view generation policy.")
    brand_audit = spec.get("brand_audit")
    if not brand_audit and project.get("brand_audit_required") is True:
        fail("visual_intake_brand_missing", "Record the audited same-market sources before proceeding.")
    if brand_audit is not None:
        try:
            load_manifest(base, brand_audit, required_market=project.get("brand_market", spec.get("brand_market")))
        except (OSError, ValueError, RuntimeError, TypeError) as e:
            fail("visual_intake_brand_stale", str(e))
    mode = spec.get("style_mode")
    if mode == "fixed":
        try:
            _artifact(base, spec.get("style_reference"))
        except (OSError, ValueError, RuntimeError):
            fail("visual_intake_reference_stale", "Use the exact fixed reference or register the new reference before proceeding.")
    elif mode == "explore":
        if phase != "content" and "style_selection" not in (project.get("design") or {}):
            fail("visual_directions_not_reviewed", "Prepare real same-content candidate renders and use the approved style selection.")
    else:
        fail("visual_intake_mode", "Style mode must be fixed or explore.")
    return errors
