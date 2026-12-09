"""Source-bound signed-chart reference contract for whole-slide art direction."""
from math import isfinite


def _number(x):
    if type(x) not in (int, float) or not isfinite(x):
        raise ValueError("Use finite numeric chart coordinates.")
    return x


def signed_geometry(chart, editorial):
    """Compile exact chart topology; labels alone are not data geometry."""
    model = chart.get("signed_geometry")
    if model is None:
        return ""
    if not isinstance(model, dict):
        raise ValueError("signed_geometry must be an object.")
    axis = model.get("axis")
    if not isinstance(axis, list) or len(axis) != 2:
        raise ValueError("Supply the shared signed axis as [min, max].")
    low, high = map(_number, axis)
    if not low < 0 < high:
        raise ValueError("A shared signed axis must include room on both sides of zero.")
    unit = model.get("unit")
    series = model.get("series")
    rows = model.get("rows")
    if not isinstance(unit, str) or not unit.strip() or not isinstance(series, list) or len(series) != 2:
        raise ValueError("Supply the unit and two ordered series names.")
    if not all(isinstance(s, str) and s.strip() for s in series) or len(set(series)) != 2:
        raise ValueError("Series names must be distinct.")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Supply ordered source rows.")
    labels = set()
    lines = []
    for row in rows:
        if not isinstance(row, list) or len(row) != 3 or not isinstance(row[0], str) or not row[0].strip():
            raise ValueError("Each row is [label, first value, second value].")
        label, a, b = row
        if label in labels:
            raise ValueError("Each row label must be unique.")
        labels.add(label)
        marks = []
        for value in (_number(a), _number(b)):
            if not low <= value <= high:
                raise ValueError("Each source value must fit the shared axis.")
            marks.append(f"{value:+g}{unit}：" + ("基线，不画柱" if value == 0 else ("向右" if value > 0 else "向左")))
        lines.append(f"{label}：{series[0]} {marks[0]}；{series[1]} {marks[1]}")
    if not isinstance(editorial, dict) or not any(
        isinstance(ref, dict) and ref.get("role") == "chart_geometry"
        for ref in editorial.get("attachments", [])
    ):
        raise ValueError("A structured signed chart must have a source-derived chart_geometry reference.")
    return (
        "两列同尺度，零轴各自独立且位置由几何参考锁定；不得裁掉负值。"
        f"尺度区间 {low:g} 到 {high:g}{unit}。\n"
        "这是审图坐标，不另排成第二份数据表。\n" + "\n".join(lines)
    )
