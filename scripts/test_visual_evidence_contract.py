import copy, unittest
from xml.etree import ElementTree as ET
from compile_slide_prompt import compile_prompt
from visual_evidence_contract import contract, inspect, svg, complement_totals

SPEC={"prior":"前期","current":"本期","metric":"产能利用率","measure":"异常单","measure_max":50,"highlight":"一组",
      "rows":[{"name":"一组","prior":[60,100],"current":[85,100],"measure":35},
              {"name":"二组","prior":[52,100],"current":[61,100],"measure":10}]}
BRIEF={"style":"冷灰","takeaway":"一组先复核","scene":"办公楼登记台","reading":"先看利用率","on_slide":["一组先复核","异常单"],
       "visual_evidence_required":True,"visual_evidence_contract":{"mode":"scene","subject":"登记台","action":"领取号牌",
       "join":"台沿延伸到数据底","quiet_zone":"左侧","reject_subject":"服务机器人","corow":SPEC}}
class VisualEvidenceTests(unittest.TestCase):
    def test_frame_admits_more_rows_only_when_readable(self):
        d=copy.deepcopy(SPEC)
        d["rows"] += [dict(d["rows"][0],name=str(i)) for i in range(5)]
        with self.assertRaisesRegex(ValueError, "target frame"): svg(d)
        d["frame"]=dict(width=1500,height=1100,min_text=16)
        for mode in ("bound","period_columns"):
            d["label_mode"]=mode
            self.assertIn("一组",svg(d))
            for key,val in [("height",220),("width",230),("min_text",90)]:
                bad=dict(d,frame={**d["frame"],key:val})
                with self.assertRaisesRegex(ValueError,"smallest label"): svg(bad)
                with self.assertRaises(ValueError): contract(dict(BRIEF,visual_evidence_contract=dict(mode="evidence_only",reason="read",corow=bad)))
        for frame in (None,{},dict(width=0,height=1000,min_text=12),dict(width="NaN",height=10,min_text=12)):
            with self.assertRaises(ValueError): svg(dict(d,frame=frame))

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
    def derived(self):
        d=copy.deepcopy(SPEC)
        d.update(label_mode="period_columns",measure_mode="complement_change",measure="未完成量变化",disjoint_rows=True)
        for row in d["rows"]:
            row.pop("measure")
        return d

    def test_horizontal_values_and_signed_change_share_row(self):
        d=self.derived()
        d.update(split_change=True,measure_note="未完成件数",measure="净变化",ratio_note="合格 / 总数")
        d["rows"][1]["current"]=[40,100]
        image=ET.fromstring(svg(d))
        labels={x.text:x.attrib for x in image.findall(".//{*}text")}
        self.assertIn("未完成件数",labels)
        self.assertIn("净变化",labels)
        self.assertEqual(sum("合格 / 总数" in t for t in labels),1)
        for raw,change in (("40 → 15","−25"),("48 → 60","+12")):
            self.assertLess(float(labels[raw]["x"]),float(labels[change]["x"]))
            self.assertLess(abs(float(labels[raw]["y"])-float(labels[change]["y"])),2)
        self.assertEqual(labels["40 → 15"]["font-weight"],"500")
        self.assertEqual(labels["+12"]["font-weight"],"700")

    def test_horizontal_guard_and_projection_caption(self):
        d=self.derived()
        d.update(split_change=True)
        with self.assertRaisesRegex(ValueError,"group heading"): svg(d)
        d.update(measure_note="未完成件数")
        b=copy.deepcopy(BRIEF)
        b["visual_evidence_contract"]["corow"]=d
        self.assertIn("横向两列",compile_prompt(b))
        d.update(split_change="true")
        with self.assertRaisesRegex(ValueError,"boolean"): svg(d)

    def test_negative_change_and_net_share(self):
        d=self.derived()
        result=complement_totals(d)
        self.assertEqual((result["prior"],result["current"],result["change"]),(88,54,-34))
        self.assertAlmostEqual(float(result["share"]),100*25/34)
        image=svg(d)
        self.assertIn("40 → 15",image)
        self.assertIn("−25",image)
        bars=[el for el in ET.fromstring(image).findall(".//{*}rect") if el.get("height")=="20"]
        ends=[float(b.get("x"))+float(b.get("width")) for b in bars]
        self.assertAlmostEqual(ends[0],ends[1],places=2)
        self.assertAlmostEqual(float(bars[0].get("width"))/float(bars[1].get("width")),25/9,places=4)

    def test_mixed_changes_have_shared_zero_and_no_simple_share(self):
        d=self.derived()
        d["rows"][1]["current"]=[40,100]
        self.assertIsNone(complement_totals(d)["share"])
        bars=[el for el in ET.fromstring(svg(d)).findall(".//{*}rect") if el.get("height")=="20"]
        self.assertAlmostEqual(float(bars[0].get("x"))+float(bars[0].get("width")),float(bars[1].get("x")),places=2)
        d["rows"][1]["current"]=[27,100]
        self.assertEqual(complement_totals(d)["change"],0)
        self.assertIsNone(complement_totals(d)["share"])

    def test_all_unchanged_and_disjoint_guard(self):
        d=self.derived()
        for row in d["rows"]:
            row["current"]=row["prior"]
        self.assertIn('width="0.000"',svg(d))
        self.assertIsNone(complement_totals(d)["share"])
        d.pop("disjoint_rows")
        with self.assertRaisesRegex(ValueError,"disjoint"): complement_totals(d)

    def test_denominator_changes_and_conflicting_measure(self):
        d=self.derived()
        d["rows"][0].update(current=[85,140])
        self.assertIn("40 → 55",svg(d))
        d["rows"][0]["measure"]=55
        with self.assertRaisesRegex(ValueError,"conflicts"): svg(d)

    def test_native_projection_keeps_data_and_spacing(self):
        from period_column_objects import objects
        d=copy.deepcopy(SPEC)
        d.update(label_mode="period_columns",projection=True,ratio_note="达标量 / 总量")
        def render(width):
            return objects(d,prefix="proof",x=12,y=8,width=width)
        ops=render(1200)
        self.assertEqual(len(set(x["id"] for x in ops)),len(ops))
        labels=[x["text"] for x in ops if x["kind"]=="text"]
        self.assertEqual(labels.count(d["ratio_note"]),2)
        self.assertIn("85 / 100",labels)
        self.assertIn("+25",labels)
        self.assertTrue(all(x["w"]>0 and x["h"]>0 for x in ops))
        for a,b in zip(ops,render(600)):
            self.assertEqual(a["w"],2*b["w"])
        d["label_mode"]="bound"
        with self.assertRaisesRegex(ValueError,"period_columns"): render(1200)

    def test_direction_matches_chosen_layout(self):
        b=copy.deepcopy(BRIEF)
        for mode,words in (("period_columns","按时间分列"),("bound","基线遇字留白")):
            b["visual_evidence_contract"]["corow"]["label_mode"]=mode
            self.assertIn(words,compile_prompt(b))

    def test_two_through_four_rows_zero_full_and_large_measures(self):
        for mode in ("bound","period_columns"):
            for count in (2,3,4):
                with self.subTest(mode=mode,count=count):
                    d=copy.deepcopy(SPEC)
                    names=["东部沿海服务区","Seoul & Busan","机场出口服务小组","北区"]
                    d.update(label_mode=mode,measure_max=1234567,highlight=names[0],rows=[])
                    for i,(p,c) in enumerate([(0,100),(100,0),(0,0),(99,100)][:count]):
                        d["rows"].append(dict(name=names[i],prior=[p,100],current=[c,100],
                                              measure=[1234567,0,100,765432][i]))
                    root=ET.fromstring(svg(d))
                    read=[x.text for x in root.findall(".//{*}text")]
                    bars=root.findall(".//{*}rect")
                    self.assertIn("0%",read)
                    self.assertIn("100%",read)
                    self.assertIn("东部沿海服务区",read)
                    self.assertIn("1234567",read)
                    self.assertEqual(len(bars),count)
                    self.assertEqual(float(bars[1].get("width")),0)
                    if count==4:
                        ratio=float(bars[3].get("width"))/float(bars[0].get("width"))
                        self.assertAlmostEqual(ratio,765432/1234567,places=5)
    def test_period_columns_chronology_and_unrounded_deltas(self):
        d=copy.deepcopy(SPEC)
        d["label_mode"]="period_columns"
        d["rows"][0].update(prior=[2,3],current=[1,3])
        root=ET.fromstring(svg(d))
        labels={el.text:float(el.get("x")) for el in reversed(root.findall(".//{*}text"))}
        self.assertLess(labels["前期"],labels["本期"])
        self.assertEqual(labels["前期"],labels["2 / 3"])
        self.assertEqual(labels["本期"],labels["33.3%"])
        self.assertIn("−33.3",labels)
        self.assertIn("+9",labels)
    def test_too_long_fails_before_drawing(self):
        for mode in ("bound","period_columns"):
            d=copy.deepcopy(SPEC)
            d.update(label_mode=mode,highlight="很长的对象名称"*10)
            d["rows"][0]["name"]=d["highlight"]
            with self.assertRaisesRegex(ValueError,"split the page"): svg(d)
    def test_fractional_secondary_measure_is_preserved(self):
        d=copy.deepcopy(SPEC)
        d["rows"][1]["measure"]="0.670"
        self.assertIn(">0.67</text>",svg(d))
    def test_bad_denominator_cannot_draw(self):
        s=copy.deepcopy(SPEC);s["rows"][0]["prior"]=[6,0]
        with self.assertRaises(ValueError): svg(s)
    def test_evidence_only(self):
        b=copy.deepcopy(BRIEF); b["visual_evidence_contract"]={"mode":"evidence_only","reason":"非照片可验证"}
        self.assertIn("不补照片",compile_prompt(b))
    def test_signed_bar_scanline(self):
        from visual_evidence_contract import check_bar_scanline as check
        w,r,b=(255,255,255),(170,20,40),(3,130,150)
        kw=dict(origin=24,pixels_per_unit=4,bars=[(r,-4),(b,2)])
        self.assertEqual(check([w]*8+[r]*16+[b]*8+[w]*16,**kw),[-16,8])
        for wrong in [[w]*24+[r]*16+[w]*8,[w]*16+[r]*8+[b]*8+[w]*16,[w]*8+[r]*8+[w]*4+[r]*4+[b]*8+[w]*16]:
            with self.assertRaises(ValueError):check(wrong,**kw)
        with self.assertRaises(ValueError):check([w]*8+[r]*4,origin=4,pixels_per_unit=4,bars=[(r,0)])
if __name__=="__main__":unittest.main()
