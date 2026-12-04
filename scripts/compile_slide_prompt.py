#!/usr/bin/env python3
"""Compile an authorized slide brief into a full-slide image prompt."""
import argparse
import json
from pathlib import Path


OIL_DESIGN_BASELINE = (
    Path(__file__).resolve().parents[1]
    / "references/styles/oil-slide-upstream/references/design-baseline.txt"
)


def required_text(record, field):
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Add {field} as non-empty text.")
    return value.strip()


def compile_prompt(brief, *, deck_style=None, style_only=False):
    if not isinstance(brief, dict):
        raise ValueError("The brief must be a JSON object.")
    takeaway = required_text(brief, "takeaway")
    scene = required_text(brief, "scene")
    reading = required_text(brief, "reading")
    copy = brief.get("on_slide")
    if not isinstance(copy, list) or not copy or any(not isinstance(line, str) or not line.strip() for line in copy):
        raise ValueError("Add the exact on-slide text as an array of non-empty strings.")
    roles = brief.get("reference_roles", [])
    if not isinstance(roles, list) or any(not isinstance(role, str) or not role.strip() for role in roles):
        raise ValueError("Provide roles for attached images in attachment order.")
    if deck_style is None:
        if style_only:
            raise ValueError("A style-only reference requires a deck style file.")
        style = required_text(brief, "style")
    else:
        if not isinstance(deck_style, dict):
            raise ValueError("The deck style must be a JSON object.")
        if "style" in brief:
            raise ValueError("Keep shared style in the deck style file.")
        style = required_text(deck_style, "style")
        shot = required_text(brief, "shot")
        if style_only:
            required_text(deck_style, "swatch_image")
            fixed_roles = [
                "本套的材质与色板采样。只取底材纹理、光色和墨色、强调色的关系。"
                f"按本页文案和证据搭建画面，构图从本页镜头开始：{shot}"
            ]
        else:
            required_text(deck_style, "master_image")
            fixed_roles = [
                "本套获选母图。沿用同一物件或人物的身份、画法、材质、色温和光向。"
                f"依据本页的文案与证据重新构图和排字。本页镜头：{shot}"
            ]
        if "background_image" in deck_style and not style_only:
            required_text(deck_style, "background_image")
            fixed_roles.append("本套无字底景。沿用底材、光色与明暗过渡，按本页构图布置主体与文字。")
        roles = fixed_roles + roles
    aspect = brief.get("aspect", "16:9")
    if not isinstance(aspect, str) or not aspect.strip():
        raise ValueError("Use a non-empty aspect ratio.")
    mode = brief.get("reading_mode", "presentation")
    if mode not in ("presentation", "report"):
        raise ValueError("Use reading_mode presentation or report.")
    if mode == "report":
        finish = (
            "以精编商业年鉴内页为标准。先用主证据组织版心，把参考、标签和判断排到各自可以直接读到的位置。"
            "同一对象的月份或类别从图延续到明细。组内收紧，组间用对齐、间距或整块语义色面分清。"
            "数量关系用实际比例；原值缺失保留缺口。"
        )
    else:
        finish = (
            "按独立设计工作室可直接投屏的内页标准完成。全页只有一个最大、最清楚的主标题；"
            "题眉退到次级，让主视觉证据站在读序的中心。用尺度、对齐和留白分清层级。"
            "正文和标注落在它所解释的区域，重要文字与读数放在安静的光色里。"
            "底材、字形和图像读成同一幅画面。强调色留给真正需要定位的内容。"
            "去掉与内容无关的占位图标、描边框和装饰短线。"
        )
    sections = [f"制作一张 {aspect} 的完整幻灯片设计稿。把图像、关系标记和实际文字一起排入整页。"]
    if roles:
        refs = "\n".join(f"图 {i}。{role}" for i, role in enumerate(roles, 1))
        sections.append(f"【参考图分工】\n{refs}")
    sections.extend([
        f"【整套画风】\n{style}",
        f"【本页要说的一件事】\n{takeaway}\n\n主画面与动作：{scene}",
    ])
    if "chart" in brief:
        chart = brief["chart"]
        if not isinstance(chart, dict):
            raise ValueError("Chart brief must be an object.")
        fields = (
            ("question", "主图回答"),
            ("form", "选定图形"),
            ("encoding", "位置、尺度与数据映射"),
            ("hierarchy", "强调与参照"),
            ("labels", "局部直标与明细位置"),
            ("check", "读图验收"),
        )
        requirements = "\n".join(
            f"{label}：{required_text(chart, field)}" for field, label in fields
        )
        report_composition = (
            "主图先占一块连续画幅。用同一对象的色标、顺序或尺度把次要图接在主图之后，"
            "每组接着回答一个具体问题。自绘图标可指认类别或作为数据点，图点以图标的锚点读值。\n"
            if mode == "report" else ""
        )
        sections.append(
            "【主图制作要求】\n"
            "用图形直接呈现比较结果。原值用于定位置和比例，关键读数贴在对应图形旁。\n"
            + report_composition
            + requirements
        )
    sections.extend([
        f"【构图与读序】\n{reading}\n{finish}",
        "【逐字上屏文字】\n每条只排一次。\n" + "\n".join(line.strip() for line in copy),
        "【设计基线】\n" + OIL_DESIGN_BASELINE.read_text(encoding="utf-8-sig").strip(),
    ])
    return "\n\n".join(sections) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brief", required=True, type=Path, help="JSON file with the complete slide brief")
    parser.add_argument("--out", required=True, type=Path, help="UTF-8 prompt to send to the image model")
    parser.add_argument("--deck-style", type=Path, help="JSON with shared style, master_image and optional background_image")
    parser.add_argument("--style-only", action="store_true", help="Use the deck's swatch_image in place of the master and background")
    args = parser.parse_args()
    try:
        brief = json.loads(args.brief.read_text(encoding="utf-8-sig"))
        if args.deck_style is None:
            prompt = compile_prompt(brief, style_only=args.style_only)
        else:
            deck_style = json.loads(args.deck_style.read_text(encoding="utf-8-sig"))
            if deck_style is None:
                raise ValueError("The deck style must be a JSON object.")
            prompt = compile_prompt(brief, deck_style=deck_style, style_only=args.style_only)
            references = []
            fields = ("swatch_image",) if args.style_only else ("master_image", "background_image")
            for field in fields:
                if field in deck_style:
                    image = (args.deck_style.parent / deck_style[field].strip()).resolve()
                    if not image.is_file():
                        raise ValueError(f"Reference image is missing: {image}")
                    references.append(str(image))
        args.out.write_text(prompt, encoding="utf-8")
        if args.deck_style is not None:
            print(json.dumps({"attach_first_in_order": references}))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

