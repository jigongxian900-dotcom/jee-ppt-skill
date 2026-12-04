import unittest

from project_decisions import recall


def decision(id, text, **options):
    return {"id": id, "text": text, "source": "user-message", "status": "confirmed", **options}


class ProjectDecisionTests(unittest.TestCase):
    def test_old_project_has_no_decisions(self):
        self.assertEqual(recall({}, "review")["decisions"], [])

    def test_late_correction_replaces_old_choice_and_phase_scope(self):
        project = {"decisions": [
            decision("goal-chart", "并列柱", stages=["design", "build"]),
            decision("goal-chart", "套柱", stages=["build", "review", "handoff"]),
            decision("goal-chart", "尝试双轴", status="proposed"),
        ]}
        self.assertEqual(recall(project, "design")["decisions"], [])
        for stage in ("build", "review", "handoff"):
            self.assertEqual(recall(project, stage)["decisions"][0]["text"], "套柱")

    def test_page_exception_respects_scope(self):
        project = {"decisions": [
            decision("emphasis", "品牌红"),
            decision("emphasis", "灰阶", page="P03", stages=["review"]),
        ]}
        self.assertEqual(recall(project, "review", "P03")["decisions"][0]["text"], "灰阶")
        self.assertEqual(recall(project, "review", "P04")["decisions"][0]["text"], "品牌红")
        self.assertEqual(recall(project, "design", "P03")["decisions"][0]["text"], "品牌红")

    def test_page_withdrawal_reverts_to_project_default(self):
        project = {"decisions": [
            decision("logo", "右上"),
            decision("logo", "左下", page="P03"),
            decision("logo", "撤回单页特例", page="P03", status="withdrawn"),
        ]}
        self.assertEqual(recall(project, "review", "P03")["decisions"][0]["text"], "右上")

    def test_project_withdrawal_and_proposal_leave_no_choice(self):
        project = {"decisions": [
            decision("logo", "右上"),
            decision("logo", "撤回", status="withdrawn"),
            decision("logo", "左下", status="proposed"),
        ]}
        self.assertEqual(recall(project, "handoff")["decisions"], [])

    def test_bad_stage_fails_instead_of_hiding_active_decision(self):
        project = {"decisions": [decision("logo", "右上", stages=["disgn"])]}
        with self.assertRaisesRegex(ValueError, "valid stages"):
            recall(project, "design")


if __name__ == "__main__":
    unittest.main()
