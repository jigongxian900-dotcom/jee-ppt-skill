#!/usr/bin/env python3
"""Compile an authorized slide brief into a full-slide image prompt."""
import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path


COMPOSITION_BASELINE = (
    "让主要对象和文字沿清楚的阅读顺序组织成整页。用对齐、组内间距和组间留白分清层次。"
    "让背景、前景和排印沿用选定的底材、光线及配色，给重要正文和读数留出清楚的净区。"
    "并列对象用共同的视觉关系支持比较。构图、字形、图标和装饰先服从已经明确的场景与风格。"
    "风格未指定细节时，用克制的颜色和安静的背景完成这些细节。"
)


def required_text(record, field):
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Add {field} as non-empty text.")
    return value.strip()


def editable_layout(brief):
    layout = brief.get("editable_layout")
    if not isinstance(layout, dict):
        raise ValueError("Add an editable_layout object with backdrop, quiet_area and editable_content.")
    return tuple(required_text(layout, field) for field in ("backdrop", "quiet_area", "editable_content"))


def brand_identity(brief):
    if "brand_identity" not in brief:
        return None
    identity = brief["brand_identity"]
    if not isinstance(identity, dict):
        raise ValueError("brand_identity must be an object.")
    fields = ("subject", "source", "asset", "placement", "visual_roles")
    return {field: required_text(identity, field) for field in fields}


def compile_backdrop(brief):
    if not isinstance(brief, dict):
        raise ValueError("The brief must be a JSON object.")
    backdrop, quiet_area, editable_content = editable_layout(brief)
    brand = brand_identity(brief)
    if brand:
        editable_content += f"。清除所有标志像素，并保持这个净区：{brand['placement']}。"
    return (
        "从附图提取一张同尺寸的完整无字底板。沿用附图的构图、裁切、主体大小与位置、"
        "景深、实际光向、底材、颜色和明暗边界。保留画面现有空间，局部补回前景内容覆盖的底材。\n"
        f"保留的场景与素材：{backdrop}\n"
        f"净区位置与光色：{quiet_area}\n"
        f"完全移除并补净这些前景：{editable_content}\n"
        "只输出一张无字底板。画面中没有文字、数字、图表、图例、轴线、说明框、辅助占位或新增物件。"
        "保留背景内已经存在、用于贯通整页的摄影和材质。\n"
    )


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
    sections = [
        f"制作一张 {aspect} 的完整幻灯片设计稿。把图像、关系标记和实际文字一起排入整页。",
        "【风格优先级】\n先执行用户明确指定的风格与获选参照中锁定的特征。"
        "按附图分工使用参考。再按本页的阅读任务安排构图。通用设计基线补齐尚未指定的细节。"
        "数据图形按原值、单位和比较口径制作，正文和读数保持可读。",
    ]
    if roles:
        refs = "\n".join(f"图 {i}。{role}" for i, role in enumerate(roles, 1))
        sections.append(f"【参考图分工】\n{refs}")
    sections.extend([
        f"【整套画风】\n{style}",
        f"【本页要说的一件事】\n{takeaway}\n\n主画面与动作：{scene}",
    ])
    brand = brand_identity(brief)
    if brand:
        sections.append(
            f"【真实品牌身份】\n主体：{brand['subject']}\n"
            f"用色和材质的实际分工：{brand['visual_roles']}\n"
            f"原标志净区：{brand['placement']}\n"
            "净区不画标志或占位框。后续使用官方原件单独合成，保留原色和比例。"
        )
    if "editable_layout" in brief:
        backdrop, quiet_area, editable_content = editable_layout(brief)
        sections.append(
            "【全幅场景与可编辑前景】\n"
            f"全幅场景：{backdrop}\n"
            f"为实际文字与图表留净区：{quiet_area}\n"
            f"本张完整设计稿按真实内容排版，以下区域最终使用原生对象接回：{editable_content}\n"
            "构图时让主题摄影、留白和文字区共用同一光线与材质。亮部承接读序，"
            "最长标签、负号、小数和单位按实际宽度排；保持对应图形和读数互相可见。"
        )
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
            "用主图决定整页构图。主图先占一块连续画幅，让解释、读数和材质围绕它组织。"
            "将最强对比给证明结论的图形或差值，让辅助数字和图像退到第二眼。"
            "半宽先看到核心关系，再找到验证它的一条原值。"
            "用同一对象的色标、顺序或尺度把次要图接在主图之后，"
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
        "【通用设计基线】\n" + COMPOSITION_BASELINE,
    ])
    return "\n\n".join(sections) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brief", required=True, type=Path, help="JSON file with the complete slide brief")
    parser.add_argument("--out", required=True, type=Path, help="UTF-8 prompt to send to the image model")
    parser.add_argument("--deck-style", type=Path, help="JSON with shared style, master_image and optional background_image")
    parser.add_argument("--style-only", action="store_true", help="Use the deck's swatch_image in place of the master and background")
    parser.add_argument("--backdrop-from", type=Path, help="Extract a clean plate from this selected full-slide image")
    parser.add_argument("--request-record", type=Path, help="Save the prompt fingerprint and ordered reference files for this request")
    args = parser.parse_args()
    try:
        brief = json.loads(args.brief.read_text(encoding="utf-8-sig"))
        if not isinstance(brief, dict):
            raise ValueError("The brief must be a JSON object.")
        brand = brand_identity(brief)
        deck_style = None
        if args.deck_style is not None:
            deck_style = json.loads(args.deck_style.read_text(encoding="utf-8-sig"))
            if deck_style is None:
                raise ValueError("The deck style must be a JSON object.")
        shared_references = []
        if args.backdrop_from is not None:
            if args.deck_style or args.style_only:
                raise ValueError("A plate request uses its selected slide as the sole reference.")
            prompt = compile_backdrop(brief).encode("utf-8")
            images = [args.backdrop_from.resolve()]
        else:
            prompt = compile_prompt(brief, deck_style=deck_style, style_only=args.style_only).encode("utf-8")
            if deck_style is not None:
                fields = ("swatch_image",) if args.style_only else ("master_image", "background_image")
                shared_references = [(args.deck_style.parent / deck_style[field].strip()).resolve()
                                     for field in fields if field in deck_style]
            page_files = brief.get("reference_files", [])
            if "reference_files" in brief or args.request_record:
                roles = brief.get("reference_roles", [])
                if (not isinstance(page_files, list) or len(page_files) != len(roles)
                        or any(not isinstance(path, str) or not path.strip() for path in page_files)):
                    raise ValueError("Provide one reference_files path for each page reference_roles entry, in the same order.")
            images = shared_references + [(args.brief.parent / path.strip()).resolve() for path in page_files]
        for image in images:
            if not image.is_file():
                raise ValueError(f"Reference image is missing: {image}")
        inputs = {args.brief.resolve(), *images}
        logo = None
        if brand:
            logo = (args.brief.parent / brand["asset"]).resolve()
            if not logo.is_file():
                raise ValueError(f"Official mark asset is missing: {logo}")
            inputs.add(logo)
        if args.deck_style is not None:
            inputs.add(args.deck_style.resolve())
        outputs = [args.out.resolve()]
        if args.request_record:
            outputs.append(args.request_record.resolve())
        if len(outputs) != len(set(outputs)) or not inputs.isdisjoint(outputs):
            raise ValueError("Write the prompt and the request record to separate files, away from the inputs.")

        result = {}
        if args.deck_style is not None:
            result["attach_first_in_order"] = [str(image) for image in shared_references]
        if args.backdrop_from or "reference_files" in brief or args.request_record:
            result["attach_in_order"] = [str(image) for image in images]
        if logo is not None:
            with logo.open("rb") as stream:
                mark_hash = file_digest(stream, "sha256").hexdigest()
            result["overlay_assets"] = [{
                "role": "official_brand_mark", "file": str(logo), "sha256": mark_hash,
                "subject": brand["subject"], "source": brand["source"], "placement": brand["placement"],
            }]
        record = None
        if args.request_record:
            attachments = []
            for position, path in enumerate(images, 1):
                with path.open("rb") as stream:
                    attachments.append({"position": position, "file": str(path),
                                        "sha256": file_digest(stream, "sha256").hexdigest()})
            record = {"prompt_file": str(outputs[0]), "prompt_sha256": sha256(prompt).hexdigest(),
                      "attachments": attachments}
            if logo is not None:
                record["overlay_assets"] = result["overlay_assets"]
            result["request_record"] = str(outputs[1])
        args.out.write_bytes(prompt)
        if record is not None:
            args.request_record.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if result:
            print(json.dumps(result))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

