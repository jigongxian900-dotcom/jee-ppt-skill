"""Embed local GIF/MP4 assets in the poster slots of an existing Jee PPT build."""

import argparse
import base64
from html import escape
from io import BytesIO
from itertools import count
import json
import math
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree

from lxml.etree import tostring
from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn


STYLE = """<style>
.deck-motion-media img,.deck-motion-media video{display:block;width:100%;height:100%;object-fit:contain}
.deck-motion-background{pointer-events:none}
@media(prefers-reduced-motion:reduce){.deck-motion-gif,.deck-motion-background{display:none!important}}
@media print{.deck-motion-media{display:none!important}}
</style>"""
PAUSE = """<script>
if ('IntersectionObserver' in window) {
  const visible = new IntersectionObserver(items => {
    for (const item of items) {
      const video = item.target;
      if (!item.isIntersecting) video.pause();
      else if (video.hasAttribute('data-ambient') && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
        video.play().catch(()=>{});
      }
    }
  });
  for (const video of document.querySelectorAll('.deck-motion-media video')) visible.observe(video);
}
matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',event=>{
  if(event.matches) document.querySelectorAll('video[data-ambient]').forEach(video=>video.pause());
});
</script>"""


def probe(file):
    if file.suffix.lower() == ".gif":
        with Image.open(file) as image:
            if image.format != "GIF" or image.n_frames < 2:
                raise ValueError(f"Animated GIF required: {file.name}")
            return "gif", image.width, image.height, {"frames": image.n_frames}
    if file.suffix.lower() != ".mp4":
        raise ValueError(f"Expected .gif or .mp4: {file.name}")
    with file.open("rb") as stream:
        if stream.read(8)[4:8] != b"ftyp":
            raise ValueError(f"MP4 container signature missing: {file.name}")
    report = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(file)],
        capture_output=True, check=True, timeout=30, text=True, encoding="utf-8",
    )
    streams = json.loads(report.stdout)["streams"]
    video = next((s for s in streams if s["codec_type"]=="video" and not s.get("disposition",{}).get("attached_pic")),None)
    if not video or video["codec_name"]!="h264" or video.get("pix_fmt")!="yuv420p":
        raise ValueError(f"Encode {file.name} as H.264 yuv420p")
    if any(s["codec_type"]=="audio" and s["codec_name"]!="aac" for s in streams):
        raise ValueError(f"Encode audio in {file.name} as AAC")
    return "mp4", video["width"], video["height"], {"video_codec": "h264", "audio": any(s["codec_type"]=="audio" for s in streams)}


def uri(file, mime):
    return f"data:{mime};base64," + base64.b64encode(file.read_bytes()).decode("ascii")


def insert_html(source, page, name, file, kind, alt, background=False):
    section = re.compile(rf'(<section id="page-{page:02}" class="slide">)(.*?)(</section>)',re.S)
    match = section.search(source)
    if not match:
        raise ValueError(f"HTML page {page} is missing")
    object_id = re.escape(escape(name+"--image",quote=True))
    frame = re.compile(rf'<image\b[^>]*\bdata-object-id="{object_id}"[^>]*>.*?</image>',re.S)
    matches = list(frame.finditer(match[2]))
    if len(matches)!=1:
        raise ValueError(f"Page {page} needs one plain, uncropped poster: {name}")
    poster = matches[0]
    attrs = ElementTree.fromstring(poster[0]).attrib
    bbox = " ".join(f'{field}="{attrs[field]}"' for field in ("x","y","width","height"))
    alt = escape(alt,quote=True)
    if kind=="gif":
        content = f'<img src="{uri(file,"image/gif")}" alt="{alt}"/>'
        css = "deck-motion-media deck-motion-gif"
    else:
        behavior = 'muted loop data-ambient' if background else 'controls'
        content = (f'<video {behavior} playsinline preload="metadata" aria-label="{alt}"'
                   f' poster="{attrs["href"]}" src="{uri(file,"video/mp4")}"></video>')
        css = "deck-motion-media"
    if background:
        css += " deck-motion-background"
    layer = f'<foreignObject class="{css}" {bbox}><div xmlns="http://www.w3.org/1999/xhtml" style="height:100%">{content}</div></foreignObject>'
    offset = match.start(2)+poster.end()
    return source[:offset]+layer+source[offset:]


def start_background_video(slide, shape_id):
    root = slide._element
    timeline = root.get_or_add_childTnLst()
    time_ids = count(max(map(int, root.xpath(".//p:cTn/@id")), default=0) + 1)
    ns = nsdecls("p")

    movie, = root.xpath(
        f".//p:video/p:cMediaNode[p:tgtEl/p:spTgt[@spid='{shape_id}']]"
    )
    movie.set("vol", "0")
    movie.find(qn("p:cTn")).set("repeatCount", "indefinite")

    main = next(
        (node for node in timeline.findall(f"{qn('p:seq')}/{qn('p:cTn')}")
         if node.get("nodeType") == "mainSeq"), None
    )
    if main is None:
        sequence = parse_xml(f"""<p:seq {ns} concurrent="1" nextAc="seek">
          <p:cTn id="{next(time_ids)}" dur="indefinite" nodeType="mainSeq"><p:childTnLst/></p:cTn>
          <p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
          <p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>
        </p:seq>""")
        timeline.insert(0, sequence)
        main = sequence.find(qn("p:cTn"))

    steps = main.find(qn("p:childTnLst"))
    if steps is None:
        steps = parse_xml(f"<p:childTnLst {ns}/>")
        main.append(steps)
    first = steps[0].find(qn("p:cTn")) if len(steps) else None
    on_begin = f"{qn('p:stCondLst')}/{qn('p:cond')}[@evt='onBegin']/{qn('p:tn')}[@val='{main.get('id')}']"
    if first is None or first.find(on_begin) is None:
        step = parse_xml(f"""<p:par {ns}><p:cTn id="{next(time_ids)}" fill="hold">
          <p:stCondLst><p:cond delay="indefinite"/>
            <p:cond evt="onBegin" delay="0"><p:tn val="{main.get('id')}"/></p:cond>
          </p:stCondLst><p:childTnLst/>
        </p:cTn></p:par>""")
        steps.insert(0, step)
        first = step.find(qn("p:cTn"))

    # PowerPoint needs a play command in the slide's entry step, in addition
    # to the video's repeat setting. A click effect does not start on entry.
    play = parse_xml(f"""<p:par {ns}><p:cTn id="{next(time_ids)}" fill="hold">
      <p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
        <p:par><p:cTn id="{next(time_ids)}" presetID="1" presetClass="mediacall"
            presetSubtype="0" fill="hold" nodeType="withEffect">
          <p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
            <p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr>
              <p:cTn id="{next(time_ids)}" dur="1" fill="hold"/>
              <p:tgtEl><p:spTgt spid="{shape_id}"/></p:tgtEl>
            </p:cBhvr></p:cmd>
          </p:childTnLst></p:cTn></p:par>
      </p:childTnLst>
    </p:cTn></p:par>""")
    effects = first.find(qn("p:childTnLst"))
    if effects is None:
        effects = parse_xml(f"<p:childTnLst {ns}/>")
        first.append(effects)
    effects.append(play)


def hide_ambient_controls(deck):
    # This setting applies to the entire file. Keep the existing setting
    # when the deck has foreground or pre-existing media.
    try:
        part = deck.part.part_related_by(RT.PRES_PROPS)
    except KeyError:
        return
    props = parse_xml(part.blob)
    ns = nsdecls("p")
    show = props.find(qn("p:showPr"))
    if show is None:
        show = parse_xml(f"<p:showPr {ns}/>")
        before = next((child for child in props if child.tag in (qn("p:clrMru"), qn("p:extLst"))), None)
        props.insert(props.index(before) if before is not None else len(props), show)
    extensions = show.find(qn("p:extLst"))
    if extensions is None:
        extensions = parse_xml(f"<p:extLst {ns}/>")
        show.append(extensions)
    uri = "{2FDB2607-1784-4EEB-B798-7EB5836EED8A}"
    current = extensions.find(f"{qn('p:ext')}[@uri='{uri}']")
    if current is not None:
        extensions.remove(current)
    extensions.append(parse_xml(f"""<p:ext {ns} uri="{uri}">
      <p14:showMediaCtrls xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" val="0"/>
    </p:ext>"""))
    part._blob = tostring(props, encoding="UTF-8", xml_declaration=True, standalone=True)


def replace_poster(slide, placeholder, file, kind, alt, *, background=False):
    box = tuple(getattr(placeholder,k) for k in ("left","top","width","height"))
    if kind=="gif":
        shape = slide.shapes.add_picture(str(file),*box)
    else:
        if slide._element.xpath("./p:timing") and not slide._element.xpath(
            "./p:timing/p:tnLst/p:par/p:cTn/p:childTnLst"
        ):
            raise ValueError("Use PowerPoint to add video without replacing the existing slide timing")
        shape = slide.shapes.add_movie(str(file),*box,poster_frame_image=BytesIO(placeholder.image.blob),
                                       mime_type="video/mp4")
    new_shape_id = str(shape.shape_id)
    xml = shape._element
    xml.nvPicPr.cNvPr.id = placeholder.shape_id
    xml.nvPicPr.cNvPr.set("descr",alt)
    shape.name = placeholder.name
    for target in slide._element.xpath(".//p:spTgt"):
        if target.get("spid")==new_shape_id:
            target.set("spid",str(placeholder.shape_id))
    old = placeholder._element
    old.addprevious(xml)
    old.getparent().remove(old)
    if background and kind=="mp4":
        start_background_video(slide, shape.shape_id)


def embed(build, manifest, output, *, powerpoint_media=False):
    static = (build/"index.html").read_text(encoding="utf-8")
    if "deck-motion-media" in static:
        raise ValueError("Use the original build with still poster slots")
    original_pptx = (build/"slide-master-samples.pptx").read_bytes()
    deck = Presentation(BytesIO(original_pptx))
    config = json.loads(manifest.read_text(encoding="utf-8-sig"))
    seen, result = set(), []
    for entry in config["media"]:
        name = entry["poster"]
        page = entry.get("page")
        stable_id = entry.get("slide_id")
        if stable_id is not None:
            if not isinstance(stable_id,str) or not stable_id.strip():
                raise ValueError("Invalid stable media slide ID")
            positions = [i for i,s in enumerate(deck.slides,1) if s.name==stable_id]
            if len(positions)!=1:
                raise ValueError(f"Expected one media slide named {stable_id}")
            resolved = positions[0]
            if page is not None and (type(page) is not int or page!=resolved):
                raise ValueError("Media slide ID and page number disagree")
            source = json.loads((build/"source.json").read_text(encoding="utf-8-sig"))
            if [p.get("id") for p in source["pages"]]!=[s.name for s in deck.slides]:
                raise ValueError("Media slide order differs between HTML source and PPTX")
            page = resolved
        alt = entry["alt"]
        if type(page) is not int or not 1<=page<=len(deck.slides) or (page,name) in seen:
            raise ValueError(f"Missing or duplicate destination: {page} {name}")
        seen.add((page,name))
        if not isinstance(alt,str) or not alt.strip():
            raise ValueError(f"Missing accessible description: {name}")
        file = (manifest.parent/entry["file"]).resolve()
        kind,w,h,details = probe(file)
        background = entry.get("role")=="background"
        slide = deck.slides[page-1]
        matches = [shape for shape in slide.shapes if shape.name==name and shape.shape_type==MSO_SHAPE_TYPE.PICTURE]
        if len(matches)!=1:
            raise ValueError(f"Slide {page} needs one editable picture poster: {name}")
        poster = matches[0]
        if not math.isclose(poster.width/poster.height,w/h,rel_tol=.005):
            raise ValueError(f"Media and poster need the same aspect ratio: {name}")
        static = insert_html(static,page,name,file,kind,alt,background)
        embed_native = powerpoint_media
        if embed_native:
            replace_poster(slide,poster,file,kind,alt,background=background)
        receipt = dict(page=page,poster=name,media=file.name,kind=kind,background=background,
                       powerpoint="embedded" if embed_native else "poster",**details)
        if embed_native and background and kind=="mp4":
            receipt["powerpoint_playback"] = "autoplay-loop-muted"
        if stable_id is not None:
            receipt["slide_id"] = stable_id
        result.append(receipt)
    if not result:
        raise ValueError("Media manifest is empty")
    if output.resolve()==build.resolve() or any((output/name).exists() for name in ("index.html","media.pptx")):
        raise ValueError("Choose a fresh media output directory")
    data = BytesIO(original_pptx)
    if powerpoint_media:
        background_videos = sum(item.get("powerpoint_playback") == "autoplay-loop-muted" for item in result)
        media_shapes = sum(shape.shape_type == MSO_SHAPE_TYPE.MEDIA for slide in deck.slides for shape in slide.shapes)
        if background_videos and media_shapes == background_videos:
            hide_ambient_controls(deck)
        data = BytesIO()
        deck.save(data)
    output.mkdir(parents=True,exist_ok=True)
    html = static.replace("<style>",STYLE+"<style>",1).replace("</html>",PAUSE+"</html>",1)
    (output/"index.html").write_text(html,encoding="utf-8")
    (output/"media.pptx").write_bytes(data.getvalue())
    (output/"media.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build",type=Path)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--powerpoint-media",action="store_true",help="Embed GIF and MP4 in PowerPoint, including automatic background loops")
    args = parser.parse_args()
    print(json.dumps(embed(args.build,args.manifest,args.output,powerpoint_media=args.powerpoint_media),ensure_ascii=False))
