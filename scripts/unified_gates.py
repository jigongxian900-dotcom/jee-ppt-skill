#!/usr/bin/env python3
"""Aggregate declared checks into pass/fail/not_run without executing or upgrading any check."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

VALID = {"pass", "fail", "not_run"}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def aggregate(manifest: dict[str, Any], base_dir: Path) -> dict[str, Any]:
    if manifest.get("schema") != "slide-master/gates-v1":
        raise ValueError("Unsupported manifest schema")
    required = manifest.get("required_checks", [])
    checks = manifest.get("checks", {})
    if not isinstance(required, list) or not isinstance(checks, dict):
        raise ValueError("required_checks must be an array and checks must be an object")
    if len(set(required)) != len(required):
        raise ValueError("required_checks contains duplicate IDs")

    subject = manifest.get("subject", {})
    subject_result = {"status": "not_run"}
    if isinstance(subject, dict) and subject.get("path"):
        path = (base_dir / subject["path"]).resolve()
        if path.is_file():
            actual = digest(path)
            expected = subject.get("sha256")
            subject_result = {
                "status": "pass" if expected and actual == expected else "fail",
                "path": subject["path"],
                "expected_sha256": expected,
                "actual_sha256": actual
            }
        else:
            subject_result = {"status": "fail", "path": subject["path"], "reason": "subject_file_missing"}

    results = {}
    for check_id in required:
        raw = checks.get(check_id)
        if not isinstance(raw, dict):
            results[check_id] = {"status": "not_run", "reason": "required_check_missing"}
            continue
        status = raw.get("status", "not_run")
        if status not in VALID:
            results[check_id] = {"status": "fail", "reason": f"invalid_status:{status}"}
            continue
        item = {"status": status}
        evidence_path = raw.get("evidence_path")
        expected_hash = raw.get("evidence_sha256")
        if status == "pass":
            if not evidence_path or not expected_hash:
                item = {"status": "not_run", "reason": "pass_without_bound_evidence"}
            else:
                path = (base_dir / evidence_path).resolve()
                if not path.is_file():
                    item = {"status": "fail", "reason": "evidence_file_missing", "evidence_path": evidence_path}
                else:
                    actual = digest(path)
                    item.update({
                        "evidence_path": evidence_path,
                        "expected_sha256": expected_hash,
                        "actual_sha256": actual
                    })
                    if actual != expected_hash:
                        item["status"] = "fail"
                        item["reason"] = "stale_evidence_hash"
        elif raw.get("reason"):
            item["reason"] = raw["reason"]
        results[check_id] = item

    statuses = [subject_result["status"]] + [v["status"] for v in results.values()]
    if "fail" in statuses:
        overall = "fail"
    elif "not_run" in statuses:
        overall = "incomplete"
    else:
        overall = "pass"
    return {
        "schema": "slide-master/gate-summary-v1",
        "overall": overall,
        "subject": subject_result,
        "required_checks": required,
        "checks": results,
        "notice": "This tool aggregates evidence declarations only. It does not run tests, inspect slide quality, or convert human review into a machine pass."
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
        result = aggregate(manifest, args.manifest.resolve().parent)
    except Exception as exc:
        result = {"schema": "slide-master/gate-summary-v1", "overall": "fail", "error": f"{type(exc).__name__}: {exc}"}
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if result.get("overall") == "pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())
