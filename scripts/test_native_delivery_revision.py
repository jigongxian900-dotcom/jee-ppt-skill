import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from produce import previous_office_hash, produce


class NativeDeliveryRevisionTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.final = self.root / "office-final.pptx"
        self.generated = b"last generated deck"
        self.digest = hashlib.sha256(self.generated).hexdigest()

    def test_native_rerun_accepts_empty_directory_and_existing_managed_delivery(self):
        self.assertEqual(previous_office_hash(self.root), "absent")
        self.final.write_bytes(self.generated)
        # A legacy project may carry only the Office receipt, or only production.
        for filename, key in (("office-render.json","pptx_sha256"), ("production.json","final_pptx_sha256")):
            with self.subTest(filename=filename):
                receipt = self.root / filename
                receipt.write_text(json.dumps({key:self.digest}),encoding="utf8")
                self.assertEqual(previous_office_hash(self.root), self.digest)
                receipt.unlink()

    def test_changed_or_untracked_deck_stays_untouched_on_reexport(self):
        self.final.write_bytes(b"manual working file")
        manifest = self.root / "production.json"
        for contents in ({}, {"final_pptx_sha256":self.digest}):
            with self.subTest(contents=contents):
                manifest.write_text(json.dumps(contents),encoding="utf8")
                prior = manifest.read_bytes()
                with self.assertRaises(FileExistsError):
                    produce(self.root/"source.json",self.root,render_office=True)
                self.assertEqual(manifest.read_bytes(),prior)
                self.assertEqual(self.final.read_bytes(),b"manual working file")
                self.assertFalse((self.root/"visual-delivery.json").exists())
