import tempfile
import unittest
from pathlib import Path

from PIL import Image

from verify_image_patch import verify


class PatchScopeTests(unittest.TestCase):
    def test_detects_color_changes_and_alpha_changes_outside_the_region(self):
        with tempfile.TemporaryDirectory() as folder:
            before = Path(folder) / "before.png"
            after = Path(folder) / "after.png"
            original = Image.new("RGBA", (80, 60), "#24382D")
            original.save(before)
            revised = original.copy()
            region = [10, 12, 34, 25]
            revised.putpixel((43, 36), (160, 0, 0, 255))
            revised.save(after)
            report = verify(before, after, region)
            self.assertEqual(report["status"], "pass")
            self.assertEqual(report["changed_box"], (43, 36, 44, 37))
            revised.putpixel((44, 36), (*original.getpixel((44, 36))[:3], 254))
            revised.save(after)
            report = verify(before, after, region)
            self.assertEqual(report["status"], "fail")
            self.assertIn("outside", report["reason"])

    def test_rejects_noop_or_canvas_changes_and_out_of_bounds_region(self):
        with tempfile.TemporaryDirectory() as folder:
            before = Path(folder) / "before.png"
            after = Path(folder) / "after.png"
            Image.new("RGB", (80, 60)).save(before)
            Image.new("RGBA", (80, 60), (0, 0, 0, 255)).save(after)
            self.assertEqual(verify(before, after, [0, 0, 80, 60])["reason"], "No pixels changed")
            with self.assertRaisesRegex(ValueError, "outside"):
                verify(before, after, [0, 0, 81, 60])
            Image.new("RGB", (79, 60)).save(after)
            with self.assertRaisesRegex(ValueError, "canvas size"):
                verify(before, after, [0, 0, 70, 60])


if __name__ == "__main__":
    unittest.main()
