"""Add PDF printing and high-fidelity static PPTX export to an editable HTML deck."""
import argparse
import base64
from html import escape
from pathlib import Path


def attach_export(source, output, screenshot_bundle, pptx_bundle, notices):
    page = source.read_text(encoding='utf-8-sig')
    if output.resolve() == source.resolve() or output.exists():
        raise ValueError('Use a distinct, unused output path.')
    if 'id="sm-static-exporter"' in page:
        raise ValueError('This draft already has export controls attached.')
    if 'data-sm-export="pptx"' not in page or '</body>' not in page:
        raise ValueError('Add export controls and a closing body tag.')
    exporter = Path(__file__).resolve().parents[1]/'assets'/'html-export.js'
    scripts = []
    for name, path in [('html-to-image', screenshot_bundle), ('pptxgenjs', pptx_bundle), ('sm-static-exporter', exporter)]:
        data = base64.b64encode(path.read_bytes()).decode('ascii')
        scripts.append(f'<script id="{name}" src="data:text/javascript;base64,{data}"></script>')
    if len(notices) != 2:
        raise ValueError('Provide both pinned dependency notices.')
    scripts.append('<script type="text/plain" id="sm-static-export-notices">\n'
                   + escape('\n\n'.join(path.read_text(encoding='utf-8') for path in notices))
                   + '\n</script>')
    before, after = page.rsplit('</body>', 1)
    output.write_text(before+'\n'+'\n'.join(scripts)+'\n</body>'+after, encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--html-to-image', type=Path, required=True)
    parser.add_argument('--pptxgenjs', type=Path, required=True)
    parser.add_argument('--notices', type=Path, nargs=2, required=True)
    opts = parser.parse_args()
    attach_export(opts.input, opts.out, opts.html_to_image, opts.pptxgenjs, opts.notices)
