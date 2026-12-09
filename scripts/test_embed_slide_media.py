"""Exercise the media export with video, GIF, and existing page timing."""

from io import BytesIO
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from PIL import Image
from pptx import Presentation
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches

from embed_slide_media import embed


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class SlideMediaTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.build = self.root / "build"
        self.build.mkdir()
        frame = Image.new("RGB", (96, 54), "blue")
        still = self.root / "poster.png"
        frame.save(still)
        frame.save(self.root / "spot.gif", save_all=True, duration=120, loop=0,
                   append_images=[Image.new("RGB", frame.size, "orange")])
        self.movie = self.root / "ambient.mp4"
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=96x54:rate=24",
             "-t", "1", "-pix_fmt", "yuv420p", "-c:v", "libx264", str(self.movie)],
            capture_output=True, check=True, timeout=30,
        )

        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        shape_ids = {}
        for name in ("background", "detail", "demonstration"):
            picture = slide.shapes.add_picture(str(still), Inches(0), Inches(0), Inches(8), Inches(4.5))
            picture.name = name
            shape_ids[name] = picture.shape_id
        caption = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(3), Inches(1))
        caption.text = "按步骤检查设备"
        self.caption_id = str(caption.shape_id)
        self.shape_ids = shape_ids

        # Retain a genuine slide-wide click group for the caption.
        timeline = slide._element.get_or_add_childTnLst()
        timeline.append(parse_xml(f"""<p:seq {nsdecls('p')} concurrent="1" nextAc="seek">
          <p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>
            <p:par><p:cTn id="3" fill="hold">
              <p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>
              <p:childTnLst><p:par><p:cTn id="4" nodeType="clickEffect" fill="hold">
                <p:childTnLst><p:set><p:cBhvr>
                  <p:cTn id="5" dur="1"/><p:tgtEl><p:spTgt spid="{self.caption_id}"/></p:tgtEl>
                  <p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>
                </p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set></p:childTnLst>
              </p:cTn></p:par></p:childTnLst>
            </p:cTn></p:par>
          </p:childTnLst></p:cTn>
        </p:seq>"""))

        self.source_pptx = self.build / "slide-master-samples.pptx"
        deck.save(self.source_pptx)
        poster_url = "data:image/png;base64,AA=="
        images = "".join(
            f'<image data-object-id="{name}--image" x="0" y="0" width="960" height="540" href="{poster_url}"></image>'
            for name in shape_ids
        )
        (self.build / "index.html").write_text(
            f'<html><style></style><section id="page-01" class="slide"><svg>{images}</svg></section></html>',
            encoding="utf-8",
        )
        self.manifest = self.root / "media.json"
        self.entries = [
            {"page":1,"poster":"background","file":"ambient.mp4","role":"background","alt":"设备环境"},
            {"page":1,"poster":"detail","file":"spot.gif","alt":"指示灯变化"},
        ]

    def export(self, *, native, foreground=False):
        entries = self.entries.copy()
        if foreground:
            entries.append({"page":1,"poster":"demonstration","file":"ambient.mp4","alt":"操作过程"})
        self.manifest.write_text(json.dumps({"media":entries}), encoding="utf-8")
        output = self.root / "output"
        receipt = embed(self.build, self.manifest, output, powerpoint_media=native)
        return output, receipt

    def test_stable_media_id_preserves_destination_after_inserting_page(self):
        deck = Presentation(self.source_pptx)
        deck.slides[0].name = "diagnosis"
        deck.slides.add_slide(deck.slide_layouts[6]).name = "inserted"
        deck.slides._sldIdLst.insert(0,deck.slides._sldIdLst[-1])
        deck.save(self.source_pptx)
        (self.build/"source.json").write_text(json.dumps({"pages":[{"id":"inserted"},{"id":"diagnosis"}]}),encoding="utf-8")
        h=self.build/"index.html"
        h.write_text(h.read_text().replace('id="page-01"','id="page-02"').replace('<section','<section id="page-01" class="slide"><svg></svg></section><section'),encoding="utf-8")
        for item in self.entries:
            item.pop("page")
            item["slide_id"]="diagnosis"
        out,receipt=self.export(native=True)
        self.assertEqual({(x["page"],x["slide_id"]) for x in receipt},{(2,"diagnosis")})
        self.assertNotIn("deck-motion-media",(out/"index.html").read_text().split('<section id="page-01"')[1].split("</section>")[0])
        self.assertEqual(len(Presentation(out/"media.pptx").slides[0].shapes),0)

    def test_default_preserves_pptx_bytes_and_adds_html_motion(self):
        output, receipt = self.export(native=False)
        self.assertEqual((output / "media.pptx").read_bytes(), self.source_pptx.read_bytes())
        self.assertEqual([item["powerpoint"] for item in receipt], ["poster", "poster"])
        html = (output / "index.html").read_text(encoding="utf-8")
        self.assertIn("muted loop data-ambient", html)
        self.assertIn("data:image/gif", html)

    def test_dynamic_file_preserves_existing_click_and_embeds_both_assets(self):
        output, receipt = self.export(native=True)
        self.assertEqual(receipt[0]["powerpoint_playback"], "autoplay-loop-muted")
        deck = Presentation(output / "media.pptx")
        slide = deck.slides[0]
        self.assertEqual([shape.name for shape in slide.shapes][:2], ["background", "detail"])
        self.assertEqual(slide.shapes[0].shape_id, self.shape_ids["background"])
        self.assertEqual(slide.shapes[-1].text, "按步骤检查设备")

        play, = slide._element.xpath(".//p:cTn[@nodeType='withEffect']//p:cmd")
        self.assertEqual(play.get("cmd"), "playFrom(0.0)")
        target, = slide._element.xpath(".//p:cTn[@nodeType='withEffect']//p:spTgt/@spid")
        self.assertEqual(target, str(self.shape_ids["background"]))
        click_target, = slide._element.xpath(".//p:cTn[@nodeType='clickEffect']//p:spTgt/@spid")
        self.assertEqual(click_target, self.caption_id)
        movie, = slide._element.xpath(".//p:video/p:cMediaNode")
        self.assertEqual(movie.get("vol"), "0")
        self.assertEqual(movie.find(qn("p:cTn")).get("repeatCount"), "indefinite")
        ids = slide._element.xpath(".//p:cTn/@id")
        self.assertEqual(len(ids), len(set(ids)))

        with ZipFile(output / "media.pptx") as package:
            movie_file, = [n for n in package.namelist() if n.startswith("ppt/media/") and n.endswith(".mp4")]
            gif_file, = [n for n in package.namelist() if n.startswith("ppt/media/") and n.endswith(".gif")]
            self.assertEqual(package.read(movie_file), self.movie.read_bytes())
            with Image.open(BytesIO(package.read(gif_file))) as gif:
                self.assertEqual(gif.n_frames, 2)
            self.assertIn(b'showMediaCtrls', package.read("ppt/presProps.xml"))

    def test_foreground_video_keeps_playback_controls(self):
        output, _ = self.export(native=True, foreground=True)
        with ZipFile(output / "media.pptx") as package:
            self.assertNotIn(b'showMediaCtrls', package.read("ppt/presProps.xml"))
        slide = Presentation(output / "media.pptx").slides[0]
        foreground, = slide._element.xpath(
            f".//p:video/p:cMediaNode[p:tgtEl/p:spTgt[@spid='{self.shape_ids['demonstration']}']]"
        )
        self.assertIsNone(foreground.find(qn("p:cTn")).get("repeatCount"))


if __name__ == "__main__":
    unittest.main()
