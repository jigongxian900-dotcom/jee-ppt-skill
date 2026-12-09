
from copy import deepcopy
import unittest
from proposal_workbench import frozen, update, inspect
from test_grill_me_lite import draft, QUESTION

def fixture(questions=None):
    doc = draft()
    def page(role,evidence,stage,turn):
        return {"role":role,"evidence":evidence,"evidence_status":stage,"handoff":turn}
    doc.update(review={"threads":[],"pages":{},"chapters":{},"visual":{},"history":[]})
    doc["outline_review"]={
        "strategy":{"fact":"Electricity -3900","tension":"Loss +1200","choice":"Trial in community group only","decision":"Approve one trial"},
        "queue": deepcopy(questions or []), "decisions":{},
        "chapters":{
            "a-ch":{"question":"Where did savings go?", "claim":"Community net zero","input":"Regional cost records","output":"Community net zero","why_next":"Only this group needs a trial","pages":{"a":page("Prove tension","3900 and 1200, two-week data","verified","Check trial setting")}},
            "b-ch":{"question":"What should we trial?", "claim":"Only community included","input":"Community net zero","output":"Trial and stop rule","why_next":"Final: ask approval","pages":{"b":page("Specify trial","Parallel three versus three","planned","Request approval")}},
        }}
    return doc


class OutlineTests(unittest.TestCase):
    def setUp(self):
        self.doc=fixture([QUESTION])
    def act(self, action, id=None, **extra):
        update(self.doc,{"action":action,"id":id,**extra})
    def view(self):
        return inspect(self.doc, "test")["outline"]
    def confirm(self):
        self.act("outline_confirm", outline_sha256=self.view()["sha256"])

    def test_separate_stage_and_confirmation(self):
        with self.assertRaises(ValueError):
            self.act("outline_decide","decision",answer="yes")
        self.act("lite_confirm_brief")
        self.assertFalse(self.view()["approved"])
        with self.assertRaises(ValueError):
            self.confirm()
        self.act("outline_decide","decision",answer=QUESTION["recommendation"])
        self.assertFalse(self.view()["approved"])
        self.confirm()
        self.assertTrue(self.view()["approved"])
        for name in ("a-ch","b-ch"):
            self.act("confirm_chapter",name)
        self.assertEqual(frozen(self.doc)["snapshot"]["outline_review"]["chapters"][1]["input"],"Community net zero")

    def test_continuity_and_missing_proof_are_visible_and_block_confirmation(self):
        self.doc=fixture()
        self.act("lite_confirm_brief")
        plan=self.doc["outline_review"]["chapters"]
        plan["b-ch"]["input"]="Unrelated branch"
        plan["a-ch"]["pages"]["a"]["evidence_status"]="missing"
        self.assertEqual(len(self.view()["issues"]),2)
        with self.assertRaises(ValueError):
            self.confirm()

    def test_custom_answer_requires_a_real_edit_to_the_outline(self):
        self.act("lite_confirm_brief")
        self.act("outline_decide","decision",answer="Only report, no trial approval")
        self.assertTrue(self.view()["issues"])
        with self.assertRaises(ValueError):
            self.confirm()
        strategy=self.view()["strategy"]
        self.act("outline_edit_strategy",fields={**strategy,"choice":"Request evidence only","decision":"No approval sought"})
        self.assertEqual(self.view()["issues"],[])
        self.confirm()
        self.assertTrue(self.view()["approved"])

    def test_title_change_invalidates_only_outline_approval(self):
        self.doc=fixture()
        self.act("lite_confirm_brief")
        original=self.view()["sha256"]
        self.confirm()
        self.doc["chapters"][0]["pages"][0]["notes"]="Only speaker copy changed"
        self.assertTrue(self.view()["approved"])
        self.doc["chapters"][0]["pages"][0]["title"]="Changed argument heading"
        self.assertFalse(self.view()["approved"])
        self.assertTrue(self.view()["brief_ready"])
        with self.assertRaises(ValueError):
            self.act("outline_confirm",outline_sha256=original)
