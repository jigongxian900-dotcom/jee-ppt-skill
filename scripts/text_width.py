#!/usr/bin/env python3
"""Measure approximate terminal/CJK display columns; not a PowerPoint font-metrics engine."""
from __future__ import annotations

import argparse
import unicodedata


def display_width(text: str, ambiguous_width: int = 1) -> int:
    if ambiguous_width not in (1, 2):
        raise ValueError("ambiguous_width must be 1 or 2")
    width = 0
    for char in text:
        if char in "\r\n" or unicodedata.combining(char):
            continue
        category = unicodedata.category(char)
        if category in {"Cf", "Cc"}:
            continue
        east = unicodedata.east_asian_width(char)
        width += 2 if east in {"F", "W"} else ambiguous_width if east == "A" else 1
    return width


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text")
    parser.add_argument("--ambiguous-width", type=int, choices=(1, 2), default=1)
    args = parser.parse_args()
    print(display_width(args.text, args.ambiguous_width))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
