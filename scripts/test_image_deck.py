import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from pptx import Presentation

from image_deck import PPTX_NAME, package


class ImageDeckTests(unittest.TestCase):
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
