import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from verify_reference_reconstruction import check, criterion_sha, make_region_previews, sha


class ReferenceReconstructionTests(unittest.TestCase):
    def test_crops_same_canvas_region_from_three_actual_images(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            files = {}
            for role, size, ink in (("reference", (200, 100), "red"),
                                    ("html", (320, 160), "blue"),
                                    ("office", (200, 100), "green")):
                image = Image.new("RGB", size, "white")
                w, h = size
                image.paste(ink, (w//4, h//4, 3*w//4, 3*h//4))
                path = root / f"{role}.png"
                image.save(path)
                files[role] = {"path": path.name, "sha256": sha(path)}
            rule = {"id": "focus", "region": "Center object", "expect": "Same center position",
                    "return_if": "Main object shifts", "crop_fraction": [0.25, 0.25, 0.5, 0.5]}
            manifest = root / "review.json"
            manifest.write_text(json.dumps({"schema": "slide-master/reference-fidelity-v1",
                                            "pages": [{"id": "P1", "files": files, "criteria": [rule]}]}), encoding="utf-8")
            self.assertEqual(check(manifest)[0], 3)
            [preview] = make_region_previews(manifest, root / "previews")
            with Image.open(preview["file"]) as triptych:
                self.assertEqual(triptych.size, (504, 106))
                self.assertEqual(triptych.getpixel((65, 50)), (255, 0, 0))
                self.assertEqual(triptych.getpixel((227, 50)), (0, 0, 255))
                self.assertEqual(triptych.getpixel((389, 50)), (0, 128, 0))
            changed = {**rule, "crop_fraction": [0, 0, 0.5, 0.5]}
            self.assertNotEqual(criterion_sha(changed), criterion_sha(rule))
            Image.new("RGB", (200, 100), "black").save(root / "office.png")
            with self.assertRaisesRegex(ValueError, "stale or invalid office"):
                make_region_previews(manifest, root / "stale")


if __name__ == "__main__":
    unittest.main()
