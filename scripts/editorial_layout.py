"""Translate reader tasks into distinct figure-ground layouts on the image-first route."""
ROLES = {
    "opening": "用一个场景、成果或读数定视点；全部证据服从一个共同版心。不把阅读型总览做成空封面。",
    "diagnosis": "主证据横贯版心并先被读到；两项旁证在同一网格下并肩，各用更轻一级字重。禁止三块并列同权和一整栏重复解释。保留主图真正需要的零线、尺度与空间。",
    "choice": "每个方案占同一行或列，让三项证据对齐。选中方案用整行或整列的轻微底色强调；把排除原因放在对应方案和发生超限的读数旁，后续动作一行收束，不另起巨大决策栏。需要互比的同单位图用同向同区间同样长度的量尺。",
    "process": "用动作发生的空间、阶段或时间作全页阅读路径，把说明放在对应动作旁。没有数量不伪造坐标。",
    "product": "让实物、成果或界面本身承担解释，在对应局部标出证据；不用图标加长段并列文案。",
    "closing": "收束到一个能执行的动作。支持证据就近对齐，责任、边界和期限不另做装饰卡。",
}

def layout_direction(brief):
    if not isinstance(brief,dict) or brief.get("visual_route") != "whole_slide_v1":
        return ""
    spec=brief.get("editorial_layout")
    if spec is None:
        return ""
    if not isinstance(spec,dict) or spec.get("role") not in ROLES:
        raise ValueError("Choose an editorial_layout role.")
    required=("first_read","anchor","scene_bridge")
    if any(not isinstance(spec.get(k),str) or not spec[k].strip() for k in required):
        raise ValueError("Define first_read, anchor and scene_bridge as drawing instructions.")
    previous=spec.get("previous_page")
    if previous is not None and (not isinstance(previous,dict) or
        any(not isinstance(previous.get(k),str) or not previous[k].strip() for k in ("carry","change"))):
        raise ValueError("Interior layout requires what carries across and what changes.")
    instructions=[
        "只把批准的可见文字画在页面上，其余文字只作制图控制，不印刷。",
        "沿相同版心、左右页边和一种字族排版。标题、主图读数、旁证和来源至少分出三层，紧凑页缩题头而不缩关键读数。",
        ROLES[spec["role"]],
        "第一眼："+spec["first_read"],
        "让版面沿同一锚点组织："+spec["anchor"],
        "场景融入证据区的方式："+spec["scene_bridge"],
        "场景不可被切成窄照片或公共页眉。若媒介是图形，延续同一底材和光色，让图形成为主体。",
        "内页不能靠放大标题或减证据赢第一眼；缩半幅仍先读出主张再找到主证据。"]
    if previous:
        instructions.extend(("承接相邻页："+previous["carry"],"内页换取景或阅读结构："+previous["change"]))
    return "\n".join(instructions)
