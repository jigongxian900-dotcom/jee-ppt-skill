"""Freeze and verify an editable composition against hash-bound Office renders.

Independent implementation. Preservation is not aesthetic acceptance. A baseline
must be explicitly selected; this tool never claims it was approved by a user.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from pptx import Presentation
from PIL import Image, ImageChops


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf8')


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def objects(pptx):
    prs = Presentation(str(pptx))
    pages = []
    def walk(shapes, prefix=''):
        items = []
        for z, s in enumerate(shapes):
            key = prefix + str(s.shape_id)
            item = {'id': key, 'name': s.name, 'type': int(s.shape_type), 'z': z,
                    'box_pt': [round(v / 12700, 4) for v in (s.left, s.top, s.width, s.height)],
                    'rotation': round(s.rotation, 4)}
            if s.has_text_frame:
                item['text'] = s.text
            items.append(item)
            if s.shape_type == 6:
                items.extend(walk(s.shapes, key + '/'))
        return items
    for slide in prs.slides:
        pages.append(walk(slide.shapes))
    return {'size': [prs.slide_width, prs.slide_height], 'pages': pages}


def render(pptx, folder):
    """Read-only Office export; never saves source or quits the user's PowerPoint."""
    pptx, folder = Path(pptx).resolve(), Path(folder).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    before = digest(pptx)
    shell = shutil.which('powershell.exe') or shutil.which('pwsh')
    if not shell:
        raise RuntimeError('Office rendering requires Windows PowerShell')
    script = folder / 'render-composition.ps1'
    script.write_text('''param([string]$Source,[string]$Folder)
$ErrorActionPreference='Stop'
$app=New-Object -ComObject PowerPoint.Application
$doc=$null
try {
 $doc=$app.Presentations.Open($Source,$true,$false,$false)
 for($i=1;$i -le $doc.Slides.Count;$i++) {
  $doc.Slides.Item($i).Export((Join-Path $Folder ('page-'+$i+'.png')),'PNG',1600,900)
 }
} finally {if($null -ne $doc){$doc.Close()}}
''', encoding='utf-8-sig')
    # Execute commands directly; do not modify machine/user execution policy.
    quoted_source = str(pptx).replace("'", "''")
    quoted_folder = str(folder).replace("'", "''")
    command = '& {\n' + script.read_text(encoding='utf-8-sig') + "\n} -Source '" + quoted_source + "' -Folder '" + quoted_folder + "'"
    result = subprocess.run([shell, '-NoProfile', '-NonInteractive', '-Command', command],
                            capture_output=True, text=True, errors='replace', timeout=300)
    (folder / 'office.log').write_text(result.stdout + result.stderr, encoding='utf8')
    if result.returncode:
        raise RuntimeError('Office export failed; see office.log')
    if before != digest(pptx):
        raise RuntimeError('Source changed during export')
    count = len(Presentation(str(pptx)).slides)
    pages = [{'file': f'page-{i}.png', 'sha256': digest(folder / f'page-{i}.png')}
             for i in range(1, count + 1)]
    manifest = {'pptx_sha256': before, 'renderer': 'PowerPoint COM', 'pages': pages}
    write(folder / 'render-manifest.json', manifest)
    return manifest


def verified_images(pptx, folder):
    folder = Path(folder)
    m = load(folder / 'render-manifest.json')
    if m['pptx_sha256'] != digest(pptx):
        raise ValueError('Stale render: PPTX hash differs')
    if len(m['pages']) != len(Presentation(str(pptx)).slides):
        raise ValueError('Render page count differs')
    images = []
    for p in m['pages']:
        path = (folder / p['file']).resolve()
        if path.parent != folder.resolve() or digest(path) != p['sha256']:
            raise ValueError('Render missing, changed or outside render folder')
        images.append(path)
    return images


def freeze(pptx, renders, out):
    out = Path(out)
    if out.exists():
        raise ValueError('Use a new baseline folder; never silently replace a reference')
    images = verified_images(pptx, renders)
    out.mkdir(parents=True)
    contract = {'schema': 'composition-preservation/1', 'baseline_sha256': digest(pptx),
                'approval': 'reference_selected_by_operator_not_inferred_user_approval',
                'objects': objects(pptx), 'references': [],
                'tolerance_pt': 0.5, 'pixel_delta': 16, 'changed_fraction_limit': 0.01}
    for i, image in enumerate(images, 1):
        target = out / f'reference-{i}.png'
        shutil.copyfile(image, target)
        contract['references'].append({'file': target.name, 'sha256': digest(target)})
    write(out / 'composition.json', contract)
    return contract


def audit(contract_path, pptx, renders, out):
    contract_path, out = Path(contract_path), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    c = load(contract_path)
    report = {'status': 'pass', 'findings': [], 'pages': [], 'pptx_sha256': digest(pptx),
              'contract_sha256': digest(contract_path), 'aesthetic_acceptance': 'not_inferred'}
    def fail(code, detail):
        report['status'] = 'fail'
        report['findings'].append({'code': code, 'detail': detail})
    try:
        actual = objects(pptx)
        images = verified_images(pptx, renders)
        expected = c['objects']
        if actual['size'] != expected['size']:
            fail('page_size', 'Slide dimensions changed')
        if len(actual['pages']) != len(expected['pages']):
            fail('page_count', 'Slide count changed')
        if len(c['references']) != len(expected['pages']):
            raise ValueError('Reference count differs from contract')
        for i, (ep, ap) in enumerate(zip(expected['pages'], actual['pages'])):
            em, am = {s['id']: s for s in ep}, {s['id']: s for s in ap}
            if len(em) != len(ep) or len(am) != len(ap):
                fail('duplicate_object_id', i + 1)
            if set(em) != set(am):
                fail('object_set', {'page': i+1, 'missing': sorted(set(em)-set(am)), 'added': sorted(set(am)-set(em))})
            for key in em.keys() & am.keys():
                e, a = em[key], am[key]
                changed = [k for k in ('name', 'type', 'z', 'rotation', 'text') if e.get(k) != a.get(k)]
                if max(abs(x-y) for x,y in zip(e['box_pt'], a['box_pt'])) > c['tolerance_pt']:
                    changed.append('box_pt')
                if changed:
                    fail('object_drift', {'page': i+1, 'id': key, 'fields': changed})
            ref = c['references'][i]
            rp = (contract_path.parent / ref['file']).resolve()
            if rp.parent != contract_path.parent.resolve() or digest(rp) != ref['sha256']:
                raise ValueError('Reference image hash differs or path escapes')
            with Image.open(rp) as r, Image.open(images[i]) as a:
                if r.size != a.size:
                    fail('render_size', i+1)
                    continue
                delta = ImageChops.difference(r.convert('RGB'), a.convert('RGB'))
                # Count pixels whose largest channel difference exceeds threshold.
                channels = delta.split()
                peak = ImageChops.lighter(ImageChops.lighter(channels[0], channels[1]), channels[2])
                hist = peak.histogram()
                fraction = sum(hist[c['pixel_delta']+1:]) / (r.width*r.height)
                delta.save(out / f'difference-{i+1}.png')
                Image.blend(r.convert('RGB'), a.convert('RGB'), .5).save(out / f'overlay-{i+1}.png')
                report['pages'].append({'page': i+1, 'changed_fraction': fraction})
                if fraction > c['changed_fraction_limit']:
                    fail('render_drift', {'page': i+1, 'changed_fraction': fraction})
    except (ValueError, KeyError, OSError, IndexError) as exc:
        fail('invalid_evidence', str(exc))
    write(out / 'composition-audit.json', report)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest='command', required=True)
    r = subs.add_parser('render'); r.add_argument('pptx'); r.add_argument('--out', required=True)
    f = subs.add_parser('freeze'); f.add_argument('pptx'); f.add_argument('--renders', required=True); f.add_argument('--out', required=True)
    a = subs.add_parser('audit'); a.add_argument('pptx'); a.add_argument('--contract', required=True); a.add_argument('--renders', required=True); a.add_argument('--out', required=True)
    args = p.parse_args()
    if args.command == 'render':
        render(args.pptx, args.out)
    elif args.command == 'freeze':
        freeze(args.pptx, args.renders, args.out)
    else:
        report = audit(args.contract, args.pptx, args.renders, args.out)
        print(json.dumps(report, ensure_ascii=False))
        return 0 if report['status'] == 'pass' else 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
