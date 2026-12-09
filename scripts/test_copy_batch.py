from copy import deepcopy
import unittest

from proposal_workbench import copy_batch, frozen, inspect, page_version, update
from workbench_media import screen_version


def page(pid):
    return {"id":pid,"title":"页 "+pid,"body":"数字 "+pid,"notes":"讲稿 "+pid}


class CopyBatchTests(unittest.TestCase):
    def setUp(self):
        self.doc={"project_id":"case","owner":"Owner","title":"两章测试","chapters":[
            {"id":"c1","title":"回顾","pages":[page("A"),page("B")]},
            {"id":"c2","title":"行动","pages":[page("C")]}],
            "review":{"threads":[],"pages":{},"chapters":{},"history":[],"visual":{}}}
        self.p0=self.doc["chapters"][0]["pages"][0]
        self.p1=self.doc["chapters"][0]["pages"][1]

    def confirm(self, batch):
        update(self.doc,{"action":"confirm_copy_batch","copy_batch_sha256":batch["sha256"]})

    def test_one_action_confirms_multiple_chapters_without_replacing_confirmed_pages(self):
        update(self.doc,{"action":"confirm_page","id":"A"})
        prior=deepcopy(self.doc["review"]["pages"]["A"])
        batch=copy_batch(self.doc)
        self.assertEqual([p["id"] for p in batch["pending"]],["B","C"])
        self.assertTrue(batch["ready"])
        self.confirm(batch)
        self.assertEqual(self.doc["review"]["pages"]["A"],prior)
        self.assertEqual(self.doc["review"]["visual"],{})
        self.assertTrue(all(x["status"]=="confirmed" for x in inspect(self.doc,"")["chapters"].values()))
        self.assertTrue(frozen(self.doc)["content"]["approved"])
        with self.assertRaises(ValueError):
            self.confirm(batch)

    def test_reordered_or_changed_content_cannot_use_old_confirmation(self):
        stale=copy_batch(self.doc)
        self.doc["chapters"][0]["pages"].reverse()
        with self.assertRaises(ValueError):
            self.confirm(stale)
        stale=copy_batch(self.doc)
        self.p1["body"]="重新算的指标"
        with self.assertRaises(ValueError):
            self.confirm(stale)
        self.assertEqual(self.doc["review"]["pages"],{})

    def test_unresolved_comment_blocks_whole_batch_preventing_partial_approval(self):
        batch=copy_batch(self.doc)
        update(self.doc,{"action":"note","id":"B","field":"body","start":0,"end":0,"quote":"","text":"缺分母"})
        self.assertEqual(copy_batch(self.doc)["blocked"],["B"])
        for request in (batch,copy_batch(self.doc)):
            with self.assertRaises(ValueError):
                self.confirm(request)
        self.assertEqual(self.doc["review"]["pages"],{})

    def test_notes_change_does_not_confirm_or_invalidate_identical_visual(self):
        update(self.doc,{"action":"confirm_chapter","id":"c1"})
        baseline=deepcopy(self.doc["review"]["pages"]["A"])
        preview={"A":{"sha256":"a"*64,"screen_sha256":screen_version(self.p0)}}
        update(self.doc,{"action":"confirm_visual","id":"A","render_sha256":"a"*64},preview)
        self.p0["notes"]="只改讲稿"
        self.assertNotEqual(page_version(self.p0),baseline["sha256"])
        self.assertEqual(inspect(self.doc,"",preview)["visual"]["A"]["status"],"confirmed")
        self.confirm(copy_batch(self.doc))
        self.assertNotEqual(self.doc["review"]["pages"]["A"]["record_id"],baseline["record_id"])
        self.assertEqual(inspect(self.doc,"",preview)["visual"]["A"]["status"],"confirmed")

    def test_unchanged_chapter_click_keeps_receipts_stable(self):
        act={"action":"confirm_chapter","id":"c1"}
        update(self.doc,act)
        before=deepcopy(self.doc["review"])
        update(self.doc,act)
        self.assertEqual(self.doc["review"],before)

