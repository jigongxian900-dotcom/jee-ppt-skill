"""Compile and review content-led integration without obligating decoration."""
from l5_evidence import label, need

NUMERIC_SURFACES={"copy","chart","prop"}
CLAIM_ROLES={"actual","target","threshold","activity","qualifier","derived","scale"}
INCIDENTAL_ROLES={"identifier","folio"}
CLAIM_KEY=("surface","role","text","context")


def _numeric_key(row, roles):
    need(isinstance(row,dict) and all(label(row.get(k)) for k in CLAIM_KEY),
         "record numeric surface, role, exact text and visible context")
    need(row["surface"] in NUMERIC_SURFACES and row["role"] in roles,
         "invalid numeric surface or role")
    return tuple(row[k].strip() for k in CLAIM_KEY)


def _literal_numeric_span(atom, copy):
    # Not OCR or classification: only guard a declared literal against a
    # partial match (e.g. a lone '5' registered against '15').
    for i in range(len(copy)):
        if not copy.startswith(atom,i):continue
        j=i+len(atom)
        if atom[0].isdecimal() and i and copy[i-1].isdecimal():continue
        if atom[-1].isdecimal() and j<len(copy) and copy[j].isdecimal():continue
        return True
    return False


def numeric_contract(brief,spec):
    audit=spec.get("numeric_claim_audit")
    if "numeric_claim_audit" not in spec:return None
    need(isinstance(audit,dict) and isinstance(audit.get("approved"),list),
         "numeric claim audit needs a frozen approved claim list")
    incidental=audit.get("allowed_incidental",[])
    need(isinstance(incidental,list),"allowed_incidental must be a list")
    screen=brief.get("on_slide",[])
    accepted=set()
    for row, roles in [(x,CLAIM_ROLES) for x in audit["approved"]]+[(x,INCIDENTAL_ROLES) for x in incidental]:
        key=_numeric_key(row,roles)
        need(key not in accepted,"duplicate numeric tuple")
        source=row.get("frozen_copy")
        need(label(source) and source in screen and _literal_numeric_span(key[2],source) and key[3] in source,
             "numeric text and visible context must belong to the same exact frozen copy statement")
        accepted.add(key)
    return audit


ROLES={
    "structure":"物件轮廓、光影或边界承担实际分区、对齐或读序，不额外套图框",
    "evidence":"让局部、照片或图形直接解释一个关系，标注贴到正确的实体位置",
    "context":"只留能定位业务的场景线索，不把示意物当证据；净区和场景共用一套构图",
    "evidence_only":"主证据本身即主视觉；没有合适素材就不补装饰",
}

def lists(spec,key):
    result=spec.get(key)
    need(isinstance(result,list) and all(label(x) for x in result), f"{key}: list of nonempty text required")
    need(len({x.strip() for x in result})==len(result), f"{key}: repeated entries")
    return result

def contract(brief):
    spec=brief.get("page_integration")
    if spec is None:return None
    need(isinstance(spec,dict) and spec.get("policy")=="page_integration_v1","bad page integration contract")
    for field in ("focus","carrier","join","after_removal","reader_job"):
        need(label(spec.get(field)),f"integration requires {field}")
    need(isinstance(spec.get("role"),str) and spec["role"] in ROLES,"choose a functional visual role")
    beats=lists(spec,"read_path")
    need(2<=len(beats)<=5 and spec["focus"]==beats[0],"first read must match the unique focus; sequence needs 2–5 different beats")
    material=spec.get("material")
    if spec["role"] in {"structure","evidence","context"} and material is not None:
        need(isinstance(material,dict) and all(label(material.get(x)) for x in ("surface","light","identity")),"specify observable surface, light and retained identity")
    if spec.get("subject_dominant") is True:
        need(spec["role"] in {"structure","evidence"} and material is not None,"subject-led pages require observable material checks")
    if "allowed_actions" in spec:
        allow=lists(spec,"allowed_actions")
        need(set(allow)<=set(brief.get("on_slide",[])),"permitted action text must belong to the frozen on-slide copy")
    numeric_contract(brief,spec)
    return spec

def compile_integration(brief):
    spec=contract(brief)
    if not spec:return ""
    priority=f"阅读任务：{spec['reader_job']}。最强的字号、面积或对比只给第一眼：{spec['focus']}。"
    rest=f"画面路径：{' → '.join(spec['read_path'])}。后面的证据或说明退一级，不平分版心。"
    carrier=f"用{spec['carrier']}做这页的视觉载体。{ROLES[spec['role']]}。衔接：{spec['join']}。"
    diagnostics=f"移除这个视觉后会损失：{spec['after_removal']}。若只是少了一张图或装饰，就让其退位。"
    material=spec.get("material")
    tangible=(f"可见的物面：{material['surface']}；光线表现：{material['light']}；跨页保留：{material['identity']}。材质看得出来，不靠标签宣布。"
              if material else "")
    scope=""
    if "allowed_actions" in spec:
        actions=spec["allowed_actions"]
        scope=("本页只允许以下执行语句："+"；".join(actions)+"。其他对象仅为证据，不能改成行动对象。"
               if actions else "本页只呈现诊断证据，不得在标题、小字、页脚或图旁擅加任何试点、处置或已批准行动。")
    numeric=""
    if "numeric_claim_audit" in spec:
        numeric=(
            "凡可读成事实、规则、目标、阈值、活动或限定的数字，必须来自冻结文案，并保持原角色、对象、单位和对应位置。"
            "同样的数字不能改成另一条分析判断。柜面、显示屏、仪表、吊牌、包装和其他场景表面不擅加可被当成证据或操作要求的数字；未提供的就留空、避开或用不可读的非文字质感。"
            "已冻结的数据值、直标、尺度或非证据编号照要求保留；不把设计内部量尺作为上屏文案。"
        )
    return "【构图主角与视觉作用】\n"+"\n".join(x for x in (priority,rest,carrier,diagnostics,tangible,scope,numeric) if x)

def integration_axes(spec):
    if not spec:return {}
    axes={"focus_without_labels":"half","functional_scene_join":"full","visible_path":"half"}
    if spec.get("material"):axes["subject_surface_and_light"]="full"
    if "allowed_actions" in spec:axes["actual_visible_action_scope"]="full"
    if "numeric_claim_audit" in spec:axes["actual_visible_numeric_claims"]="full"
    return axes

def check_actions(spec,review):
    if not spec or "allowed_actions" not in spec:return
    rows=review.get("observed_action_copy")
    need(isinstance(rows,list) and all(label(x) for x in rows),"transcribe all actual visible actions, even if none")
    need(set(rows)==set(spec["allowed_actions"]),"visible action scope diverges from frozen copy")


def check_numeric_claims(spec,review):
    if not spec or "numeric_claim_audit" not in spec:return
    audit=spec["numeric_claim_audit"]
    observed=review.get("observed_numeric_claims")
    scanned=review.get("numeric_surface_scan")
    need(isinstance(scanned,dict) and set(scanned)==NUMERIC_SURFACES
         and all(label(x) for x in scanned.values()),"inspect copy, charts and visual props and record each surface")
    need(isinstance(observed,list),"transcribe visible numeric claims even when none")
    required={_numeric_key(x,CLAIM_ROLES) for x in audit["approved"]}
    permitted=required|{_numeric_key(x,INCIDENTAL_ROLES) for x in audit.get("allowed_incidental",[])}
    seen=set()
    for row in observed:
        key=_numeric_key(row,CLAIM_ROLES|INCIDENTAL_ROLES)
        need(label(row.get("location")),"record actual rendered location for each observed number")
        if key[1] in INCIDENTAL_ROLES:
            need(label(row.get("incidental_reason")),"explain why this rendering cannot be read as a quantitative claim")
        need(key in permitted,"unsupported visible numeric claim: "+repr(key)+" at "+row["location"])
        seen.add(key)
    need(required<=seen,"required source-backed numeric claim is missing or changed")
