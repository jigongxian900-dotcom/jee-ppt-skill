import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from verify_plot_measurements import verify


class PlotMeasurementsTest(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.image = Path(self.directory.name) / "plot.png"
        self.image.write_bytes(b"rendered plot fixture")
        self.mark = {"mark": "left part", "value": 3, "reference_value": 4,
                     "measured": 150, "reference_measured": 200}

    def test_reads_proportion_and_binds_render(self):
        result = verify(self.image, [self.mark])
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["marks"][0]["expected"], 150)
        self.assertEqual(result["render_sha256"], hashlib.sha256(self.image.read_bytes()).hexdigest())

    def test_correct_value_with_distorted_width_fails(self):
        result = verify(self.image, [dict(self.mark, measured=105)])
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["marks"][0]["deviation"], -45)

    def test_inverted_direction_fails_even_within_tolerance(self):
        result = verify(self.image, [dict(self.mark, value=-0.01, measured=0.3)])
        self.assertEqual(result["status"], "fail")

    def test_missing_scale_cannot_be_claimed_as_passing(self):
        with self.assertRaisesRegex(ValueError, "at least one"):
            verify(self.image, [])
        with self.assertRaisesRegex(ValueError, "positive"):
            verify(self.image, [dict(self.mark, reference_measured=0)])

    def test_missing_near_zero_bar_fails_on_both_sides(self):
        for value in (0.1, -0.1):
            mark = dict(self.mark, value=value, reference_value=7,
                        measured=0, reference_measured=112)
            self.assertEqual(verify(self.image, [mark])["status"], "fail")
            mark["measured"] = 2 if value > 0 else -2
            self.assertEqual(verify(self.image, [mark])["status"], "pass")

    def test_zero_never_accepts_a_nonzero_bar(self):
        for measured in (-1, 1):
            mark = dict(self.mark, value=0, measured=measured)
            self.assertEqual(verify(self.image, [mark])["status"], "fail")
        self.assertEqual(verify(self.image, [dict(self.mark, value=0, measured=0)])["status"], "pass")
