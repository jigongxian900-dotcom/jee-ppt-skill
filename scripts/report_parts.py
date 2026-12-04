"""Reusable native slide components for action reports and office readouts."""

from math import isfinite

from design_kit import component


def text(id, value, x, y, w, h, size, color, font, *, bold=True, align="left"):
    return {
        "id": id, "kind": "text", "text": value, "x": x, "y": y, "w": w, "h": h,
        "size": size, "color": color, "font": font, "bold": bold, "align": align,
        "line_height": 1.14,
    }


def rect(id, x, y, w, h, color):
    return {"id": id, "kind": "rect", "x": x, "y": y, "w": w, "h": h, "color": color}


def panel(id, x, y, w, h, radius, fill):
    r = min(radius, w / 2, h / 2)
    commands = [
        ["M", x + r, y], ["L", x + w - r, y],
        ["Q", x + w, y, x + w, y + r], ["L", x + w, y + h - r],
        ["Q", x + w, y + h, x + w - r, y + h], ["L", x + r, y + h],
        ["Q", x, y + h, x, y + h - r], ["L", x, y + r],
        ["Q", x, y, x + r, y], ["Z"],
    ]
    return {"id": id, "kind": "path", "commands": commands, "color": fill, "fill": fill, "width": 0}


def action_card(catalog, design, id, box, fields):
    """Build one independent action with a focal fact, follow-up and checks."""
    x, y, w, h = box
    palette = design["look"]["palette"]
    size = design["type_scale"]
    fonts = design["font_roles"]
    pad, radius = (design["geometry"][key] for key in ("padding", "radius"))
    tx, tw = x + pad, w - 2 * pad
    heading = fonts["heading"][0]
    body = fonts["body"][0]
    icon = component(catalog, "icons", design["icons"][fields["icon"]],
                     x=tx, y=y + 15, w=31, h=31, color=palette["accent"], name=f"{id}-icon")
    ops = [
        panel(f"{id}-outline", x, y, w, h, radius, palette["line"]),
        panel(f"{id}-field", x + 1.3, y + 1.3, w - 2.6, h - 2.6, radius - 1, palette["evidence"]),
        *icon["ops"],
        text(f"{id}-topic", fields["topic"], tx + 44, y + 13, tw - 294, 44, size["heading"], palette["ink"], heading),
        text(f"{id}-scope", fields["scope"], tx + tw - 240, y + 16, 240, 37, 19, palette["muted"], body,
             bold=False, align="right"),
        text(f"{id}-focus", fields["focus"], tx, y + 61, tw, 60, size["focus"], palette["accent"], heading),
        text(f"{id}-facts", fields["facts"], tx, y + 126, tw, 61, size["body"], palette["ink"], body),
        text(f"{id}-action", fields["action"], tx, y + 186, tw, 66, size["body"], palette["muted"], body,
             bold=False),
        panel(f"{id}-review-field", tx, y + h - 39, tw, 28, 7, palette["pale"]),
        text(f"{id}-review", fields["review"], tx + 12, y + h - 40, tw - 24, 30, size["review"],
             palette["accent"], body),
    ]
    return {"id": id, "type": "primitives", "ops": ops}


def office_card(design, id, box, *, label, value, change, attainment, scale_max, focus=False):
    """Place a value, year-over-year change and 100% target on one office column."""
    x, y, w, h = box
    colors = design["look"]["palette"]
    font = design["font_roles"]["body"][0]
    size = design["type_scale"]
    radius = design["geometry"]["radius"]
    status = colors["ink"] if attainment >= 100 else colors["negative"]
    change_color = colors["positive"] if change >= 0 else colors["negative"]
    amount = f"{value:,.1f}"
    change_text = f"{change:+.1f}%".replace("-", "−")
    if scale_max < 100 or not 0 <= attainment <= scale_max:
        raise ValueError("Shared attainment scale must contain the actual value and 100% target")
    track = (w - 38) * 100 / scale_max
    ops = [
        panel(f"{id}-field", x, y, w, h, radius, colors["pale"] if focus else colors["soft"]),
        text(f"{id}-office", label, x + 8, y + 9, w - 16, 37, size["office"], colors["accent"] if focus else colors["ink"], font, align="center"),
        text(f"{id}-amount", amount, x + 8, y + 48, w - 16, 50, size["value"], colors["ink"], font, align="center"),
        text(f"{id}-change", change_text, x + 8, y + 99, w - 16, 35, 22, change_color, font, align="center"),
        text(f"{id}-rate", f"{attainment:.1f}%", x + 8, y + 137, w - 16, 37, 25, status, font, align="center"),
        rect(f"{id}-target", x + 19, y + 178, track, 12, colors["target"]),
    ]
    if attainment:
        ops.append(rect(f"{id}-actual", x + 19, y + 180, track * attainment / 100, 8, status))
    return {"id": id, "type": "primitives", "ops": ops}


def attainment_strip(id, box, *, actual, target, scale_max, track, achieved, shortfall, tick,
                     full_height=False):
    """A common zero-based scale with a visible target mark and independent actual bar."""
    if (not all(isfinite(v) for v in (actual, target, scale_max))
            or not 0 < target <= scale_max or not 0 <= actual <= scale_max):
        raise ValueError("Attainment needs a positive target and an explicit scale covering both values")
    x, y, w, h = box
    target_width = w * target / scale_max
    target_x = x + target_width
    if full_height:
        ops = [rect(f"{id}-track", x, y, target_width, h, track)]
        if actual:
            color = achieved if actual >= target else shortfall
            ops.append(rect(f"{id}-actual", x, y, w * actual / scale_max, h, color))
        ops.append(rect(f"{id}-target", target_x - .5, y, 1, h, tick))
        return ops
    ops = [panel(f"{id}-track", x, y, w, h, h / 2, track)]
    if actual:
        ops.append(rect(f"{id}-actual", x, y + h * .22, w * actual / scale_max, h * .56,
                        achieved if actual >= target else shortfall))
    ops.append(rect(f"{id}-target", target_x - 1.4, y - 4, 2.8, h + 8, tick))
    return ops


def target_gap_strip(id, box, *, actual, target, limit, caption, font="Microsoft YaHei"):
    """Show comparable percentage-point distances around a shared target marker."""
    gap = actual - target
    if not all(isfinite(v) for v in (actual, target, limit)) or limit <= 0 or abs(gap) > limit:
        raise ValueError("Target-gap scale must contain the actual and target")
    x, y, w, h = box
    origin = x+w/2
    extent = w/2*gap/limit
    color = "#A12E48" if gap < 0 else "#397559"
    ops = [panel(f"{id}-track",x,y,w,h,h/2,"#E4DFDB")]
    if gap:
        ops.append(rect(f"{id}-bar",origin+min(0,extent),y+2,abs(extent),h-4,color))
    ops.extend([
        rect(f"{id}-target",origin-1.2,y-3,2.4,h+6,"#293739"),
        text(f"{id}-gap",caption,x,y+h+4,w,28,18,color,font,align="center"),
    ])
    return ops


def _office_attainment_card(design, id, box, *, label, amount, unit, change, change_label,
                            rate, scale_max, identity_color, focus):
    from color_contract import contrast_ratio
    from text_layout import measure

    x, y, w, h = box
    palette = design["look"]["palette"]
    sizes = design["type_scale"]
    body = design["font_roles"]["body"][0]
    number = design["font_roles"]["numbers"][0]
    pad = design["geometry"]["padding"]
    radius = design["geometry"]["radius"]
    ink = palette["ink"]
    surface = palette["focus"] if focus else palette["soft"]
    left, span = x + pad, w - 2 * pad
    amount_text = f"{amount:,.1f}"
    amount_size = sizes["value"]
    unit_size = round(amount_size * .57)
    amount_width = measure(amount_text, amount_size, number, True)
    unit_width = measure(unit, unit_size, body, True) + 7 if unit else 0
    value_left = x + (w - amount_width - unit_width) / 2
    if amount_width * 1.08 + 10 + unit_width > span:
        raise ValueError("Amount and unit need more width in the KPI card")
    ops = [
        panel(f"{id}-outline", x, y, w, h, radius, palette["line"]),
        panel(f"{id}-field", x + 2, y + 2, w - 4, h - 4, max(0, radius - 2), surface),
        text(f"{id}-office", label, left, y + h * .045, span, h * .18, sizes["office"],
             ink, body, align="center"),
        text(f"{id}-amount", amount_text, value_left, y + h * .225, amount_width * 1.08 + 10,
             h * .32, amount_size, ink, number),
    ]
    if unit:
        ops.append(text(f"{id}-unit", unit, value_left + amount_width + 5,
                        y + h * .225 + amount_size - unit_size, unit_width, h * .2, unit_size, ink, body))

    change_text = f"{change:+.1f}%".replace("-", "−")
    change_width = measure(change_text, sizes["change"], number, True) * 1.08 + 10
    change_y = y + h * .52
    change_color = palette["positive"] if change >= 0 else palette["negative"]
    label_size = max(16, sizes["change"] - 4)
    name_width = measure(change_label, label_size, body, True) + 8
    group_width = name_width + 24 + change_width
    if group_width > span:
        raise ValueError("Comparison label and value need more width in the KPI card")
    group_left = x + (w - group_width) / 2
    ops.extend([
        text(f"{id}-change-label", change_label, group_left, change_y + 4,
             name_width, h * .18, label_size, ink, body),
        text(f"{id}-change", change_text, group_left + name_width + 24, change_y, change_width, h * .19,
             sizes["change"], change_color, number, align="right"),
    ])
    if change != 0:
        tip_x = group_left + name_width + 11
        tip_y = change_y + 7
        upper, lower = (tip_y, tip_y + 14) if change > 0 else (tip_y + 14, tip_y)
        ops.append({"id": f"{id}-change-arrow", "kind": "path",
                    "points": [[tip_x - 8, lower], [tip_x, upper], [tip_x + 8, lower], [tip_x - 8, lower]],
                    "color": change_color, "fill": change_color, "width": 0})

    bar_y, bar_height = y + h * .72, h * .22
    ops.extend(attainment_strip(
        f"{id}-attainment", (left, bar_y, span, bar_height),
        actual=rate, target=100, scale_max=scale_max, track=palette["track"],
        achieved=identity_color, shortfall=identity_color, tick=ink, full_height=True,
    ))
    goal_width = span * 100 / scale_max
    rate_text = f"{rate:.1f}%"
    if (measure(rate_text, sizes["rate"], number, True) * 1.08 + 10 > goal_width
            or sizes["rate"] >= bar_height):
        raise ValueError("Attainment needs a larger in-bar label area")
    inks = [ink, "#171717", "#FFFFFF"]
    rate_ink = max(inks, key=lambda candidate: min(
        contrast_ratio(candidate, color) for color in (identity_color, palette["track"])))
    ops.append(text(f"{id}-rate", rate_text, left, bar_y + (bar_height - sizes["rate"] * 1.7) / 2,
                    goal_width, bar_height, sizes["rate"], rate_ink, number, align="center"))
    return {"id": id, "type": "primitives", "ops": ops}


def office_kpi_card(design, id, box, *, label, amount, change, rate, scale_max, focus=False,
                    identity_color=None, unit="", change_label="年同比"):
    """Place a prominent actual value above a target strip in a narrow peer card."""
    if identity_color is not None:
        return _office_attainment_card(design, id, box, label=label, amount=amount, unit=unit, change=change,
                                       change_label=change_label, rate=rate, scale_max=scale_max,
                                       identity_color=identity_color, focus=focus)
    x, y, w, h = box
    palette = design["look"]["palette"]
    type_scale = design["type_scale"]
    body = design["font_roles"]["body"][0]
    number = design["font_roles"]["numbers"][0]
    pad = design["geometry"]["padding"]
    radius = design["geometry"]["radius"]
    ink, accent = palette["ink"], palette["accent"]
    state = palette["positive"] if rate >= 100 else palette["negative"]
    change_color = palette["positive"] if change >= 0 else palette["negative"]
    return {"id": id, "type": "primitives", "ops": [
        panel(f"{id}-field", x, y, w, h, radius, palette["focus"] if focus else palette["soft"]),
        text(f"{id}-office", label, x + pad, y + 15, w - 2 * pad, 37, type_scale["office"],
             accent if focus else ink, body),
        text(f"{id}-amount", f"{amount:,.1f}", x + pad, y + 60, w - 2 * pad, 53,
             type_scale["value"], ink, number),
        text(f"{id}-change", f"{change:+.1f}%".replace("-", "−"), x + pad, y + 117, w - 2 * pad,
             31, type_scale["change"], change_color, number),
        *attainment_strip(f"{id}-attainment", (x + pad, y + 176, w - 2 * pad, 16),
                          actual=rate, target=100, scale_max=scale_max, track=palette["track"],
                          achieved=palette["positive"], shortfall=palette["negative"], tick=ink),
        text(f"{id}-rate", f"{rate:.1f}%", x + pad, y + 200, w - 2 * pad, 32,
             type_scale["rate"], state, number),
    ]}
