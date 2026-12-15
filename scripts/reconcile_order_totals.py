"""Reconcile two periods before drawing a contribution bridge.

Each row is [group, prior_count, current_count, prior_amount, current_amount].
Amounts must use the same integer minor unit (e.g. cents). Rates are fractions
of 1. A zero denominator returns null. This is an arithmetic check only.
"""
import json
from pathlib import Path
import sys


def reconcile(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("nonempty list required")
    labels = set()
    changes = []
    running = 0
    for item in rows:
        if not isinstance(item, list) or len(item) != 5:
            raise ValueError("expected a name, two counts and two amounts")
        name, a, b, m, q = item
        if not isinstance(name, str) or not name.strip() or name.strip() in labels:
            raise ValueError("distinct nonempty names required")
        if not all(type(x) is int for x in (a, b, m, q)) or min(a, b) < 0:
            raise ValueError("counts must be nonnegative, use integer minor units")
        labels.add(name.strip())
        delta = q - m
        changes.append(dict(group=name, count_delta=b-a, amount_delta=delta,
                            start=running, end=running+delta))
        running += delta

    aa, bb, mm, qq = [sum(c) for c in list(zip(*rows))[1:]]
    if sum(r["count_delta"] for r in changes) != bb-aa or running != qq-mm:
        raise ArithmeticError("reconciliation mismatch")
    return dict(changes=changes, counts=[aa, bb], amounts=[mm, qq],
                count_increase=sum(max(0, r["count_delta"]) for r in changes),
                count_decrease=sum(min(0, r["count_delta"]) for r in changes),
                amount_increase=sum(max(0, r["amount_delta"]) for r in changes),
                amount_decrease=sum(min(0, r["amount_delta"]) for r in changes),
                net=running, count_delta=bb-aa,
                count_growth=(bb-aa)/aa if aa else None,
                amount_growth=running/mm if mm > 0 else None,
                amount_per_order=[m/a if a else None for m, a in ((mm, aa), (qq, bb))])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: reconcile_order_totals.py rows.json")
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    print(json.dumps(reconcile(data), ensure_ascii=False, indent=2))
