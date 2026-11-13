import base64
import json
import tempfile
import unittest
from pathlib import Path

from blind_read_probe import prepare


PNG_1X1 = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+j7k8AAAAASUVORK5CYII="
)


class BlindReadProbeTests(unittest.TestCase):
    def test_prepare_anonymizes_and_keeps_key_separate(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            a = root / "sensitive-author-a.png"
            b = root / "sensitive-author-b.png"
            a.write_bytes(PNG_1X1)
            b.write_bytes(PNG_1X1)
            manifest = {
                "task_brief": "Compare the clarity of these two pages.",
                "items": [
                    {"candidate_id": "slide-master", "image": str(a)},
                    {"candidate_id": "competitor-x", "image": str(b)}
                ]
            }
            out = root / "blind"
            result = prepare(manifest, out, 17)
            self.assertEqual(result["status"], "pass")
            public = out / "review"
            self.assertTrue((public / "candidate-A.png").exists())
            self.assertTrue((public / "candidate-B.png").exists())
            self.assertFalse((public / "blind-key.json").exists())
            self.assertNotIn("slide-master", (public / "reviewer-instructions.md").read_text())
            key = json.loads((out / "private" / "blind-key.json").read_text())
            self.assertEqual(len(key["mapping"]), 2)

    def test_refuses_existing_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            image = root / "one.png"
            image.write_bytes(PNG_1X1)
            out = root / "blind"
            out.mkdir()
            manifest = {"items": [
                {"candidate_id": "a", "image": str(image)},
                {"candidate_id": "b", "image": str(image)}
            ]}
            with self.assertRaises(FileExistsError):
                prepare(manifest, out, 1)


if __name__ == "__main__":
    unittest.main()
