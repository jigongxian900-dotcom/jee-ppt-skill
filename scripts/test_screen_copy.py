"""Exercise the visible-copy checks and real prompt compiler without network access."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from compile_slide_prompt import compile_prompt
from review_screen_copy import review
from test_image_sequence import spread


class ScreenCopyTest(unittest.TestCase):
    def codes(self, *lines):
        return [i["code"] for i in review({"on_slide": list(lines)})["findings"]]

    def test_action_and_scope_are_not_banned(self):
        self.assertEqual(self.codes("未完成检测，不允许开放", "费用未含税", "少于 5 人就取消"), [])
        self.assertEqual(self.codes("登记人数不等于实际入场人数", "退票单独统计"), [])
        self.assertEqual(self.codes("不合格品不得出库", "否则停发并登记"), [])

    def test_related_cautions(self):
        self.assertIn("stacked_qualifications", self.codes("退件数不代表损坏件数", "也不能判断客户拒收原因"))
        self.assertIn("stacked_qualifications", self.codes("缺少发件记录，无法判断退件率"))
        self.assertEqual(self.codes("退件率无法判断", "柜台登记只记退件"), [])

    def test_notes_are_not_read(self):
        b = {"on_slide":["周五移至新址"], "notes":"需要特别说明的是，客人尚不能判断"}
        self.assertFalse(review(b)["findings"])
        self.assertIn("preamble", self.codes("需要说明的是，预约在七点开始"))

    def test_transition_and_no_mutation(self):
        b = [{"id":"s1","on_slide":["换了纸张，多花了多少钱？","材料台账"]},
             {"id":"s2","on_slide":["多花多少钱？","一箱多花四元"]}]
        orig = deepcopy(b)
        rec = review({"pages": b})
        self.assertEqual(b, orig)
        self.assertEqual(rec["findings"][0]["code"], "questions_across_cut")
        self.assertEqual(rec["findings"][0]["prior"], b[0]["on_slide"][0])
        b[-1]["on_slide"].pop(0)
        self.assertFalse(review(b)["findings"])

    def test_num_and_distance(self):
        self.assertIn("echoed_amount", self.codes("试算节省30元","30 元"))
        self.assertEqual(self.codes("订单130元","30元","余额−30元"), [])
        self.assertIn("scenario_distance", self.codes("30 元", "每张票的优惠", "若符合条件，减免30元"))
        self.assertNotIn("scenario_distance", self.codes("若符合条件，减免30元", "30 元"))

    def test_invalid_input(self):
        for d in ([],["坏"], {"on_slide":"字串"}, [{"on_slide":["  "]}]):
            with self.assertRaises(ValueError):
                review(d)

    def test_identical_layout_needs_a_look_not_a_veto(self):
        docs = spread()
        self.assertEqual(review(docs)["layout"][0]["slides"], ["p0","p1","p2"])
        docs[1]["jee_visual_preflight"]["repeat_for_comparison"] = "对照同一场地"
        self.assertFalse(review(docs)["layout"])
        docs[1]["jee_visual_preflight"].pop("repeat_for_comparison")
        docs[2]["jee_visual_preflight"]["regions"][0]["box"][0] = .1
        self.assertFalse(review(docs)["layout"])

    def test_six_relations_change_direction_without_touching_copy(self):
        for model, phrase in [
            ("comparison","沿比较轴"),("movement","时间贯穿"),("threshold","压线"),
            ("composition","整体及分母"),("distribution","密度轮廓"),("contribution","抵消项")
        ]:
            doc = spread()[2]
            doc["jee_visual_preflight"]["quantitative"] = {
                "model":model,"primary":"原始形态","highlight":"目标组","scale_policy":"等距取样"}
            doc["visual_composition"]["lettering"] = doc["style"]
            request = compile_prompt(doc)
            self.assertIn(phrase, request)
            self.assertIn("等距取样",request)
            self.assertEqual(request.count(doc["style"]),1)
            self.assertEqual(request.count("主画面与动作："),1)
            self.assertTrue(request.rstrip().endswith("\n".join(doc["on_slide"])))

    def test_real_request_only_advises(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            brief = spread()[0]
            brief["on_slide"] = ["场次不代表观众规模","无法判断人均消费"]
            inp, out, rec = [folder/n for n in ("brief.json","prompt.txt","receipt.json")]
            inp.write_text(json.dumps(brief),encoding="utf-8")
            before = inp.read_bytes()
            def call(name, *args):
                cmd = [sys.executable,"-B",str(Path(__file__).with_name(name+".py")),*map(str,args)]
                return json.loads(subprocess.check_output(cmd,encoding="utf-8"))
            call("compile_slide_prompt","--brief",inp,"--out",out,"--request-record",rec)
            review_info = json.loads(rec.read_text(encoding="utf8"))["screen_copy_review"]
            self.assertEqual(review_info, call("review_screen_copy", inp))
            self.assertEqual(review_info["findings"][0]["lines"],[1,2])
            prompt = out.read_text(encoding="utf8")
            self.assertTrue(prompt.rstrip().endswith("\n".join(brief["on_slide"])))
            self.assertNotIn("stacked_qualifications", prompt)
            self.assertEqual(inp.read_bytes(),before)


if __name__ == "__main__":
    unittest.main()
