"""Verify declared visual-review evidence against exact, on-disk first-draft inputs."""
from hashlib import sha256
from pathlib import Path
import json
from l5_evidence import compile_l5, review_measurement
from editorial_layout import layout_direction
from report_visual_register import report_direction, visual_mode
from chart_precision import check_precision, precision_contract
from waterfall_geometry import waterfall_contract, check_waterfall
from visual_evidence_fit import design_contract, check_page_geometry
from page_integration import contract as integration_contract, integration_axes, check_actions, check_numeric_claims
from decision_scene import check_render as check_decision_scene
from evidence_display import inspect as inspect_displays
from oil_brief_profile import inspect_relations, inspect_report
from jee_composition_policy import inspect as inspect_composition
from jee_visual_preflight import inspect as inspect_visual_regions, check_signatures
from visual_evidence_contract import inspect as inspect_visual_evidence

POLICY = "actual_render_v1"
AXES = {
    "subject_fit": "full",
    "image_text_integration": "full",
    "first_read": "half",
    "type_and_density": "full",
    "fact_chart_source": "full",
    "pictorial_quantity": "full",
}
DECK_AXES = {"style_continuity", "layout_variation", "reader_progression"}


def _present(value):
    return isinstance(value, str) and bool(value.strip())


def _artifact(root, record):
    if not isinstance(record, dict) or not _present(record.get("path")):
        raise ValueError("missing artifact")
    path = Path(record["path"])
    if path.is_absolute():
        raise ValueError("review wrapper path must be relative")
    path = (root / path).resolve()
    if not path.is_relative_to(root):
        raise ValueError("artifact outside project")
    payload = path.read_bytes()
    digest = sha256(payload).hexdigest()
    if not payload or record.get("sha256") != digest:
        raise ValueError("missing or stale artifact bytes")
    return path, payload


def _input(root, path, digest, anchor):
    if not _present(path):
        raise ValueError("request input path missing")
    p = Path(path)
    p = (p if p.is_absolute() else anchor / p).resolve()
    if not p.is_relative_to(root):
        raise ValueError("request input outside project")
    return _artifact(root, {"path": str(p.relative_to(root)), "sha256": digest})


def _identity(record, author, owner):
    reviewer = record.get("reviewer")
    return (_present(author) and _present(reviewer) and
            reviewer.strip().casefold() not in {str(x).strip().casefold() for x in (author, owner)})


def _meets(item, scale=None):
    return (isinstance(item, dict) and item.get("verdict") == "pass"
            and (scale is None or item.get("scale") == scale)
            and _present(item.get("observation")) and _present(item.get("anchor")))


def review_errors(project, phase, root, page_ids):
    policy = project.get("first_draft_review_policy")
    if policy is None:
        return []
    failures = []
    def fail(code, scope, message):
        failures.append({"code": code, "scope": scope, "message": message})
    if policy != POLICY:
        fail("visual_policy_unknown", "project", "Unknown first-draft review policy.")
        return failures
    root = Path(root).resolve()
    author, owner = project.get("author"), project.get("owner")
    pages = {p["slide_id"]: p for p in project.get("pages", []) if isinstance(p, dict) and p.get("slide_id") in page_ids}
    seen = {}
    checked_series = {}
    for pid, page in pages.items():
        selected = page.get("selected_visual") or {}
        review = selected.get("first_draft_review")
        if not isinstance(review, dict):
            fail("visual_review_missing", pid, "Review the actual selected full-page image before advancing.")
            continue
        try:
            receipt_path, receipt_bytes = _artifact(root, selected.get("request_record"))
            receipt = json.loads(receipt_bytes)
            prompt_path, prompt_bytes = _input(root, receipt.get("prompt_file"), receipt.get("prompt_sha256"), receipt_path.parent)
            _, raw_brief = _input(root, receipt.get("brief_file"), receipt.get("brief_sha256"), receipt_path.parent)
            checked_brief = json.loads(raw_brief.decode("utf-8-sig"))
            checked_series[pid] = checked_brief
            brand_rec = (project.get("visual_intake") or {}).get("brand_audit")
            brand_checked = brand_rec is not None
            if brand_checked:
                from brand_source_gate import load_manifest
                if (receipt.get("brand_audit") != brand_rec or checked_brief.get("brand_audit") != brand_rec
                        or Path(receipt.get("brand_audit_root", "")).resolve() != root):
                    raise ValueError("the approved brand audit is not bound to this draft")
                load_manifest(root, brand_rec, required_market=project.get("brand_market"))
                for asset in receipt.get("overlay_assets", []):
                    _input(root, asset.get("file"), asset.get("sha256"), receipt_path.parent)
            has_l5 = bool(compile_l5(checked_brief))
            has_editorial_layout = bool(layout_direction(checked_brief))
            has_report_register = bool(report_direction(checked_brief))
            has_precision = bool(precision_contract(checked_brief))
            has_waterfall = bool(waterfall_contract(checked_brief))
            has_fit = bool(design_contract(checked_brief))
            integration = integration_contract(checked_brief)
            refs = receipt.get("attachments")
            if not isinstance(refs, list):
                raise ValueError("attachments must be an ordered array")
            for index, ref in enumerate(refs, 1):
                if ref.get("position") != index:
                    raise ValueError("request attachment order")
                _input(root, ref.get("file"), ref.get("sha256"), receipt_path.parent)
        except (OSError, TypeError, ValueError, AttributeError, RuntimeError):
            fail("visual_request_stale", pid, "Bind the brief, submitted prompt and ordered reference bytes to the recorded request.")
            continue
        try:
            from oil_brief_profile import verify_record
            style_doc=None
            if receipt.get("deck_style_file"):
                _, sb=_input(root,receipt["deck_style_file"],receipt.get("deck_style_sha256"),receipt_path.parent)
                style_doc=json.loads(sb.decode("utf-8-sig"))
            project_pages={p["slide_id"]:p for p in project.get("pages",[]) if isinstance(p,dict) and p.get("slide_id")}
            verify_record(receipt, prompt_bytes.decode("utf-8"), checked_brief, page,
                          project_pages, required=project.get("visual_prompt_policy"),deck_style=style_doc,owner=owner)
            current=receipt.get("visual_prompt") or {}
            if current.get("phase")=="derived" and project.get("visual_prompt_policy"):
                a_page=project_pages[current["anchor_slide_id"]]
                _, mother_receipt=_artifact(root,a_page["selected_visual"]["request_record"])
                a_meta=json.loads(mother_receipt).get("visual_prompt") or {}
                if (a_meta.get("phase")!="anchor" or a_meta.get("slide_id")!=current.get("anchor_slide_id") or
                    a_meta.get("style_dna_sha256")!=current.get("style_dna_sha256") or a_meta.get("shot_kind")!=style_doc.get("anchor_shot")):
                    raise ValueError("Derived prompt changed the approved mother style or camera record.")
        except (OSError, TypeError, ValueError, AttributeError, KeyError) as exc:
            fail("visual_prompt_profile_not_verified", pid, str(exc))
        if not _identity(review, author, owner):
            fail("visual_reviewer_not_independent", pid, "First-draft reviewer must be named and distinct from author and owner.")
        img = selected.get("sha256")
        if (not _present(img) or review.get("image_sha256") != img
            or review.get("request_sha256") != selected["request_record"]["sha256"]
            or not _present(page.get("content_sha256")) or review.get("content_sha256") != page.get("content_sha256")
            or not _present(page.get("design_version")) or review.get("design_version") != page.get("design_version")):
            fail("visual_review_stale", pid, "Re-review after content, image, request or design changes.")
        items = review.get("checks")
        try:
            inspect_report(checked_brief, review)
            inspect_visual_evidence(checked_brief, review)
        except (TypeError, ValueError, KeyError) as exc:
            fail("visual_report_content_not_verified", pid, str(exc))
        if brand_checked:
            for key in ("brand_identity_and_color_roles", "brand_source_asset_fidelity"):
                if not isinstance(items, dict) or not _meets(items.get(key)):
                    fail("visual_brand_proof_missing", pid, "Inspect actual colors and asset fidelity using the frozen brand sources.")
                    break
        axes = {**AXES, **integration_axes(integration)}
        try:
            inspect_relations(checked_brief, review)
            inspect_composition(checked_brief, review)
            inspect_visual_regions(checked_brief, review)
        except (TypeError, ValueError) as exc:
            fail("visual_relation_not_verified", pid, str(exc))
        try:
            check_decision_scene(checked_brief, review)
            inspect_displays(checked_brief, review)
        except (TypeError, ValueError) as exc:
            fail("decision_scene_not_verified", pid, str(exc))
        try:
            from brand_strategy import inspect as inspect_brand_strategy
            inspect_brand_strategy(checked_brief, review)
        except (TypeError, ValueError) as exc:
            fail("visual_brand_strategy_failed", pid, str(exc))
        try:
            check_actions(integration, review)
        except (TypeError, ValueError) as exc:
            fail("visible_action_scope_mismatch", pid, str(exc))
        try:
            check_numeric_claims(integration, review)
        except (TypeError, ValueError) as exc:
            fail("visible_numeric_claim_mismatch", pid, str(exc))
        if has_l5:
            axes.update(l5_evidence_coverage="full", l5_legend_and_geometry="full", l5_frozen_qualifiers="full")
        if has_editorial_layout:
            axes.update(editorial_read_path="half", editorial_scene_bridge="full", no_prompt_labels="full")
        if has_report_register:
            axes.update(operating_report_finish="half", no_synthetic_evidence="full")
            if visual_mode(checked_brief) == "theme_edge":
                axes["theme_at_edge_and_data_clear"] = "full"
        if has_fit:
            axes.update(visual_fit_and_provenance="full", frozen_exact_qualifiers="full")
        for axis, scale in axes.items():
            if not isinstance(items, dict) or not _meets(items.get(axis), scale):
                fail("visual_axis_not_passed", pid, f"{axis}: inspect at {scale} size and record a concrete location and observation.")
        if has_l5 and (decision := checked_brief["l5_evidence"].get("decision")):
            probe = (items or {}).get("l5_legend_and_geometry", {}).get("decision_probe") if isinstance(items,dict) and isinstance(items.get("l5_legend_and_geometry"),dict) else None
            try:
                if (not isinstance(probe,dict) or probe.get("expected") != decision["blocked_value"]
                    or probe.get("boundary") != decision["limit"] or probe.get("operator") != decision["operator"]
                    or not 0 < probe.get("tolerance",0) <= 2):
                    raise ValueError("missing or unbound pixel anchors for decision")
                passed, _ = review_measurement(probe)
                if not passed:
                    raise ValueError("the plotted mark is in the wrong position or decision band")
            except (KeyError, ValueError, TypeError, OverflowError) as exc:
                fail("l5_decision_geometry_failed", pid, str(exc))
        if has_waterfall:
            try:
                check_waterfall(checked_brief,review.get("waterfall_geometry_review"))
            except (ValueError,TypeError,KeyError,OverflowError) as exc:
                fail("waterfall_geometry_failed",pid,str(exc)+" Keep the first original; regenerate the whole page or withhold.")
        if has_precision:
            try:
                check_precision(checked_brief, review.get("chart_precision_review"))
            except (ValueError,TypeError,KeyError,OverflowError) as exc:
                fail("render_linear_geometry_failed", pid, str(exc)+" Review the original or rerun full-page ImageGen; do not patch or promote.")
        if has_fit:
            try:
                check_page_geometry(checked_brief, review.get("all_chart_geometry"))
            except (ValueError, TypeError, KeyError, OverflowError) as exc:
                fail("support_charts_geometry_failed",pid,str(exc)+" Review the original or rerun full-page ImageGen; do not patch or promote.")
        if review.get("unresolved_defects") != []:
            fail("visual_defects_unresolved", pid, "Resolve visible defects before promotion; a high aggregate score is not an override.")
        seen[pid] = img

    if project.get("task_mode") == "full_deck":
        if all(pid in checked_series for pid in pages) and (phase not in ("design", "production") or len(pages) == len(project.get("pages", []))):
            try:
                check_signatures([checked_series[pid] for pid in pages])
            except (ValueError, TypeError, AttributeError) as exc:
                fail("visual_signature_sequence_not_verified", "project", str(exc))
        design = project.get("design") or {}
        compare = ((design.get("calibration") or {}).get("first_draft_series_review")
                   if phase in ("design", "production") else design.get("first_draft_series_review"))
        expected = [{"slide_id": pid, "image_sha256": seen.get(pid)} for pid in pages]
        if (not isinstance(compare, dict) or not _identity(compare, author, owner)
            or not expected or any(not row["image_sha256"] for row in expected)
            or compare.get("ordered_renders") != expected or compare.get("unresolved_defects") != []):
            fail("visual_series_review_stale", "project", "Review the actual ordered calibration/full-deck images together.")
        else:
            for axis in sorted(DECK_AXES):
                if not _meets((compare.get("checks") or {}).get(axis)):
                    fail("visual_series_axis_not_passed", "project", f"{axis}: record findings from the ordered sequence.")
    return failures
