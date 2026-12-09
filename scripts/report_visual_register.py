"""Visual register for honest internal operating-report image drafts."""
MODES = {"operating_report", "expressive", "inherit_reference"}

def register(brief):
    if brief.get("visual_route") != "whole_slide_v1":
        return None
    mode = brief.get("visual_register")
    if mode is None:
        return "operating_report" if brief.get("reading_mode") == "report" else None
    if not isinstance(mode, str) or mode not in MODES:
        raise ValueError("Unknown visual_register.")
    return mode

def visual_mode(brief):
    return brief.get("report_visual","theme_edge")

def report_direction(brief):
    if register(brief) != "operating_report":
        return ""
    visuals=visual_mode(brief)
    if not isinstance(visuals,str) or visuals not in {"theme_edge","diagram","documentary","none"}:
        raise ValueError("Use theme_edge, diagram, documentary, or none.")
    scene={
        "theme_edge":"保留边缘题材氛围和可辨识的主题。让一个符合业务现场的物件、局部场景或轮廓留在页眉外沿、上角或外侧低冲突区域，和题材相符的浅色底材融成一页，不画整页纯白板。连续页延续同一主题语言但换取景。中央数据区保留清楚底色，影响读数前先让图片退让。生成的场景只作背景，不冒充项目事实；给定实物或照片按要求原样保留。",
        "diagram":"不生成照片背景。若需要识别对象，用一处极小的业务结构图，图示只解释关系，不能替代定量图。",
        "documentary":"真实素材只作为有角色的实物证据或局部纪实配图，保持自然曝光和比例；生成的场景不得当实地证据。",
        "none":"不使用插画或照片，主图就是整页视觉主角。",
    }[visuals]
    return (
        "这是领导拿来讨论、能打印也能投屏的真实经营会内页，不是发布海报。此标准优先于可能来自参考图的装饰风格。"
        "用带题材气质的平整浅色底、自然的黑灰印刷字、同一字族的稳定字阶、实色细线与留白。标题写清判断，不做标语巨字，不在标题旁画短装饰线。"
        "主色只用来指出重要比较；其余系列用明度和清晰标签区分，红色仅用于负项或超线。"
        "不要电影式高光、夕阳渲染、强渐变、假纸纹、浮影、立体曲面、荧光、标识或无数据线条。"
        "不加假公司、假标志、假时间、假来源和假备注；不要把提示词、审核语句、图型名或证据内部编号画上屏。"
        "不要为留白减少已冻结的图表。保留每组证据的可量图形、原数据、单位和可复核读数；一组同单位比较用相同起点、范围和绘图长度。"
        +scene
    )
