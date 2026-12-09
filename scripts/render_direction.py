"""Compile the visual decisions before first-draft generation."""


def compile_render_direction(brief):
    record = brief.get("render_direction")
    if record is None and brief.get("first_draft_standard") != "render_review_v1":
        return ""
    if brief.get("visual_route") != "whole_slide_v1" or not isinstance(record, dict):
        raise ValueError("Provide render_direction on the whole-slide route.")
    fields = {
        "medium": "画面媒介与质地",
        "camera": "观察位置、疏密与裁切",
        "integration": "场景、主证据和排字共享的构图连接",
        "accent": "只让哪一项业务关系获得最强对比",
        "preserve": "原图身份、字形层级、光色或数据尺度中不可改变的内容",
        "vary": "可变的镜头、构图重心或局部信息密度",
    }
    lines = []
    for field, label in fields.items():
        value = record.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Provide render_direction.{field}.")
        lines.append(f"{label}：{value.strip()}")
    return ("【整页表现决定（不是附图清单）】\n" + "\n".join(lines)
            + "\n先画出本题的证据关系与读序。把画面、读数和排字在同一全页内定稿，不把画面塞成右侧插图。日历勾选、图标数量、色带长度和物件高度若会被当成读数，只用真实数据生成；不能核对时用无格日历、抽象线条或非数量型构图。")
