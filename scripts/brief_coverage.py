"""Check independently transcribed requirements against visible copy, never against notes."""
from hashlib import sha256
import json
import re

from reconstruction_evidence import compact, need


KINDS = {"subject", "premise", "fact", "boundary", "test", "decision", "action", "source"}


def word(text):
    return isinstance(text, str) and bool(compact(text))


def matches(line, phrase):
    # Keep numeric separators and negation. Do not let 12 match 112 or 12.5.
    token = compact(phrase)
    left = r"(?<![\d+−-])(?<!\d[.,])" if token[0].isdigit() else ""
    right = r"(?!\d|[.,]\d)" if token[-1].isdigit() else ""
    return re.search(left + re.escape(token) + right, compact(line)) is not None


def check(task, rules, briefs):
    """Every source span must have evidence terms or a reason it stays off screen."""
    raw, mapping, manuscript = (path.read_bytes() for path in (task, rules, briefs))
    source = raw.decode("utf-8-sig")
    plan = json.loads(mapping)
    pages = json.loads(manuscript)
    if isinstance(pages, dict):
        pages = pages["pages"]
    digest = sha256(raw).hexdigest()
    need(plan["source_sha256"] == digest, "Source changed. Reconcile the original task again.")
    items = plan["items"]
    need(isinstance(items, list) and items and all(word(row.get("quote")) for row in items),
         "Split the original source into consecutive requirements")
    need(compact("".join(row["quote"] for row in items)) == compact(source),
         "Source inventory omitted, duplicated or rewrote original text")
    need(isinstance(pages, list) and pages and [p["id"] for p in pages] == plan["order"],
         "Brief order or page count differs from the requirement map")
    copy = {page["id"]: page["on_slide"] for page in pages}
    need(len(copy) == len(pages) and all(word(sid) and isinstance(lines, list) and lines and all(map(word, lines))
                                        for sid, lines in copy.items()), "Invalid page IDs or on-slide copy")
    checked, excluded, missing, assigned = [], [], [], set()
    for index, item in enumerate(items, 1):
        kind = item["kind"]
        if kind == "production":
            need(word(item.get("reason")) and not item.get("terms") and not item.get("pages"),
                 "Account for each off-screen instruction and its reason")
            excluded.append(index)
            continue
        targets, terms = item["pages"], item["terms"]
        need(kind in KINDS and isinstance(targets, list) and targets and set(targets) <= copy.keys()
             and len(set(targets)) == len(targets) and isinstance(terms, list) and terms,
             f"Requirement {index}: specify kind, target pages and literal evidence")
        assigned.update(targets)
        for sid in targets:
            evidence = {"item": index, "kind": kind, "quote": item["quote"], "slide_id": sid, "lines": []}
            for term in terms:
                options = term if isinstance(term, list) else [term]
                need(options and all(map(word, options)), f"Empty evidence term at {index}")
                hits = [(page, n) for page, lines in copy.items() for n, line in enumerate(lines, 1)
                        if any(matches(line, text) for text in options)]
                lines = [n for page, n in hits if page == sid]
                if not lines:
                    missing.append({"item": index, "kind": kind, "quote": item["quote"], "slide_id": sid,
                                    "expected": options, "found_elsewhere": hits})
                evidence["lines"].extend(lines)
            evidence["lines"] = sorted(set(evidence["lines"]))
            checked.append(evidence)
    need(assigned == copy.keys(), "Every slide needs visible source evidence")
    return {"status": "coverage_incomplete" if missing else "coverage_bound", "source_sha256": digest,
            "requirements_sha256": sha256(mapping).hexdigest(), "briefs_sha256": sha256(manuscript).hexdigest(),
            "checked": checked, "off_screen_items": excluded, "missing": missing,
            "limits": "Phrase matches only. Review semantic equivalence, exclusions and actual rendered pages."}
