"""Measure selected text starts or baselines from a target-format PDF export."""

import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import unicodedata


def normalized(text):
    return "".join(unicodedata.normalize("NFC", text).split())


def text_lines(page):
    import fitz

    flags = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
    for block in page.get_text("rawdict", flags=flags)["blocks"]:
        for line in block.get("lines", []):
            if line["wmode"] != 0 or abs(line["dir"][0] - 1) > 0.001:
                continue
            chars = [char for span in line["spans"] for char in span["chars"]]
            first = next((char for char in chars if char["c"].strip()), None)
            if first:
                yield normalized("".join(char["c"] for char in chars)), first["origin"]


def check(pdf_path, plan_path):
    import fitz

    plan = json.loads(plan_path.read_text(encoding="utf-8-sig"))
    report = []
    axes = {"start": 0, "baseline": 1}
    with fitz.open(pdf_path) as pdf:
        lines_by_page = {}
        for group in plan["groups"]:
            axis = axes[group["axis"]]
            tolerance = float(group["tolerance_pt"])
            if len(group["members"]) < 2 or not math.isfinite(tolerance) or tolerance < 0:
                raise ValueError(f"Invalid alignment group: {group['id']}")
            measured = []
            for member in group["members"]:
                page = member["page"]
                prefix = normalized(member["text"])
                if not prefix or not isinstance(page, int) or not 1 <= page <= len(pdf):
                    raise ValueError(f"Invalid alignment selector: {member}")
                if page not in lines_by_page:
                    lines_by_page[page] = list(text_lines(pdf[page - 1]))
                hits = [origin[axis] for text, origin in lines_by_page[page] if text.startswith(prefix)]
                measured.append({**member, "matches": len(hits), "coordinate_pt": hits[0] if len(hits) == 1 else None})
            values = [member["coordinate_pt"] for member in measured if member["coordinate_pt"] is not None]
            spread = max(values) - min(values) if len(values) == len(measured) else None
            status = "unavailable" if spread is None else ("pass" if spread <= tolerance else "drift")
            report.append({
                "id": group["id"], "axis": group["axis"], "tolerance_pt": tolerance,
                "status": status, "spread_pt": round(spread, 3) if spread is not None else None,
                "members": measured,
            })
    if not report:
        raise ValueError("Specify at least one alignment group")
    return {
        "status": "pass" if all(group["status"] == "pass" for group in report) else "review",
        "pdf_sha256": sha256(pdf_path.read_bytes()).hexdigest(),
        "plan_sha256": sha256(plan_path.read_bytes()).hexdigest(),
        "groups": report,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    result = check(args.pdf, args.plan)
    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.report:
        args.report.write_text(output + "\n", encoding="utf-8")
    print(output)
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
