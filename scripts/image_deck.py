"""Package complete generated PNG slides without changing their pixels."""
import argparse
import hashlib
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re
from shutil import copytree
from tempfile import TemporaryDirectory

from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

from engine import image_op, resolve_image_paths
from native_pptx import I, build


PPTX_NAME = '整页生图候选.pptx'


def revision_slots(source, manifest, required):
    revision=source.get("deck_revision")
    lock=source.get("revision_lock")
    if revision is None and lock is None and not required:
        return None
    if not isinstance(revision,str) or not revision.strip() or not isinstance(lock,str) or not lock:
        raise ValueError("Selected version requires a deck_revision and an independent revision_lock")
    lock_path = manifest.resolve().parent / lock
    if lock_path.resolve().parent != manifest.resolve().parent or lock_path.resolve()==manifest.resolve():
        raise ValueError("Keep the selected revision lock next to the manifest, in a separate file")
    seal=json.loads(lock_path.read_text(encoding="utf-8-sig"))
    if not isinstance(seal,dict) or seal.get("deck_revision") != revision:
        raise ValueError("Revision lock does not match the selected deck version")
    rows = seal.get("pages")
    if not isinstance(rows,list) or len(rows)!=len(source["pages"]):
        raise ValueError("Selected revision has different page coverage")
    ids=set()
    for i,(slot,page) in enumerate(zip(rows,source["pages"],strict=True),1):
        tags = ("slide_id","report_type","period")
        if not isinstance(slot,dict) or not all(isinstance(slot.get(k),str) and slot[k].strip() for k in tags):
            raise ValueError(f"Page {i}: invalid locked slide identity, report type, or period")
        if not isinstance(slot.get("asset_sha256"),str) or not re.fullmatch(r"[a-fA-F0-9]{64}",slot["asset_sha256"]):
            raise ValueError(f"Page {i}: invalid selected asset SHA-256")
        if slot["slide_id"] in ids or any(page.get(k)!=slot[k] for k in tags):
            raise ValueError(f"Page {i}: expected {slot['slide_id']} / {slot['report_type']} / {slot['period']}")
        ids.add(slot["slide_id"])
    return {"deck_revision":revision,"pages":rows}


def load_pages(manifest, require_revision_lock=False):
    source = json.loads(manifest.read_text(encoding='utf-8-sig'))
    pages = source['pages']
    if not pages:
        raise ValueError('Add at least one generated page.')
    selected = revision_slots(source, manifest, require_revision_lock)
    size = source.get('size', [1600, 900])
    if (not isinstance(size, list) or len(size) != 2
            or any(type(n) is not int or n <= 0 for n in size)):
        raise ValueError('size must contain a positive integer width and height.')
    w, h = size
    deck = {'size': size, 'pages': []}
    for number, page in enumerate(pages, 1):
        title = page['title']
        note = page.get('notes', '')
        if not isinstance(title, str) or not title.strip() or not isinstance(note, str):
            raise ValueError(f'Page {number} needs a title and optional text notes.')
        deck['pages'].append({
            'id': f'page-{number:02}',
            'title': title,
            'notes': '整页生图候选。文字和图表随整张图片替换。' + ('\n' + note if note else ''),
            'components': [{
                'id': 'image', 'type': 'image', 'path': page['image'],
                'fit': 'contain', 'x': 0, 'y': 0, 'w': w, 'h': h,
            }],
        })
    if selected:
        deck["revision_selection"] = selected
    return source.get('title', '整页生图候选'), resolve_image_paths(deck, manifest.resolve().parent)


def preview(title, pages):
    label = escape(title)
    blocks = []
    for page in pages:
        caption = escape(page['title'])
        name = escape(page['png'], quote=True)
        note = escape(page['notes'].partition('\n')[2])
        blocks.append(f'<figure><button type="button" aria-label="放大 {caption}">'
                      f'<img src="{name}" alt="{caption}"></button>'
                      f'<figcaption><strong>{caption}</strong> · <a href="{name}">原图 PNG</a>'
                      f'<p>{note}</p></figcaption></figure>')
    return f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{label}</title>
<style>
* {{box-sizing:border-box}}
body {{margin:0;background:#f6f2ee;color:#242123;font:16px/1.65 "Microsoft YaHei",sans-serif}}
main {{max-width:1490px;margin:auto;padding:clamp(16px,4vw,56px)}}
h1 {{font-size:clamp(28px,4.5vw,58px);line-height:1.18;letter-spacing:-.03em;margin:.1em 0 .35em}}
a {{color:#8d2435;text-underline-offset:.24em}}
.gallery {{margin-top:30px;display:grid;gap:25px;grid-template-columns:repeat(2,minmax(0,1fr))}}
figure {{margin:0;min-width:0}}figure button {{width:100%;padding:0;border:1px solid #dcd5d1;background:#fff;cursor:zoom-in}}
figure img {{display:block;width:100%;aspect-ratio:16/9;object-fit:contain}}figcaption p {{margin:.18em 0;color:#675d61}}
dialog {{padding:8px;border:0;max-width:98vw}}dialog::backdrop {{background:#191719df}}
dialog img {{display:block;max-width:94vw;max-height:85vh}}
@media(max-width:730px) {{.gallery {{grid-template-columns:minmax(0,1fr)}}}}
</style><main><h1>{label}</h1><a href="{PPTX_NAME}">下载图片版 PPTX</a>
<div class="gallery">{''.join(blocks)}</div></main>
<dialog aria-label="原图预览"><button type="button">关闭</button><img alt=""></dialog>
<script>const d=document.querySelector('dialog'), view=d.querySelector('img');
document.querySelectorAll('figure button').forEach(b=>b.onclick=()=>{{
const i=b.querySelector('img');view.src=i.src;view.alt=i.alt;d.showModal()}});
d.querySelector('button').onclick=()=>d.close();</script></html>'''


def package(manifest, output, require_revision_lock=False):
    title, deck = load_pages(manifest, require_revision_lock)
    selected = deck.get("revision_selection")
    if output.exists():
        raise FileExistsError(f'Choose a new delivery folder: {output}')
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='.image-deck-', dir=output.parent) as temp:
        target = Path(temp) / 'deliver'
        assets = target / '原图'
        assets.mkdir(parents=True)
        records = []
        for index, page in enumerate(deck['pages'],1):
            image = page['components'][0]
            data = Path(image['path']).read_bytes()
            digest=hashlib.sha256(data).hexdigest()
            slot=selected["pages"][index-1] if selected else None
            if slot and digest!=slot["asset_sha256"].lower():
                raise ValueError(f"Page {index}: original does not match {slot['slide_id']} / {slot['report_type']} / {slot['period']} in {selected['deck_revision']}")
            with Image.open(BytesIO(data)) as opened:
                if opened.format != 'PNG':
                    raise ValueError(f"{page['title']} must be a PNG image.")
                opened.load()
                pixels = list(opened.size)
            png = assets / (page['id'] + '.png')
            png.write_bytes(data)
            image['path'] = str(png.resolve())
            records.append({
                'title': page['title'], 'notes': page['notes'], 'pixels': pixels,
                'png': png.relative_to(target).as_posix(),
                'sha256': digest,
                **({k:slot[k] for k in ("slide_id","report_type","period")} if slot else {}),
            })
        book = target / PPTX_NAME
        build(deck, book)
        opened = Presentation(book)
        if len(opened.slides) != len(records):
            raise ValueError('PPTX page count does not match the PNG list.')
        for slide, page, record in zip(opened.slides, deck['pages'], records):
            if len(slide.shapes) != 1 or slide.shapes[0].shape_type != MSO_SHAPE_TYPE.PICTURE:
                raise ValueError('Expected one intact picture per page.')
            pic = slide.shapes[0]
            fitted = image_op(page['components'][0])
            if (hashlib.sha256(pic.image.blob).hexdigest() != record['sha256']
                    or any((pic.crop_left, pic.crop_top, pic.crop_right, pic.crop_bottom))
                    or [pic.left, pic.top, pic.width, pic.height] != [I(fitted[k]) for k in ('x','y','w','h')]):
                raise ValueError('PPTX image bytes or framing differ from the original.')
        (target/'查看整页候选.html').write_text(preview(title, records), encoding='utf-8')
        (target/'图片交付记录.json').write_text(json.dumps({
            'mode': 'image-candidates', 'canvas': deck['size'],
            'pptx': PPTX_NAME, 'pages': records,
            'deck_revision': selected["deck_revision"] if selected else None,
        }, ensure_ascii=False, indent=2), encoding='utf-8')
        copytree(target, output)
    return records


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('manifest', type=Path)
    cli.add_argument('--out', type=Path, required=True)
    cli.add_argument('--require-revision-lock', action='store_true', help='Require a separately frozen original for each selected slide')
    args = cli.parse_args()
    pages = package(args.manifest, args.out.resolve(), args.require_revision_lock)
    print(json.dumps({'pages': len(pages), 'out': str(args.out)}, ensure_ascii=False))
