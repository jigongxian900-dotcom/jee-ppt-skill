import copy, unittest
from xml.etree import ElementTree as ET
from compile_slide_prompt import compile_prompt
from visual_evidence_contract import contract, inspect, svg

SPEC={"prior":"前期","current":"本期","metric":"产能利用率","measure":"异常单","measure_max":50,"highlight":"一组",
      "rows":[{"name":"一组","prior":[60,100],"current":[85,100],"measure":35},
              {"name":"二组","prior":[52,100],"current":[61,100],"measure":10}]}
BRIEF={"style":"冷灰","takeaway":"一组先复核","scene":"办公楼登记台","reading":"先看利用率","on_slide":["一组先复核","异常单"],
       "visual_evidence_required":True,"visual_evidence_contract":{"mode":"scene","subject":"登记台","action":"领取号牌",
       "join":"台沿延伸到数据底","quiet_zone":"左侧","reject_subject":"服务机器人","corow":SPEC}}
class VisualEvidenceTests(unittest.TestCase):
    def test_non_prompt_only(self):
        p=compile_prompt(BRIEF)
        for part in ("登记台","服务机器人","台沿延伸到数据底","全页体积光","不同单位绝不共尺"):
            self.assertIn(part,p)
    def test_cannot_skip(self):
        b=copy.deepcopy(BRIEF)
        b.pop("visual_evidence_contract")
        with self.assertRaisesRegex(ValueError,"missing visual evidence"): compile_prompt(b)
    def test_reject_missing_or_false_visual_proof(self):
        with self.assertRaises(ValueError): inspect(BRIEF,{})
        r={"first_fixation":"主图","evidence_location":"左","actual_join":"桌沿","subject_match":True,
           "pasted_panel":False,"overshading":False,"paired_rows":True,"observed_scenario_distinct":True,"scale_witness":"两个量尺"}
        inspect(BRIEF,{"visual_evidence_review":r})
        r["pasted_panel"]=True
        with self.assertRaisesRegex(ValueError,"continuous"): inspect(BRIEF,{"visual_evidence_review":r})
    def test_geometry_exact_on_both_units(self):
        root=ET.fromstring(svg(SPEC)); ns={"s":"http://www.w3.org/2000/svg"}
        bars=root.findall(".//s:rect",ns); pts=root.findall(".//s:circle",ns)
        self.assertEqual([b.attrib["x"] for b in bars],["764","764"])
        self.assertEqual([float(b.attrib["width"]) for b in bars],[165.2,47.2])
        self.assertEqual([float(x.attrib["cx"]) for x in pts],[480.8,611.55,438.96,486.03])
    def test_bad_denominator_cannot_draw(self):
        s=copy.deepcopy(SPEC);s["rows"][0]["prior"]=[6,0]
        with self.assertRaises(ValueError): svg(s)
    def test_evidence_only(self):
        b=copy.deepcopy(BRIEF); b["visual_evidence_contract"]={"mode":"evidence_only","reason":"非照片可验证"}
        self.assertIn("不补照片",compile_prompt(b))
if __name__=="__main__":unittest.main()

