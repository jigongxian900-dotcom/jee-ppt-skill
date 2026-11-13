"""Fail-closed aggregation of file-bound delivery evidence; standard library only.

freeze records a byte snapshot, never approval. check consumes real reports.
This proves evidence freshness/coverage, not truth, beauty, or Office behavior.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

SCHEMA = "slide-master/delivery-v1"
ROLES = {"source", "deliverable", "render", "checker", "asset"}
HASH_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def file_path(root, record):
    value = record.get("path") if isinstance(record, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Each file needs a nonempty path")
    return (root / value).resolve()


def validate(plan, frozen):
    if not isinstance(plan, dict) or plan.get("schema") != SCHEMA:
        raise ValueError("Expected " + SCHEMA)
    files, required, checks = (plan.get(k) for k in ("files", "required_checks", "checks"))
    if not isinstance(files, dict) or not files:
        raise ValueError("files must be a nonempty object")
    if not isinstance(required, list) or not required or any(not isinstance(x, str) or not x for x in required):
        raise ValueError("required_checks must explicitly name required checks")
    if len(set(required)) != len(required):
        raise ValueError("Duplicate required check")
    if not isinstance(checks, dict) or set(checks) - set(required):
        raise ValueError("checks must define only required checks")
    for key, record in files.items():
        if not isinstance(key, str) or not key or not isinstance(record, dict):
            raise ValueError("Invalid file record")
        if set(record) - {"path", "role", "sha256"} or record.get("role") not in ROLES:
            raise ValueError("Unknown file fields or role: " + key)
        file_path(Path("."), record)
        if frozen and (not isinstance(record.get("sha256"), str) or not HASH_RE.fullmatch(record["sha256"])):
            raise ValueError("Missing or invalid frozen hash: " + key)
    if not any(x["role"] == "deliverable" for x in files.values()):
        raise ValueError("At least one deliverable is required")
    for key, check in checks.items():
        if not isinstance(check, dict) or set(check) - {"report", "kind", "bind"}:
            raise ValueError("Unknown check fields: " + key)
        if check.get("kind") not in ("report", "review"):
            raise ValueError("Check kind must be report or review")
        if not isinstance(check.get("report"), str) or not check["report"].strip():
            raise ValueError("Check report path required")
        bind = check.get("bind")
        if not isinstance(bind, dict) or not bind or set(bind) - set(files):
            raise ValueError("Check needs bindings to known file IDs")
        if any(not isinstance(v, str) or not v or any(not p for p in v.split(".")) for v in bind.values()):
            raise ValueError("Binding values must be dotted JSON field paths")
        if check["kind"] == "review" and not any(files[x]["role"] == "render" for x in bind):
            raise ValueError("Visual review must bind the actual rendered image")


def snapshot(plan_path, output):
    src, target = Path(plan_path).resolve(), Path(output).resolve()
    plan = load(src)
    validate(plan, frozen=False)
    if src.parent != target.parent:
        raise ValueError("Keep the frozen manifest beside its plan so relative paths stay valid")
    if target.exists():
        raise ValueError("Use a new snapshot filename; do not overwrite existing evidence")
    for record in plan["files"].values():
        record["sha256"] = sha(file_path(src.parent, record))
    validate(plan, frozen=True)
    plan["snapshot_note"] = "File snapshot only; required evidence has not been approved."
    target.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"status": "not_run", "ready": False, "manifest": str(target),
            "manifest_sha256": sha(target), "files": len(plan["files"]),
            "reason": "Snapshot created; execute and inspect the required checks."}


def field(report, dotted):
    value = report
    for part in dotted.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value


def report_status(report):
    if not isinstance(report, dict):
        return "fail", "Report must be a JSON object"
    if "status" in report:
        status = report["status"]
        if status not in ("pass", "fail", "not_run"):
            return "fail", "Unknown report status"
        if "passed" in report and (type(report["passed"]) is not bool or report["passed"] != (status == "pass")):
            return "fail", "Conflicting status and passed fields"
        return status, None
    if type(report.get("passed")) is bool:
        return ("pass" if report["passed"] else "fail"), None
    return "fail", "Report lacks an explicit status or boolean passed"


def check_delivery(manifest_path):
    path = Path(manifest_path).resolve()
    manifest_bytes = path.read_bytes()
    plan = json.loads(manifest_bytes.decode("utf-8-sig"))
    validate(plan, frozen=True)
    root, issues, files, results = path.parent, [], {}, []
    for key, record in plan["files"].items():
        try:
            actual = sha(file_path(root, record))
            ok = actual.lower() == record["sha256"].lower()
            files[key] = {"status": "pass" if ok else "fail", "sha256": actual,
                          "reason": None if ok else "stale"}
            if not ok:
                issues.append({"file": key, "reason": "stale", "detail": "File changed since snapshot"})
        except OSError as exc:
            files[key] = {"status": "fail", "reason": "missing_or_unreadable"}
            issues.append({"file": key, "reason": "missing_or_unreadable", "detail": str(exc)})
    coverage = set()
    for check_id in plan["required_checks"]:
        spec = plan["checks"].get(check_id)
        if spec is None:
            results.append({"id": check_id, "status": "not_run", "reason": "check_not_defined"})
            continue
        report_path = (root / spec["report"]).resolve()
        row = {"id": check_id, "report": str(report_path), "bindings": list(spec["bind"])}
        if not report_path.is_file():
            results.append({**row, "status": "not_run", "reason": "report_missing"})
            continue
        try:
            raw = report_path.read_bytes()
            report = json.loads(raw.decode("utf-8-sig"))
            if not isinstance(report, dict):
                raise ValueError("Evidence report must be a JSON object")
            row["report_sha256"] = hashlib.sha256(raw).hexdigest()
            status, reason = report_status(report)
            problems = [] if reason is None else [reason]
            for file_id, pointer in spec["bind"].items():
                expected = plan["files"][file_id]["sha256"].lower()
                bound = field(report, pointer)
                if not isinstance(bound, str) or not HASH_RE.fullmatch(bound) or bound.lower() != expected:
                    problems.append("missing_or_stale_binding:" + file_id)
                if files[file_id]["status"] != "pass":
                    problems.append("current_file_changed:" + file_id)
            if spec["kind"] == "review":
                if report.get("schema") != "slide-master/review-v1":
                    problems.append("visual_review_schema_missing")
                for key in ("method", "summary", "reviewer"):
                    if not isinstance(report.get(key), str) or not report[key].strip():
                        problems.append("review_" + key + "_missing")
            if problems:
                status = "fail"
            row.update(status=status, problems=problems)
            if status == "pass":
                coverage.update(spec["bind"])
            results.append(row)
        except (OSError, UnicodeError, ValueError, TypeError) as exc:
            results.append({**row, "status": "fail", "reason": "invalid_report", "detail": str(exc)})
    # A deliverable omitted from all required evidence cannot receive a green result.
    for file_id, record in plan["files"].items():
        if record["role"] == "deliverable" and not any(file_id in x.get("bind", {}) for x in plan["checks"].values()):
            issues.append({"file": file_id, "reason": "deliverable_has_no_check"})
    status = "fail" if issues or any(r["status"] == "fail" for r in results) else (
        "not_run" if any(r["status"] == "not_run" for r in results) else "pass")
    return {"schema": "slide-master/delivery-result-v1", "status": status, "ready": status == "pass",
            "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(), "checker_sha256": sha(__file__),
            "files": files, "checks": results, "issues": issues,
            "boundary": "Only declared requirements, byte freshness and report bindings are checked. "
                        "This does not independently prove content, appearance, source correctness, or application behavior."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    freeze = sub.add_parser("freeze", help="Record file hashes without approving anything")
    freeze.add_argument("plan")
    freeze.add_argument("--out", required=True)
    check = sub.add_parser("check", help="Check current files against actual required evidence")
    check.add_argument("manifest")
    check.add_argument("--out")
    args = parser.parse_args(argv)
    try:
        result = snapshot(args.plan, args.out) if args.command == "freeze" else check_delivery(args.manifest)
    except (OSError, ValueError, TypeError, KeyError, UnicodeError) as exc:
        result = {"status": "fail", "ready": False, "reason": "invalid_input", "detail": str(exc)}
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.command == "check" and args.out:
        try:
            target = Path(args.out).resolve()
            manifest = Path(args.manifest).resolve()
            protected = {manifest}
            if manifest.is_file():
                # Collect recognizable input paths even when validation failed.
                # A malformed manifest must still replace an old success output
                # with the new failure, without overwriting its input artifacts.
                try:
                    plan = load(manifest)
                except (OSError, ValueError, UnicodeError):
                    plan = None
                if isinstance(plan, dict):
                    file_records = plan.get("files")
                    if isinstance(file_records, dict):
                        for record in file_records.values():
                            if isinstance(record, dict) and isinstance(record.get("path"), str) and record["path"].strip():
                                protected.add(file_path(manifest.parent, record))
                    check_records = plan.get("checks")
                    if isinstance(check_records, dict):
                        for record in check_records.values():
                            if isinstance(record, dict) and isinstance(record.get("report"), str) and record["report"].strip():
                                protected.add((manifest.parent / record["report"]).resolve())
            if target in protected:
                raise ValueError("Output cannot overwrite an input, artifact or evidence report")
            target.write_text(text + "\n", encoding="utf-8")
        except (OSError, ValueError, TypeError, KeyError) as exc:
            print(json.dumps({"status": "fail", "ready": False, "reason": "output_error", "detail": str(exc)}))
            return 2
    print(text)
    # freeze succeeds as an operation but remains explicitly not_run as acceptance.
    return 0 if args.command == "freeze" and result["status"] == "not_run" else {"pass": 0, "fail": 2, "not_run": 3}[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
