import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Inches

from composition_guard import audit, digest, freeze, write


class CompositionGuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.pptx = self.root/'base.pptx'
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        shape = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(3), Inches(1))
        shape.text = 'Editable finding'
        group = slide.shapes.add_group_shape()
        group.shapes.add_textbox(Inches(4), Inches(2), Inches(1), Inches(1)).text = 'Group child'
        prs.save(self.pptx)
        self.renders = self.make_render(self.pptx, 'renders')
        freeze(self.pptx, self.renders, self.root/'reference')
        self.contract = self.root/'reference'/'composition.json'

    def make_render(self, pptx, name, color='white'):
        folder = self.root/name
        folder.mkdir()
        Image.new('RGB',(100,60),color).save(folder/'page-1.png')
        write(folder/'render-manifest.json', {'pptx_sha256':digest(pptx),
              'renderer':'synthetic fixture, not Office verification',
              'pages':[{'file':'page-1.png','sha256':digest(folder/'page-1.png')}]})
        return folder

    def run_audit(self,pptx=None,renders=None):
        return audit(self.contract,pptx or self.pptx,renders or self.renders,self.root/'audit')

    def test_identical(self):
        self.assertEqual(self.run_audit()['status'],'pass')

    def test_geometry_drift(self):
        prs=Presentation(self.pptx);prs.slides[0].shapes[0].left += Inches(.4)
        changed=self.root/'changed.pptx';prs.save(changed)
        r=self.run_audit(changed,self.make_render(changed,'changed-render'))
        self.assertIn('object_drift',[f['code'] for f in r['findings']])

    def test_group_child_missing(self):
        prs=Presentation(self.pptx);group=prs.slides[0].shapes[1]
        child=group.shapes[0]._element;child.getparent().remove(child)
        changed=self.root/'changed.pptx';prs.save(changed)
        r=self.run_audit(changed,self.make_render(changed,'changed-render'))
        self.assertIn('object_set',[f['code'] for f in r['findings']])

    def test_stale_render(self):
        prs=Presentation(self.pptx);prs.slides[0].shapes[0].text='Changed'
        changed=self.root/'changed.pptx';prs.save(changed)
        r=self.run_audit(changed)
        self.assertEqual(r['findings'][0]['code'],'invalid_evidence')

    def test_visual_only_drift(self):
        r=self.run_audit(renders=self.make_render(self.pptx,'black','black'))
        self.assertIn('render_drift',[f['code'] for f in r['findings']])

    def test_tampered_reference(self):
        Image.new('RGB',(100,60),'red').save(self.root/'reference'/'reference-1.png')
        self.assertEqual(self.run_audit()['status'],'fail')

    def test_tampered_render(self):
        Image.new('RGB',(100,60),'red').save(self.renders/'page-1.png')
        self.assertEqual(self.run_audit()['status'],'fail')

    def test_refreeze_rejected(self):
        with self.assertRaises(ValueError):
            freeze(self.pptx,self.renders,self.root/'reference')


if __name__=='__main__':
    unittest.main()
