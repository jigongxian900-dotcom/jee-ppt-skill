#!/usr/bin/env python3
"""Flag code-point len() comparisons used as lower bounds for human-readable text width."""
from __future__ import annotations

import argparse
import ast
from pathlib import Path
from typing import Iterable

from text_width import display_width

TEXT_NAMES = {"text", "reason", "title", "label", "content", "message", "summary", "copy", "sentence"}


def _is_text_expression(node: ast.AST) -> bool:
    if isinstance(node, ast.Name):
        return node.id.lower() in TEXT_NAMES or any(node.id.lower().endswith("_" + n) for n in TEXT_NAMES)
    if isinstance(node, ast.Attribute):
        return node.attr.lower() in TEXT_NAMES or any(node.attr.lower().endswith("_" + n) for n in TEXT_NAMES)
    return False


def scan_source(path: Path) -> list[dict[str, object]]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
    except (SyntaxError, UnicodeDecodeError) as exc:
        return [{"path": str(path), "line": getattr(exc, "lineno", 0) or 0, "code": "parse_error", "detail": str(exc)}]
    findings = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Compare) or not isinstance(node.left, ast.Call):
            continue
        call = node.left
        if not isinstance(call.func, ast.Name) or call.func.id != "len" or not call.args:
            continue
        if not _is_text_expression(call.args[0]):
            continue
        if any(isinstance(op, (ast.Lt, ast.LtE)) for op in node.ops):
            findings.append({
                "path": str(path),
                "line": getattr(node, "lineno", 0),
                "code": "codepoint_length_lower_bound",
                "detail": "Use display_width(text) for CJK-aware lower-bound checks."
            })
    return findings


def scan_paths(paths: Iterable[Path]) -> list[dict[str, object]]:
    findings = []
    for path in paths:
        candidates = [path] if path.is_file() else sorted(path.rglob("*.py"))
        for candidate in candidates:
            findings.extend(scan_source(candidate))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--measure", help="Print CJK-aware display width for one string")
    args = parser.parse_args()
    if args.measure is not None:
        print(display_width(args.measure))
    findings = scan_paths(args.paths)
    for item in findings:
        print(f"{item['path']}:{item['line']}: {item['code']}: {item['detail']}")
    print(f"findings={len(findings)}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
