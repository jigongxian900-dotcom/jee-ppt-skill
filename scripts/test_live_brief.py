"""Exercise the compiled first draft, separate plate and signed-off request."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from compile_slide_prompt import compile_prompt, compile_backdrop
from oil_brief_profile import POLICY, TITLES, inspect_report, verify_record
from test_jee_visual_preflight import fake
from test_oil_brief_profile import STYLE, page


def live(formal=True, derived=False):
    brief = page("derived" if derived else "anchor", "live")
    preflight, _ = fake()
    brief.update(preflight)
    brief.update(visual_route="whole_slide_v1", visual_prompt_profile=POLICY,
                 visual_composition=dict(focal_point="检验台", alignment="沿桌沿",
                                         layers="深色台面衬亮色样件", lettering="灰色等宽数字"),
                 editable_layout=dict(backdrop="窗下抽屉与木台", quiet_area="边缘的浅色木纹",
                                      editable_content="去掉折线、标题与检测读数"))
    if derived:
        brief.pop("style")
        brief["oil_brief"]["slide_id"] = "P2"
        brief["production_handoff"].update(premise="怎样验证", next_question="试行多久",
                                            shot_kind="overhead", shot_description="从上方平视工位")
        brief.update(shot="从上方平视工位", reference_roles=["检验原表的点位"],
                     reference_files=["points.png"])
    if not formal:
        for field in ("oil_brief", "production_handoff", "visual_prompt_profile"):
            brief.pop(field)
    return brief


def decision():
    brief = page()
    brief["visual_prompt_profile"] = POLICY
    brief["on_slide"].append("先查甲组")
    brief["report_plan"] = dict(
        role="decision", action="先查甲组", visual_role="none", encoding="direct_text",
        evidence=[dict(id="counts", copy="本期共 84 笔", job="核实样本")])
    observation = dict(evidence={"counts": "底部"}, encoding="direct_text",
                       visual_role="none", action_anchor="正中", reading_observation="先看试点范围")
    return brief, {"report_content_review": observation}


class LiveBrief(unittest.TestCase):
    def test_first_request_keeps_real_copy_and_scale_and_separates_cleanup(self):
        for formal in (False, True):
            with self.subTest(formal=formal):
                brief = live(formal)
                draft = compile_prompt(brief)
                plate = compile_backdrop(brief)
                titles = re.findall(r"^【([^】]+)】$", draft, re.M)
                self.assertCountEqual(titles, TITLES)
                if formal:
                    self.assertEqual(titles, list(TITLES))
                    self.assertIn(brief["oil_brief"]["audience"], draft)
                    self.assertIn(brief["oil_brief"]["proof_relation"], draft)
                else:
                    self.assertTrue(draft.rstrip().endswith("\n".join(brief["on_slide"])))
                self.assertIn("\n".join(brief["on_slide"]), draft)
                self.assertIn(brief["jee_visual_preflight"]["quantitative"]["scale_policy"], draft)
                self.assertNotIn(brief["editable_layout"]["editable_content"], draft)
                for value in brief["editable_layout"].values():
                    self.assertIn(value, plate)
                self.assertNotIn(brief["on_slide"][1], plate)

    def test_real_derived_request_keeps_the_mother_first_and_verifies(self):
        brief = live(derived=True)
        with tempfile.TemporaryDirectory() as folder:
            d = Path(folder)
            hashes = []
            for name in ("master.png", "points.png", "selected.png"):
                data = name.encode()
                (d / name).write_bytes(data)
                hashes.append(hashlib.sha256(data).hexdigest())
            h = hashes[0]
            style = dict(style="工位观察", master_image="master.png", anchor_sha256=h,
                         anchor_shot="establish", anchor_slide_id="P1", style_dna=STYLE)
            for path, content in [("a.json", live()), ("b.json", brief), ("style.json", style)]:
                (d / path).write_text(json.dumps(content), encoding="utf-8")

            def run(*options):
                cmd = [sys.executable, "-B", str(Path(__file__).with_name("compile_slide_prompt.py").resolve()),
                       "--brief", "b.json", "--out", "out.txt", "--request-record", "rec.json", *options]
                result = subprocess.run(cmd, capture_output=True, cwd=d)
                self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
                return ((d / "out.txt").read_text("utf-8"), json.loads((d / "rec.json").read_text("utf-8")))

            prompt, rec = run("--deck-style", "style.json", "--sequence", "a.json", "b.json")
            self.assertEqual([a["sha256"] for a in rec["attachments"]], hashes[:2])
            self.assertLess(prompt.index("图 1。"), prompt.index("检验原表的点位"))
            plate, clean = run("--backdrop-from", "selected.png")
            self.assertEqual([a["sha256"] for a in clean["attachments"]], hashes[2:])
            self.assertNotIn("检验原表的点位", plate)
            approved = dict(image_sha256=h, by="reviewer", record_id="record",
                            content_sha256="content", design_version="v1")
            anchor = dict(slide_id="P1", content_sha256="content", design_version="v1",
                          selected_visual=dict(sha256=h, approved=approved))
            current = dict(slide_id="P2", selected_visual=dict(
                generation=dict(submitted_reference_sha256=hashes[:2])))

            def verify(text):
                verify_record(rec, text, brief, current, {"P1": anchor},
                              required=POLICY, deck_style=style, owner="reviewer")

            verify(prompt)
            for item in (brief["on_slide"][1], STYLE["accent"],
                         brief["jee_visual_preflight"]["quantitative"]["scale_policy"]):
                with self.subTest(item=item), self.assertRaises(ValueError):
                    verify(prompt.replace(item, "删改"))
            current["selected_visual"]["generation"]["submitted_reference_sha256"].reverse()
            with self.assertRaises(ValueError):
                verify(prompt)

    def test_decision_without_limit_still_requires_an_action(self):
        b, review = decision()
        compiled = compile_prompt(b)
        self.assertIn("先查甲组", compiled)
        self.assertNotIn("实际条件随动作排出", compiled)
        inspect_report(b, review)
        del review["report_content_review"]["action_anchor"]
        with self.assertRaises(ValueError):
            inspect_report(b, review)
        del b["report_plan"]["action"]
        with self.assertRaises(ValueError):
            compile_prompt(b)

    def test_mandatory_or_supplied_limit_survives_draft_and_inspection(self):
        for required in (False, True):
            with self.subTest(required=required):
                b, report = decision()
                plan = b["report_plan"]
                if required:
                    plan["boundary_required"] = True
                    with self.assertRaises(ValueError):
                        compile_prompt(b)
                plan["boundary"] = "只查首批"
                with self.assertRaises(ValueError):
                    compile_prompt(b)
                b["on_slide"].append(plan["boundary"])
                self.assertIn("只查首批", compile_prompt(b))
                with self.assertRaises(ValueError):
                    inspect_report(b, report)
                report["report_content_review"]["boundary_anchor"] = "行动右侧"
                inspect_report(b, report)


if __name__ == "__main__":
    unittest.main()
