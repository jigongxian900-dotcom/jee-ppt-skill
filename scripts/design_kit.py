"""List, combine and place slide-master's local design resources."""
from __future__ import annotations

import argparse
import gzip
import json
import math
import re
from functools import lru_cache
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
DENSITIES = ("D1", "D2", "D3", "D4", "D5")
ICON_SETS = ("tabler-outline", "tabler-filled")


def library() -> dict:
    def read(name):
        return json.loads((ASSETS / name).read_text(encoding="utf-8-sig"))

    style = read("internal-style-grammar.json")
    kit = read("design-kit.json")
    icons = read("design-icons.json")
    return {
        "families": style["families"],
        "moves": style["layout_moves"],
        "looks": kit["looks"],
        "fonts": kit["fonts"],
        "elements": kit["elements"],
        "icons": icons["icons"],
        "recipes": kit.get("recipes", []),
    }


def lookup(catalog: dict, group: str, key: str) -> dict:
    for item in catalog[group]:
        if item["id"] == key:
            return item
    raise ValueError(f"Unknown {group} ID: {key}")


@lru_cache(maxsize=1)
def tabler_catalog() -> dict:
    with gzip.open(ASSETS / "tabler-v3.46.0.json.gz", "rt", encoding="utf-8") as data:
        return json.load(data)


@lru_cache(maxsize=1)
def stage_icon_terms() -> dict:
    return json.loads((ASSETS / "stage-icon-terms.json").read_text(encoding="utf-8"))


def icon_search(catalog: dict, query: str, icon_set: str | None) -> list[dict]:
    terms = query.casefold().split()
    result = []
    known = {row["id"]: row for row in catalog["icons"]}
    stage_terms = stage_icon_terms()
    for collection in ICON_SETS:
        if icon_set and icon_set != collection:
            continue
        for name, (tags, _) in tabler_catalog()[collection.removeprefix("tabler-")].items():
            aliases = known.get(name, {})
            semantic_terms = stage_terms.get(name, [])
            words = " ".join([collection, name, *tags, aliases.get("name", ""),
                              *aliases.get("terms", []), *semantic_terms]).casefold()
            if all(term in words for term in terms):
                result.append({"id": f"{collection}/{name}", "name": aliases.get("name", name),
                               "terms": [*tags, *semantic_terms]})
    slug = "-".join(terms)
    return sorted(result, key=lambda row: (row["id"].split("/")[1] != slug, row["id"]))


def icon_resource(catalog: dict, key: str) -> dict:
    if "/" not in key:
        return lookup(catalog, "icons", key)
    collection, name = key.split("/", 1)
    if collection in ICON_SETS:
        entry = tabler_catalog()[collection.removeprefix("tabler-")].get(name)
        if entry is not None:
            return {"layers": entry[1]}
    raise ValueError(f"Unknown icon: {key}; search Tabler by depicted object or use a custom vector")


def recipe(catalog: dict, key: str) -> dict:
    selected = lookup(catalog, "recipes", key)
    look = lookup(catalog, "looks", selected["look"])
    for icon_id in selected["icons"].values():
        icon_resource(catalog, icon_id)
    return {**selected, "look": look, "font_roles": lookup(catalog, "fonts", look["font"])}


def custom_profile(profile: dict) -> dict:
    required = {"identity", "layout", "look", "font_roles"}
    if not isinstance(profile, dict) or set(profile) != required:
        raise ValueError("Custom profile requires identity, layout, look and font_roles")
    if any(not isinstance(profile[k], str) or not profile[k].strip() for k in ("identity", "layout")):
        raise ValueError("Custom identity and layout need a visible composition description")
    look, fonts = profile["look"], profile["font_roles"]
    palette = look.get("palette") if isinstance(look, dict) else None
    roles = ("heading", "body", "numbers", "latin_display")
    valid_font = lambda options: isinstance(options, list) and bool(options) and all(
        isinstance(face, str) and bool(face.strip()) for face in options)
    if (not isinstance(palette, dict) or any(not isinstance(palette.get(role), str)
            or not re.fullmatch(r"#[0-9a-fA-F]{6}", palette[role])
            for role in ("background", "evidence", "ink", "muted", "accent"))):
        raise ValueError("Custom look.palette requires background, evidence, ink, muted and accent as #RRGGBB")
    if not isinstance(fonts, dict) or any(not valid_font(fonts.get(role)) for role in roles):
        raise ValueError("Custom font_roles requires font candidates for heading, body, numbers and latin_display")
    return {"family": "custom", "identity": profile["identity"],
            "layout_move": {"id": "custom", "description": profile["layout"]},
            "look": look, "font_roles": fonts, "references": [],
            "review_questions": ["自定构图需以本题关键内容检查首眼、证据落点、投影可读性和实渲。"]}


def brief(catalog: dict, *, family: str, move: str, look: str, font: str | None,
          density: str, task: str, evidence: str, focus: str, keep: list[str],
          custom: dict | None = None) -> dict:
    if density not in DENSITIES or not all(x.strip() for x in (task, evidence, focus)):
        raise ValueError("Supply a valid density and nonempty task, evidence and focus")
    if not keep or any(not item.strip() for item in keep):
        raise ValueError("Supply a visible design relation to preserve")
    core = {"task": task, "evidence": evidence, "density": density,
            "first_focus": focus, "preserve_in_pptx": keep}
    if custom is not None:
        if any((family, move, look, font)):
            raise ValueError("Choose a custom profile or preset IDs")
        return {**core, **custom_profile(custom)}
    family_spec = lookup(catalog, "families", family)
    move_spec = lookup(catalog, "moves", move)
    look_spec = lookup(catalog, "looks", look)
    fonts = lookup(catalog, "fonts", font or look_spec["font"])
    review_questions = []
    if move not in family_spec["moves"]:
        review_questions.append("此构图来自另一家族，需以本题实渲核对证据关系和视觉身份。")
    if density not in family_spec["density"]:
        review_questions.append("密度超出家族现有样张范围，先用实际最长文字及最密证据校准。")
    return {
        **core,
        "family": family_spec["id"], "identity": family_spec["identity"],
        "layout_move": move_spec, "look": look_spec, "font_roles": fonts,
        "references": family_spec["samples"],
        "review_questions": review_questions,
    }


def component(catalog: dict, group: str, key: str, *, x: float, y: float,
              w: float, h: float, color: str, name: str | None = None,
              stroke: float | None = None) -> dict:
    if group not in ("icons", "elements"):
        raise ValueError("Only icons and elements can be placed as native primitives")
    if not all(math.isfinite(n) for n in (x, y, w, h)) or min(w, h) <= 0:
        raise ValueError("Position must be finite and size must be positive")
    if stroke is not None and (not math.isfinite(stroke) or stroke <= 0):
        raise ValueError("Stroke must be positive and finite")
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        raise ValueError("Color must be #RRGGBB")
    spec = icon_resource(catalog, key) if group == "icons" else lookup(catalog, group, key)
    object_id = name or key.replace("/", "-")
    if group == "icons":
        side = min(w, h)
        x, y = x + (w - side) / 2, y + (h - side) / 2
        w = h = side
    sx, sy = w / 24, h / 24
    if "layers" in spec:
        ops = []
        for index, (filled, outlined, opacity, path) in enumerate(spec["layers"]):
            commands = [[op, *(round(value * (sx if i % 2 == 0 else sy) + (x if i % 2 == 0 else y), 5)
                               for i, value in enumerate(args))] for op, *args in path]
            width = (stroke if stroke is not None else 2 * sx) if outlined else 0
            suffix = "" if index == 0 else f"-{index + 1}"
            ops.append({"id": f"{object_id}-shape{suffix}", "kind": "path", "commands": commands,
                        "color": color, "fill": color if filled else None, "width": width, "opacity": opacity})
        return {"id": object_id, "type": "primitives", "ops": ops}
    shape = {"id": f"{object_id}-shape", "color": color}
    if "commands" in spec:
        commands = [
            [op, *(round(value * sx + x, 5) if i % 2 == 0 else round(value * sy + y, 5)
                   for i, value in enumerate(args))]
            for op, *args in spec["commands"]
        ]
        default_width = 2 * sx if group == "icons" else 1.5
        shape.update(kind="path", commands=commands, fill=None,
                     width=stroke if stroke is not None else default_width)
    else:
        kind = "dot" if "dot" in spec else "rect"
        bx, by, bw, bh = spec[kind]
        shape.update(kind=kind, x=x + sx * bx, y=y + sy * by, w=sx * bw, h=sy * bh)
    if "opacity" in spec:
        shape["opacity"] = spec["opacity"]
    return {"id": object_id, "type": "primitives", "ops": [shape]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    listing = sub.add_parser("list", help="列出可用的风格、构图、美学、字体、元素或图标")
    listing.add_argument("group", choices=("families", "moves", "looks", "fonts", "elements", "icons", "recipes"))
    listing.add_argument("--query", default="")
    listing.add_argument("--set", choices=ICON_SETS)
    listing.add_argument("--limit", type=int, default=40)
    resolved = sub.add_parser("recipe", help="读取经过校准的几何、字级、语义色和图标")
    resolved.add_argument("id")
    design = sub.add_parser("brief", help="将已选择的资源编成当前页面制作简报")
    for flag in ("task", "evidence", "focus"):
        design.add_argument("--" + flag, required=True)
    for flag in ("family", "move", "look"):
        design.add_argument("--" + flag)
    design.add_argument("--custom", type=Path)
    design.add_argument("--keep", action="append", required=True)
    design.add_argument("--font")
    design.add_argument("--density", choices=DENSITIES, required=True)
    placement = sub.add_parser("component", help="输出可放入 Page Spec 的原生对象组件")
    placement.add_argument("kind", choices=("icon", "element"))
    placement.add_argument("id")
    placement.add_argument("--at", type=float, nargs=2, required=True, metavar=("X", "Y"))
    placement.add_argument("--size", type=float, nargs=2, required=True, metavar=("W", "H"))
    placement.add_argument("--color", default="#202821")
    placement.add_argument("--name")
    placement.add_argument("--stroke", type=float)
    args = parser.parse_args()
    catalog = library()
    try:
        if args.action == "list" and args.group == "icons":
            if args.limit <= 0:
                raise ValueError("Provide a positive --limit")
            result = icon_search(catalog, args.query, args.set)[:args.limit]
        elif args.action == "list":
            visible = [{key: value for key, value in row.items() if key not in ("commands", "rect", "dot")}
                       for row in catalog[args.group]]
            result = [row for row in visible if args.query.casefold() in json.dumps(row, ensure_ascii=False).casefold()]
        elif args.action == "recipe":
            result = recipe(catalog, args.id)
        elif args.action == "brief":
            custom = json.loads(args.custom.read_text(encoding="utf-8-sig")) if args.custom else None
            result = brief(catalog, **{key: value for key, value in vars(args).items() if key not in ("action", "custom")},
                           custom=custom)
        else:
            x, y = args.at
            w, h = args.size
            result = component(catalog, args.kind + "s", args.id, x=x, y=y, w=w, h=h,
                               color=args.color, name=args.name, stroke=args.stroke)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
