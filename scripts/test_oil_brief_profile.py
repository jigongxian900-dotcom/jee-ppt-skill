from pathlib import Path
from shutil import copy2
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from compile_slide_prompt import compile_prompt
from oil_brief_profile import BASELINE, LEGACY_POLICY, POLICY, RELATION_RULE, TITLES, inspect_relations, inspect_report, metadata, verify_record

STYLE=dict(surface="冷灰纸面",temperature="冷灰，暖影仅保留在物件",ink="石墨黑",accent="氧化铜区分待复核项",
           medium="现场物件摄影与开放网格",light="右上柔光",type="窄体黑体与等宽数字")

def page(phase="anchor", scenario="report"):
    return dict(style="现场纪实",takeaway="先做支线对照",scene="工件架留出检验台",reading="先读判断，再读工单",
                reading_mode="report" if scenario=="report" else "presentation",
                on_slide=["先做支线对照","本期共 84 笔"],visual_prompt_profile=LEGACY_POLICY,
                oil_brief=dict(slide_id="P1",scenario=scenario,audience="区域负责人",viewing_context="无人讲解转发",
                   physical_subject="工装台的前缘",visible_action="沿工作台登记和复核",proof_relation="哪些工单接着进入对照",
                   quiet_zone="版心左半留净",style_dna=STYLE),
                production_handoff=dict(phase=phase,premise="先做哪条线",finding="先做支线对照",evidence="本期共 84 笔",
                   next_question="怎样验证",composition="层叠紧凑",art_job="工位关系接上读数",
                   shot_kind="establish",shot_description="侧向全景"))
def derived():
    b=page("derived")
    del b["style"]
    b["oil_brief"].update(slide_id="P2")
    b["production_handoff"].update(premise="怎样验证",next_question="复核后再决定",shot_kind="overhead",shot_description="俯视")
    b["shot"]="俯视"
    return b

class OilProfileTest(unittest.TestCase):
    def test_six_sections_keeps_evidence_and_baseline(self):
        b=page()
        raw=compile_prompt(b)
        self.assertEqual([line[1:-1] for line in raw.splitlines() if line.startswith("【") and line.endswith("】")],list(TITLES))
        self.assertIn("先做支线对照",raw)
        self.assertIn("本期共 84 笔",raw)
        self.assertTrue(raw.strip().endswith(BASELINE.read_text(encoding="utf-8-sig").strip()))
    def test_unsupported_order_cannot_be_approved(self):
        b=page()
        self.assertIn(RELATION_RULE,compile_prompt(b))
        with self.assertRaisesRegex(ValueError,"inspect and locate"):
            inspect_relations(b,{})
        check={"anchor":"B3, middle rail","observation":"Two parallel groups",
               "unsupported":["first two slots assigned to control without approval"]}
        with self.assertRaisesRegex(ValueError,"unsupported visual relation"):
            inspect_relations(b,{"visible_relation_review":check})
        check["unsupported"]=[]
        inspect_relations(b,{"visible_relation_review":check})
        inspect_relations({},{})

    def test_report_contents_can_stay_free_of_scene(self):
        b=page()
        b["visual_prompt_profile"]=POLICY
        b["on_slide"]+=["只试两站","暂不推广"]
        p=dict(role="decision",action="只试两站",boundary="暂不推广",
               evidence=[dict(id="counts",copy="本期共 84 笔",job="明确样本范围")],
               visual_role="none",encoding="direct_text")
        b["report_plan"]=p
        compiled=compile_prompt(b)
        self.assertIn("不画场景、人物、装饰图或道具",compiled)
        self.assertIn("明确样本范围",compiled)
        self.assertNotIn("用工装台的前缘",compiled)
        with self.assertRaisesRegex(ValueError,"actual image"):inspect_report(b,{})
        observed=dict(evidence={"counts":"左下"},encoding="direct_text",visual_role="none",
                      action_anchor="顶部",boundary_anchor="正下方",reading_observation="标题后读证据")
        inspect_report(b,{"report_content_review":observed})
        observed["evidence"]={}
        with self.assertRaisesRegex(ValueError,"every required"):inspect_report(b,{"report_content_review":observed})
        p["encoding"]="scaled"
        with self.assertRaisesRegex(ValueError,"scale proof"):compile_prompt(b)
        p["encoding"]="direct_text"
        p["boundary"]="原稿没有"
        with self.assertRaisesRegex(ValueError,"does not authorize"):compile_prompt(b)

    def test_report_hidden_scale_accepts_correct_lengths_not_missing_scale(self):
        from chart_precision import check_precision
        b=page()
        b["visual_prompt_profile"]=POLICY
        b["report_plan"]=dict(role="explanation",visual_role="none",encoding="scaled",
            evidence=[dict(id="period",copy="本期共 84 笔",job="总体范围")])
        b["chart_precision"]=dict(policy="linear_marks_v1",values={"previous":5,"current":3},
            ticks=[0,3,6],axis_visibility="hidden",scale_anchors={"reference start":0,"reference end":6},
            tolerance=0.10)
        prompt=compile_prompt(b)
        self.assertIn("轴可不画",prompt)
        self.assertIn("隐轴不等于",prompt)
        proof=dict(anchors_px={"reference start":300,"reference end":1003},
            anchor_evidence={"reference start":"equal track left edge","reference end":"equal track right edge"},
            marks_px={"previous":886,"current":652})
        self.assertAlmostEqual(check_precision(b,proof)["current"],3,places=1)
        proof["marks_px"]["current"]=594
        with self.assertRaisesRegex(ValueError,"outside tolerance"):check_precision(b,proof)
        proof["marks_px"]["current"]=652
        proof["anchors_px"].pop("reference start")
        with self.assertRaisesRegex(ValueError,"scale anchors"):check_precision(b,proof)

    def test_current_period_cannot_claim_continuity_unless_comparable_values_registered(self):
        b=page()
        b["visual_prompt_profile"]=POLICY
        b["takeaway"]=b["production_handoff"]["finding"]="两站仍占大部分缺口"
        b["on_slide"][0]=b["takeaway"]
        p=b["report_plan"]=dict(role="explanation",visual_role="none",encoding="direct_text",
            evidence=[dict(id="current",copy="本期共 84 笔",job="本期量")],
            claim_support=dict(mode="current_only"))
        with self.assertRaisesRegex(ValueError,"implies continuity"):
            compile_prompt(b)
        p["claim_support"]=dict(mode="same_series",prior_id="prior",current_id="current",scope="同范围",prior_period="上期",current_period="本期")
        with self.assertRaisesRegex(ValueError,"distinct registered evidence"):
            compile_prompt(b)
        b["on_slide"].append("上期共 82 笔")
        p["evidence"].append(dict(id="prior",copy="上期共 82 笔",job="对照量",period="上期",comparison_scope="全仓"))
        p["evidence"][0].update(period="本期",comparison_scope="全仓")
        with self.assertRaisesRegex(ValueError,"declared subject"):
            compile_prompt(b)
        p["claim_support"]["scope"]="两站未回占全部未回"
        b["on_slide"]+=["上期两站未回 11/18","本期两站未回 11/15"]
        p["evidence"] += [dict(id="prior_share",copy="上期两站未回 11/18",job="同口径上期集中度",
                               period="上期",comparison_scope=p["claim_support"]["scope"]),
                          dict(id="current_share",copy="本期两站未回 11/15",job="同口径本期集中度",
                               period="本期",comparison_scope=p["claim_support"]["scope"])]
        p["claim_support"].update(prior_id="prior_share",current_id="current_share")
        self.assertIn("同口径前后两期",compile_prompt(b))
        b["takeaway"]=b["production_handoff"]["finding"]="本期两站占大部分缺口"
        b["on_slide"][0]=b["takeaway"]
        p["claim_support"]=dict(mode="current_only")
        self.assertIn("不用标题",compile_prompt(b))

    def test_shared_target_is_not_a_column_and_each_period_is_explicit(self):
        b=page()
        b["visual_prompt_profile"]=POLICY
        copy={"total":"本期共 84 笔","target":"目标 85%","a1":"66%（66/100）","a2":"72%（72/100）",
              "b1":"84%（84/100）","b2":"88%（88/100）"}
        b["on_slide"].extend(x for x in copy.values() if x not in b["on_slide"])
        b["report_plan"]=dict(role="explanation",visual_role="none",encoding="direct_text",
            evidence=[dict(id=k,copy=v,job="对照同一口径") for k,v in copy.items()],
            comparison_grid=dict(columns=["前7天","近7天"],shared_ref="target",
                rows=[dict(label="北组",evidence_ids=["a1","a2"]),dict(label="南组",evidence_ids=["b1","b2"])]))
        self.assertIn("「目标 85%」是表外共享说明",compile_prompt(b))
        grid=b["report_plan"]["comparison_grid"]
        grid["columns"][0]="目标 85%"
        with self.assertRaisesRegex(ValueError,"outside the comparison"):compile_prompt(b)
        grid["columns"][0]="前7天"; grid["rows"][1]["evidence_ids"]=["b2"]
        with self.assertRaisesRegex(ValueError,"needs a value"):compile_prompt(b)
        grid["rows"][1]["evidence_ids"]=["b1","b2"]
        rec=dict(evidence={k:"可见值" for k in copy},visual_role="none",encoding="direct_text",reading_observation="标题、主体、脚注",
            comparison_grid_review=dict(aligned_periods=True,benchmark_outside_columns=False,no_empty_or_merged_value_cells=True,
                                      benchmark_location="共享说明",row_location="开放表格"))
        with self.assertRaisesRegex(ValueError,"common comparison columns"):inspect_report(b,dict(report_content_review=rec))
        rec["comparison_grid_review"]["benchmark_outside_columns"]=True
        inspect_report(b,dict(report_content_review=rec))
        grid["scaled_panel"]="total"
        with self.assertRaisesRegex(ValueError,"separate evidence item"):compile_prompt(b)
        b["report_plan"]["encoding"]="scaled"
        b["chart_precision"]=dict(policy="linear_marks_v1",values={"a":5,"b":3},ticks=[0,5,10],
            axis_visibility="hidden",scale_anchors={"left":0,"right":10},tolerance=0.5)
        self.assertIn("本页只有一处比例图",compile_prompt(b))
        rec["encoding"]="scaled"
        rec["comparison_grid_review"].update(scaled_panel_count=2,scaled_panel_location="右下与左下")
        with self.assertRaisesRegex(ValueError,"unexpected proportional panels"):inspect_report(b,dict(report_content_review=rec))
        rec["comparison_grid_review"].update(scaled_panel_count=1,scaled_panel_location="右下")
        inspect_report(b,dict(report_content_review=rec))

    def test_context_is_part_of_layout_not_a_fact(self):
        b=page()
        b["visual_prompt_profile"]=POLICY
        scene=dict(role="illustrative",motif="售后收件托盘",layout_link="托盘边线承接页眉",
                   light="同一侧光",quiet_area="数据区")
        p=b["report_plan"]=dict(role="explanation",visual_role="context",encoding="direct_text",
             scene_integration=scene,evidence=[dict(id="counts",copy="本期共 84 笔",job="核对数据")])
        prompt=compile_prompt(b)
        self.assertIn("场景不是另贴一个插图",prompt)
        self.assertIn("托盘边线承接页眉",prompt)
        rec=dict(evidence={"counts":"左下"},encoding="direct_text",visual_role="context",reading_observation="先结论后数值")
        with self.assertRaisesRegex(ValueError,"actual layout seam"):inspect_report(b,{"report_content_review":rec})
        rec["scene_integration_review"]=dict(scene_location="右上",layout_link="页眉转折",quiet_area="底部",
                                            same_light=True,unverified_readout=False)
        inspect_report(b,{"report_content_review":rec})
        rec["scene_integration_review"]["unverified_readout"]=True
        with self.assertRaisesRegex(ValueError,"protected reading area"):inspect_report(b,{"report_content_review":rec})
        p["visual_role"]="none"
        with self.assertRaisesRegex(ValueError,"topic-native motif"):compile_prompt(b)

    def test_scene_mode_and_no_copy_rewrite(self):
        b=page(scenario="live")
        self.assertIn("不把讲稿整段上屏",compile_prompt(b))
        b["on_slide"].append("错误｜分隔")
        with self.assertRaisesRegex(ValueError,"full-width"):compile_prompt(b)
        b=page(scenario="brand")
        with self.assertRaisesRegex(ValueError,"identity and touchpoint"):compile_prompt(b)
    def test_compiler_real_file_order_and_appendix(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)
            mother=d/"image.png"; mother.write_bytes(b"selected fixture bytes")
            bg=d/"bg.png"; bg.write_bytes(b"background fixture bytes")
            h=hashlib.sha256(mother.read_bytes()).hexdigest()
            b=derived()
            style=dict(style="共用",style_dna=STYLE,master_image="image.png",background_image="bg.png",anchor_sha256=h,anchor_shot="establish",anchor_slide_id="P1")
            for n,v in [("p1.json",page()),("p2.json",b),("style.json",style)]:
                (d/n).write_text(json.dumps(v,ensure_ascii=False),encoding="utf-8")
            cmd=[sys.executable,str(Path(__file__).with_name("compile_slide_prompt.py")),"--brief",str(d/"p2.json"),"--out",str(d/"p.txt"),"--request-record",str(d/"r.json"),"--deck-style",str(d/"style.json"),"--sequence",str(d/"p1.json"),str(d/"p2.json")]
            run=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8")
            self.assertEqual(run.returncode,0,run.stderr)
            rec=json.loads((d/"r.json").read_text(encoding="utf-8"))
            self.assertEqual([Path(x["file"]).name for x in rec["attachments"]],["image.png","bg.png"])
            self.assertEqual(rec["visual_prompt"],metadata(b,style))
            prompt=(d/"p.txt").read_text(encoding="utf-8")
            mood=dict(slide_id="P1",content_sha256="C",design_version="v1",selected_visual=dict(sha256=h,approved=dict(image_sha256=h,by="owner",record_id="fixture",content_sha256="C",design_version="v1")))
            cur=dict(slide_id="P2",selected_visual=dict(generation=dict(submitted_reference_sha256=[a["sha256"] for a in rec["attachments"]])))
            verify_record(rec,prompt,b,cur,{"P1":mood},required=LEGACY_POLICY,deck_style=style,owner="owner")
            with self.assertRaisesRegex(ValueError,"relation guard"):
                verify_record(rec,prompt.replace(RELATION_RULE,""),b,cur,{"P1":mood},required=LEGACY_POLICY,deck_style=style,owner="owner")
            cur["selected_visual"]["generation"]["submitted_reference_sha256"]=[]
            with self.assertRaisesRegex(ValueError,"ordered reference"):verify_record(rec,prompt,b,cur,{"P1":mood},required=LEGACY_POLICY,deck_style=style,owner="owner")
            cur["selected_visual"]["generation"]["submitted_reference_sha256"]=[a["sha256"] for a in rec["attachments"]]
            mood["selected_visual"]["approved"]["by"]="not owner"
            with self.assertRaisesRegex(ValueError,"owner-selected"):verify_record(rec,prompt,b,cur,{"P1":mood},required=LEGACY_POLICY,deck_style=style,owner="owner")
            mother.write_bytes(b"unexpected bytes")
            run=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8")
            self.assertNotEqual(run.returncode,0)
            self.assertIn("changed after direction freeze",run.stderr)
    def test_no_swatches_or_adjacent_duplicate(self):
        d=dict(style="共用",style_dna=STYLE,master_image="p1.png",swatch_image="a.png",anchor_sha256="a"*64,anchor_shot="establish",anchor_slide_id="P1")
        with self.assertRaises(ValueError):compile_prompt(derived(),deck_style=d,style_only=True)
        d["anchor_shot"]="overhead"
        with self.assertRaisesRegex(ValueError,"camera role"):compile_prompt(derived(),deck_style=d)
