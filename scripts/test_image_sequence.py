"""Exercise the real prompt compiler with a dense page and a non-opening mother."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from compile_slide_prompt import compile_prompt
from test_oil_brief_profile import STYLE, derived, page


def spread():
    result = []
    for idx, (claim, shot, role) in enumerate([
        ("新展需限流", "展厅全景", "title"), ("午后等待较长", "票面特写", "table"),
        ("团体预约需单列", "入口侧拍", "chart"), ("开馆后每周复核", "检票俯拍", "action")
    ]):
        result.append(dict(
            visual_route="whole_slide_v1", id="p" + str(idx), style="网印纸，藏蓝主墨",
            takeaway=claim, reading="按文案顺序", scene=shot, on_slide=[claim, "模拟展览数据"],
            visual_composition=dict(focal_point=claim, alignment="随票面纵向展开", layers=shot, lettering="宋体"),
            jee_visual_preflight=dict(scene_mode="full_scene", evidence_job="按时段核查", reading_order="先证据后结论",
                handoff_type="visual_first", camera=shot, natural_seam="纸背折痕", action_object="撕下票根",
                regions=[dict(id="main", role=role, box=[.05, .08, .8, .7])])))
    result[1]["on_slide"] += ["时段 等待分钟 样本", "上午 8 130", "下午 17 156"]
    return result


class SequenceTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def write(self, name, doc):
        path = self.root / name
        path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        return path

    def run_compiler(self, docs, *flags, status=0):
        files = [self.write(f"p{i}.json", d) for i, d in enumerate(docs)]
        record, prompt = self.root / "receipt.json", self.root / "request.txt"
        cmd = [sys.executable, "-B", str(Path(__file__).with_name("compile_slide_prompt.py")),
               "--brief", str(files[1]), "--out", str(prompt), "--request-record", str(record),
               "--sequence", *map(str, files), *map(str, flags)]
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, status, result.stderr)
        if status:
            return result.stderr
        receipt = json.loads(record.read_text(encoding="utf-8"))
        self.assertEqual(receipt["sequence_sha256"], [sha256(f.read_bytes()).hexdigest() for f in files])
        return prompt.read_text(encoding="utf-8"), receipt

    def test_story_carries_the_decisive_relation_without_inventing_a_chart(self):
        docs = spread()
        docs[0]["jee_visual_preflight"]["evidence_job"] = "同一入口有两种检票结果"
        rendered = [compile_prompt(p, sequence=docs) for p in docs]
        self.assertIn("同一入口有两种检票结果", rendered[0])
        self.assertNotIn("逐字稿与数据图形", rendered[0])
        self.assertNotIn("已核准的图稿", rendered[0])
        self.assertIn("对应项沿同一方向排齐", rendered[1])
        self.assertIn("已核准的图稿", rendered[2])
        for text, data in zip(rendered, docs):
            self.assertTrue(text.rstrip().endswith("\n".join(data["on_slide"])))
        self.assertNotIn("两种检票结果", rendered[0].split("【逐字上屏文字】")[-1])

    def test_composition_change_preserves_evidence(self):
        docs = spread()
        first = deepcopy(docs[1])
        first["jee_visual_preflight"]["camera"] = "检票口侧后景"
        path = self.write("first.json", first)
        prompt, receipt = self.run_compiler(docs, "--alternative-to", path)
        self.assertEqual(receipt["alternative_to_sha256"], sha256(path.read_bytes()).hexdigest())
        self.assertIn("从「展厅全景」转到「票面特写」", prompt)
        self.assertIn("小数点或末位对齐", prompt)
        self.assertTrue(prompt.rstrip().endswith("\n".join(docs[1]["on_slide"])))
        first["on_slide"].pop()
        self.assertIn("identical content", self.run_compiler(
            docs, "--alternative-to", self.write("changed.json", first), status=2))
        color = dict(docs[1], style="绿墨")
        with self.assertRaisesRegex(ValueError, "Color-only"):
            compile_prompt(color, alternative_to=docs[1])

    def test_repeated_shot_needs_a_reason_and_identity_must_hold(self):
        docs = spread()
        docs[1] = dict(deepcopy(docs[0]), id="second", takeaway="下午另测")
        with self.assertRaisesRegex(ValueError, "repeat a composition"):
            compile_prompt(docs[1], sequence=docs)
        docs[1]["jee_visual_preflight"]["repeat_for_comparison"] = "同尺度核对前后变化"
        self.assertIn("同尺度核对前后变化", compile_prompt(docs[1], sequence=docs))
        docs[2]["style"] = "夜景反白"
        with self.assertRaisesRegex(ValueError, "series_identity"):
            compile_prompt(docs[1], sequence=docs)
        for d in docs:
            d["jee_visual_preflight"]["series_identity"] = "保持剧院票根、同一孔位与字阶"
        self.assertIn("保持剧院票根", compile_prompt(docs[1], sequence=docs))

    def test_nonopening_anchor_keeps_chapter_order(self):
        opening = derived()
        opening["oil_brief"]["slide_id"] = "intro"
        opening["production_handoff"].update(premise="验证有何必要", next_question="先做哪条线",
                                              shot_kind="action")
        second = derived()
        second["production_handoff"].update(premise="先做哪条线", next_question="如何确定规模")
        anchor = page()
        anchor["production_handoff"]["premise"] = "如何确定规模"
        data = b"selected visual fixture"
        (self.root / "mother.png").write_bytes(data)
        plan = dict(style="现场纪实", style_dna=STYLE, master_image="mother.png",
                    anchor_sha256=sha256(data).hexdigest(), anchor_shot="establish", anchor_slide_id="P1")
        _, rec = self.run_compiler([opening, second, anchor], "--deck-style", self.write("style.json", plan))
        self.assertEqual(rec["visual_prompt"]["anchor_slide_id"], "P1")


if __name__ == "__main__":
    unittest.main()
