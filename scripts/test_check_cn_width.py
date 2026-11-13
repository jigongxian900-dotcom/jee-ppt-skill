import tempfile
import unittest
from pathlib import Path

from check_cn_width import scan_source
from text_width import display_width


class CJKWidthGuardTests(unittest.TestCase):
    def test_flags_len_text_lower_bound(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.py"
            path.write_text("if len(reason) < MIN_REASON_WIDTH:\n    pass\n", encoding="utf-8")
            findings = scan_source(path)
            self.assertEqual(len(findings), 1)
            self.assertEqual(findings[0]["code"], "codepoint_length_lower_bound")

    def test_does_not_flag_collection_length(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "good.py"
            path.write_text("if len(items) < 2:\n    pass\n", encoding="utf-8")
            self.assertEqual(scan_source(path), [])

    def test_display_width_is_cjk_aware(self):
        self.assertGreater(display_width("中文理由"), len("中文理由"))


if __name__ == "__main__":
    unittest.main()
