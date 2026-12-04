"""Validate that a human/agent fidelity review refers to the actual reviewed files."""
import argparse
import hashlib
import json
import re
from pathlib import Path

REQUIRED_FILE_ROLES = {"source", "reference", "html", "office", "pptx"}
DIGEST = re.compile(r"[0-9a-f]{64}")

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def criterion_sha(rule):
    frozen = {k: rule[k] for k in ("id", "region", "expect", "return_if")}
    return hashlib.sha256(json.dumps(frozen, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()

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
    args = ap.parse_args()
    try:
        code, result = check(args.manifest)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        code, result = 2, {"errors": [str(exc)], "pending": []}
    print(json.dumps({"status": {0: "pass", 2: "fail", 3: "not_run"}[code], **result}, ensure_ascii=False))
    return code

if __name__ == "__main__":
    raise SystemExit(main())
