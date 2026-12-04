"""Verify facts shared by three reopened, editable image-assisted directions."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def chart_facts(shape):
    chart=shape.chart
    categories=[item.label for item in chart.plots[0].categories]
    return categories, [(series.name,list(series.values)) for series in chart.series]


def verify(root, labels, charts):
    root=Path(root)
    manifest=json.loads((root/'office-render.json').read_text(encoding='utf-8-sig'))
    final=root/'office-final.pptx'
    if manifest.get('status')!='rendered_saved_reopened' or file_hash(final)!=manifest.get('pptx_sha256'):
        raise ValueError('Use the actual saved and reopened PowerPoint file')
    slides=Presentation(final).slides
    pages=manifest['pages']
    if len(slides)!=3 or manifest['page_count']!=3 or [page['index'] for page in pages]!=[1,2,3]:
        raise ValueError('Exactly three ordered directions are required')

    same_facts=None
    media=[]
    for slide,record in zip(slides,pages,strict=True):
        index=record['index']
        png=root/f'office-{index}.png'
        if record.get('top_level_overflow')!=[] or file_hash(png)!=manifest['render_hashes'][str(index)]:
            raise ValueError(f'Direction {index} has a stale preview or measured text overflow')
        shapes={shape.name:shape for shape in slide.shapes}
        facts={
            'text':{name:' '.join(shapes[name].text.split()) for name in labels},
            'charts':{name:chart_facts(shapes[name]) for name in charts},
        }
        if same_facts is not None and facts!=same_facts:
            raise ValueError(f'Direction {index} changed the common chart data or protected text')
        same_facts=facts
        pictures=tuple(shape.image.sha1 for shape in slide.shapes if shape.shape_type==MSO_SHAPE_TYPE.PICTURE)
        if not pictures or pictures in media:
            raise ValueError(f'Direction {index} is missing its own image assets')
        media.append(pictures)
    return {
        'status':'pass','directions':3,'protected_text':labels,'editable_category_charts':charts,
        'source_sha256':manifest['source_sha256'],'pptx_sha256':manifest['pptx_sha256'],
        'limits':'Compares actual chart caches, native text, media identity and render receipts. Visual judgment and workbook edits are checked separately.',
    }


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder')
    parser.add_argument('--text',action='append',required=True,help='Protected native text shape name. Repeat as needed.')
    parser.add_argument('--chart',action='append',required=True,help='Editable category chart shape name. Repeat as needed.')
    args=parser.parse_args()
    print(json.dumps(verify(args.folder,args.text,args.chart),ensure_ascii=False,indent=2))
