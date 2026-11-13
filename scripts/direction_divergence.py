#!/usr/bin/env python3
"""Compare declared design-direction tokens; this is a similarity warning, not an aesthetic judge."""
from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path
from typing import Any

CORE_AXES = ("mode", "composition", "typography", "image_relation", "density")
ALL_AXES = CORE_AXES + ("palette",)


def compare(directions: list[dict[str, Any]]) -> dict[str, Any]:
    if len(directions) < 2:
        raise ValueError("At least two design directions are required")
    ids = [d.get("id") for d in directions]
    if any(not isinstance(v, str) or not v for v in ids) or len(set(ids)) != len(ids):
        raise ValueError("Direction IDs must be non-empty and unique")

    pairs = []
    for left, right in combinations(directions, 2):
        lt = left.get("tokens", {})
        rt = right.get("tokens", {})
        changed = [axis for axis in ALL_AXES if lt.get(axis) != rt.get(axis)]
        core_changed = [axis for axis in CORE_AXES if lt.get(axis) != rt.get(axis)]
        pairs.append({
            "left": left["id"],
            "right": right["id"],
            "changed_axes": changed,
            "core_changed_axes": core_changed,
            "status": "distinct_enough" if len(core_changed) >= 2 else "too_similar"
        })
    return {
        "schema": "slide-master/direction-divergence-v1",
        "status": "review_required" if any(p["status"] == "too_similar" for p in pairs) else "distinct_enough",
        "pairs": pairs,
        "notice": "Token differences cannot prove visual quality. Inspect the actual same-content renders; an explained exception remains a human decision."
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"))
        result = compare(data["directions"])
    except Exception as exc:
        result = {"schema": "slide-master/direction-divergence-v1", "status": "fail", "error": f"{type(exc).__name__}: {exc}"}
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if result["status"] in {"distinct_enough", "review_required"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
