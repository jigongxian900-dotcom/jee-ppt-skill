"""Check a one-for-one improvement against an aggregate floor and a count floor.

Amounts are integer ticks in the same unit (for example, cents). The selected
row can improve by 0, step, ... up to capacity. All other rows stay fixed.
"""
import argparse
import json
from pathlib import Path


def frontier(values, index, capacity, total_floor, positive_floor, step=1):
    """Return the first feasible state or evidence at the reachable endpoint."""
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError("values must contain at least one row")
    fields = [*values, index, capacity, total_floor, positive_floor, step]
    if any(type(x) is not int for x in fields):
        raise ValueError("use integers in a common unit; booleans are not amounts")
    if not 0 <= index < len(values) or not 0 <= positive_floor <= len(values):
        raise ValueError("check the selected index and the required count")
    if capacity < 0 or step <= 0:
        raise ValueError("capacity must be nonnegative and step positive")
    total = sum(values)
    other = sum(x > 0 for i, x in enumerate(values) if i != index)

    def at(change):
        net = values[index] + change
        count = other + int(net > 0)
        gaps = dict(total=max(0, total_floor - total - change),
                    count=max(0, positive_floor - count))
        return dict(change=change, row=net, total=total+change, positive=count,
                    short=gaps, passes=not any(gaps.values()))

    need_sum = max(0, total_floor - total)
    need_count = 0 if other >= positive_floor else max(0, 1-values[index])
    need = max(need_sum, need_count)
    threshold = ((need + step - 1) // step) * step
    end = capacity // step * step
    first = threshold if threshold <= end and at(threshold)["passes"] else None
    return dict(current=at(0), reachable=at(end),
                minimum=first, accepted=at(first) if first is not None else None,
                previous=at(first-step) if first else None)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path, help="JSON object matching frontier()")
    params = json.loads(cli.parse_args().input.read_text(encoding="utf-8-sig"))
    print(json.dumps(frontier(**params), ensure_ascii=False, indent=2))
