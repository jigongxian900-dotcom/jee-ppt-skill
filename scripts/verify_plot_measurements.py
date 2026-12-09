"""Check recorded plot dimensions against data and bind the result to a render."""

import argparse
import hashlib
import json
import math
from pathlib import Path


def number(mark, field, default=None):
    value = mark.get(field, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{field} must be a finite number.")
    return value


def verify(render, samples):
    if not isinstance(samples, list) or not samples:
        raise ValueError("Provide at least one plot measurement.")
    results = []
    for mark in samples:
        if not isinstance(mark, dict) or not isinstance(mark.get("mark"), str) or not mark["mark"].strip():
            raise ValueError("Name the measured mark.")
        value = number(mark, "value")
        reference_value = number(mark, "reference_value")
        measured = number(mark, "measured")
        reference_measured = number(mark, "reference_measured")
        tolerance = number(mark, "tolerance", 2)
        if reference_value <= 0 or reference_measured <= 0 or tolerance < 0:
            raise ValueError("Reference values and lengths must be positive, with nonnegative tolerance.")
        expected = value / reference_value * reference_measured
        if not math.isfinite(expected):
            raise ValueError("Expected dimension is outside the numeric range.")
        deviation = measured - expected
        # Pixel tolerance is for magnitude, not for existence or direction.
        # Measuring a bar tip at its own baseline means zero length.
        direction_ok = ((value == 0 and measured == 0)
                        or (value > 0 and measured > 0)
                        or (value < 0 and measured < 0))
        results.append({
            "mark": mark["mark"],
            "expected": expected,
            "measured": measured,
            "deviation": deviation,
            "tolerance": tolerance,
            "pass": abs(deviation) <= tolerance and direction_ok,
        })
    return {
        "render_sha256": hashlib.sha256(render.read_bytes()).hexdigest(),
        "status": "pass" if all(row["pass"] for row in results) else "fail",
        "marks": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("render", type=Path, help="PNG or other inspected final render")
    parser.add_argument("measurements", type=Path, help="JSON array of measured marks and scale references")
    parser.add_argument("--out", type=Path, help="Write the same JSON report to this path")
    args = parser.parse_args()
    try:
        if args.out and args.out.resolve() in {args.render.resolve(), args.measurements.resolve()}:
            raise ValueError("Choose an output path distinct from the inputs.")
        samples = json.loads(args.measurements.read_text(encoding="utf-8-sig"))
        report = verify(args.render, samples)
        output = json.dumps(report, ensure_ascii=True, indent=2) + "\n"
        if args.out:
            args.out.write_text(output, encoding="utf-8")
        print(output, end="")
        return 0 if report["status"] == "pass" else 1
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
