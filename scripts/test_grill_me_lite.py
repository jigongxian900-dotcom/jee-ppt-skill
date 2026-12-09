
from copy import deepcopy
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from grill_me_lite import action, gate, view
from proposal_workbench import SCHEMA

QUESTION = {
    "id": "decision", "facts": "One note says notify; another says request a seat.",
    "question": "Notify management or request one temporary seat?",
    "recommendation": "Request one temporary seat", "reason": "Requires approval.",
    "impact": "Changes the final call to action.",
}


def draft(questions=None):
    return {
        "schema": SCHEMA, "project_id": "short-intake", "title": "Coverage handoff",
        "owner": "Test reviewer",
        "grill_me_lite": {"scope": "A and B", "queue": list(questions or []), "decisions": {}},
        "chapters": [
            {"id": "a-ch", "title": "A", "pages": [
                {"id": "a", "title": "Review A", "body": "Only A actions", "notes": "Original note A"}]},
            {"id": "b-ch", "title": "B", "pages": [
                {"id": "b", "title": "Review B", "body": "Separate B actions", "notes": "Original note B"}]},
        ],
    }


class LiteTests(unittest.TestCase):
    def test_complete_input_asks_zero_and_requires_one_brief_confirmation(self):
        doc = draft()
        self.assertIsNone(view(doc)["next"])
        self.assertEqual(view(doc)["total"], 0)
        with self.assertRaises(ValueError):
            gate(doc)
        action(doc, {"action": "lite_confirm_brief"}, "t1")
        action(doc, {"action": "lite_confirm_brief"}, "t2")
        self.assertEqual(doc["grill_me_lite"]["brief_confirmation"]["at"], "t1")
        doc["chapters"][0]["pages"][0]["notes"] = "Revised ordinary notes"
        self.assertTrue(gate(doc)["brief_confirmed"])

    def test_one_material_conflict_and_no_inherited_approval_for_new_wording(self):
        doc = draft([deepcopy(QUESTION)])
        self.assertEqual(view(doc)["total"], 1)
        with self.assertRaises(ValueError):
            action(doc, {"action": "lite_confirm_brief"}, "t1")
        with self.assertRaises(ValueError):
            action(doc, {"action": "lite_decide", "id": "future", "answer": "yes"}, "t1")
        action(doc, {"action": "lite_decide", "id": "decision", "answer": QUESTION["recommendation"]}, "t1")
        self.assertIsNone(view(doc)["next"])
        self.assertFalse(view(doc)["brief_confirmed"])
        action(doc, {"action": "lite_confirm_brief"}, "t2")
        doc["grill_me_lite"]["queue"][0]["question"] = "Request two seats or notify?"
        self.assertFalse(view(doc)["brief_confirmed"])
        self.assertEqual(view(doc)["decisions"], [])
        action(doc, {"action": "lite_decide", "id": "decision", "answer": "Notify only"}, "t3")
        self.assertIsNone(view(doc)["decisions"][0]["reason"])
        doc["grill_me_lite"]["queue"].clear()
        self.assertIsNone(view(doc)["next"])
        self.assertEqual(view(doc)["decisions"], [])

    def test_live_scope_change_rejects_a_stale_confirmation_without_dropping_surviving_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "manuscript.json"
            doc = draft()
            file.write_text(json.dumps(doc), encoding="utf-8")
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                port = s.getsockname()[1]
            process = subprocess.Popen(
                [sys.executable, str(Path(__file__).with_name("proposal_workbench.py")), str(file),
                 "--port", str(port)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            self.addCleanup(process.stdout.close)
            try:
                url = "http://127.0.0.1:" + str(port)
                for _ in range(40):
                    try:
                        with urlopen(url + "/", timeout=1) as response:
                            html = response.read().decode("utf-8")
                        break
                    except OSError:
                        time.sleep(.05)
                else:
                    self.fail("Loopback workbench did not start")
                import re
                token = re.search(r"""const token\s*=\s*["\']([A-Za-z0-9_-]+)""", html)
                self.assertIsNotNone(token)
                def get(path):
                    with urlopen(url + path, timeout=2) as response:
                        return response.read()
                def current():
                    return json.loads(get("/state"))
                def post(state, **command):
                    req = Request(url + "/action", json.dumps({"revision": state["revision"], **command}).encode(),
                                  {"Content-Type":"application/json", "X-Workbench-Token":token.group(1)})
                    with urlopen(req, timeout=2) as response:
                        return json.load(response)
                a = post(current(), action="confirm_chapter", id="a-ch")
                old = post(a, action="lite_confirm_brief", id=None)
                doc = old["document"]
                doc["grill_me_lite"]["scope"] = "A only"
                doc["chapters"].pop()
                temp = file.with_suffix(".new")
                temp.write_text(json.dumps(doc), encoding="utf-8")
                temp.replace(file)
                with self.assertRaises(HTTPError) as rejected:
                    post(old, action="lite_confirm_brief", id=None)
                self.assertEqual(rejected.exception.code, 409)
                with self.assertRaises(HTTPError) as blocked:
                    get("/freeze")
                self.assertEqual(blocked.exception.code, 409)
                fresh = current()
                self.assertFalse(fresh["lite"]["brief_confirmed"])
                self.assertEqual(fresh["chapters"]["a-ch"]["status"], "confirmed")
                self.assertEqual([p["title"] for c in fresh["document"]["chapters"] for p in c["pages"]], ["Review A"])
                self.assertNotIn(b"Separate B actions", get("/notes"))
                post(fresh, action="lite_confirm_brief", id=None)
                self.assertEqual([p["slide_id"] for p in json.loads(get("/freeze"))["pages"]], ["a"])
            finally:
                process.terminate()
                process.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
