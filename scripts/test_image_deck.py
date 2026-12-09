import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from pptx import Presentation

from image_deck import PPTX_NAME, package


class ImageDeckTests(unittest.TestCase):
    def test_revision_locked_pages_reject_same_size_swapped_originals_and_later_revision(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name, background in [("monthly", "blue"), ("target", "red"), ("target-v2", "green")]:
                Image.new("RGB", (160, 90), background).save(root / f"{name}.png")
            pages = [{"slide_id":"analysis","report_type":"Monthly Operations","period":"2026-09",
                      "title":"Monthly analysis","image":"monthly.png"},
                     {"slide_id":"target","report_type":"Target Model","period":"2027",
                      "title":"Targets","image":"target.png"}]
            lock = {"deck_revision":"first","pages":[
                {**{k:p[k] for k in ("slide_id","report_type","period")},
                 "asset_sha256":sha256((root/p["image"]).read_bytes()).hexdigest()} for p in pages
            ]}
            (root/"rev-first.json").write_text(json.dumps(lock),encoding="utf-8")
            manifest = root/"manifest.json"
            payload = {"deck_revision":"first","revision_lock":"rev-first.json","pages":pages}
            def write():
                manifest.write_text(json.dumps(payload),encoding="utf-8")
            write()
            records = package(manifest, root/"pass",require_revision_lock=True)
            self.assertEqual([p["slide_id"] for p in records],["analysis","target"])
            self.assertEqual(records[1]["sha256"],lock["pages"][1]["asset_sha256"])
            pages[0]["image"],pages[1]["image"]="target.png","monthly.png"
            write()
            with self.assertRaisesRegex(ValueError,"Page 1:.*Monthly Operations / 2026-09"):
                package(manifest, root/"swap",require_revision_lock=True)
            self.assertFalse((root/"swap").exists())
            pages[0]["image"],pages[1]["image"]="monthly.png","target-v2.png"
            write()
            with self.assertRaisesRegex(ValueError,"Page 2:.*Target Model / 2027 in first"):
                package(manifest, root/"latest",require_revision_lock=True)
            self.assertFalse((root/"latest").exists())
            pages[1]["image"]="target.png"
            pages[1]["period"]="2026-09"
            write()
            with self.assertRaisesRegex(ValueError,"Page 2: expected target / Target Model / 2027"):
                package(manifest, root/"wrong-period",require_revision_lock=True)
            del payload["revision_lock"]
            write()
            with self.assertRaisesRegex(ValueError,"independent revision_lock"):
                package(manifest, root/"no-lock",require_revision_lock=True)

    def test_preserves_page_order_png_and_unclipped_geometry(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name, size in [('wide', (160, 90)), ('narrow', (120, 90))]:
                Image.new('RGB', size, '#84252c').save(root / f'{name}.png')
            manifest = root / 'manifest.json'
            manifest.write_text(json.dumps({'pages': [
                {'image': 'wide.png', 'title': 'Wide page', 'notes': 'Fixture note'},
                {'image': 'narrow.png', 'title': 'Narrow page'},
            ]}), encoding='utf-8')
            output = root / 'candidates'
            records = package(manifest, output)
            self.assertEqual([r['title'] for r in records], ['Wide page', 'Narrow page'])
            deck = Presentation(output / PPTX_NAME)
            for page, name, record in zip(deck.slides, ['wide', 'narrow'], records):
                picture = page.shapes[0]
                self.assertEqual(picture.image.blob, (root / f'{name}.png').read_bytes())
                self.assertEqual(picture.image.blob, (output / record['png']).read_bytes())
                self.assertEqual(picture.height, deck.slide_height)
                self.assertFalse(any([picture.crop_left, picture.crop_right, picture.crop_top, picture.crop_bottom]))
            self.assertIn('Fixture note', deck.slides[0].notes_slide.notes_text_frame.text)
            self.assertEqual(deck.slides[0].shapes[0].width, deck.slide_width)
            picture = deck.slides[1].shapes[0]
            self.assertEqual(picture.width / picture.height, 120/90)
            self.assertEqual(picture.left * 2 + picture.width, deck.slide_width)
            with self.assertRaises(FileExistsError):
                package(manifest, output)


if __name__ == '__main__':
    unittest.main()
