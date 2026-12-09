from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import unittest
from production_handoff import contract, verify_anchor, chapter
from compile_slide_prompt import compile_prompt

def brief():
    return dict(style="现场纪实",takeaway="先做通勤装",scene="在柜台观察规格",reading="证据再到建议",
                on_slide=["先做通勤装","通勤试购120笔"],production_handoff=dict(phase="anchor",premise="哪款先做",
                finding="先做通勤装",next_question="如何限量验证",evidence="通勤试购120笔",
                composition="用包装线和页内证据对齐",art_job="在包装接缝保留尺寸参照",
                shot_kind="establish",shot_description="侧面中景"))
class HandoffTests(unittest.TestCase):
    def test_anchor_prompt_uses_exact_evidence(self):
        b=brief()
        self.assertIn("通勤试购120笔",compile_prompt(b).split("【逐字上屏文字】")[0])
        b["on_slide"].pop()
        with self.assertRaisesRegex(ValueError,"separate evidence"):contract(b)
    def test_derived_requires_selected_anchor_and_a_new_camera(self):
        b=brief();v=b["production_handoff"];v["phase"]="derived"
        b["shot"]=v["shot_description"]="柜台俯视"
        with self.assertRaisesRegex(ValueError,"selected anchor"):contract(b)
        d={"master_image":"picked.png","anchor_sha256":"abcdef","anchor_shot":"establish"}
        with self.assertRaisesRegex(ValueError,"camera role"):contract(b,d)
        v["shot_kind"]="overhead"
        self.assertIn("柜台俯视",contract(b,d))
    def test_old_anchor_change_stops_production(self):
        with TemporaryDirectory() as x:
            f=Path(x)/"picked.png"; f.write_bytes(b"original")
            d={"anchor_sha256":sha256(f.read_bytes()).hexdigest()}
            verify_anchor(d,[f]); f.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError,"changed"):verify_anchor(d,[f])
    def test_chapter_advances_and_changes_shot(self):
        a,b=brief(),brief()
        with self.assertRaisesRegex(ValueError,"unrelated"):chapter([a,b])
        b["production_handoff"].update(premise="如何限量验证",shot_kind="detail")
        chapter([a,b])
