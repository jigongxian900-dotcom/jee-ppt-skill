"""Render and bind verified chart geometry before whole-page art direction."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from build import svg
from engine import compile_page, native_waterfall_data

from signed_bar_proof import METHOD as SIGNED, verify_scene
from analytical_evidence import verify_chart_values

METHOD = 'native_waterfall_v1'


def chart_proof(deck, page_id, chart_id):
    pages = [p for p in deck['pages'] if p['id'] == page_id]
    if len(pages) != 1:
        raise ValueError('Proof requires one stable page ID.')
    charts = [c for c in pages[0]['components'] if c['id'] == chart_id]
    chart = charts[0] if len(charts) == 1 else {}
    spec = chart.get('spec', {})
    if chart.get('type') != 'chart':
        raise ValueError('Proof requires one editable chart ID.')
    w, h = deck['size']
    clean = {**chart, 'at': [0, 0]}
    scene = compile_page({'id': page_id, 'title': 'Source chart', 'components': [clean]}, [
        spec.get('width', w), spec.get('height', h)
    ])
    method = pages[0].get('plot_authority') or deck.get('plot_authority') or METHOD
    if method == SIGNED:
        extra=verify_scene(scene,clean)
        evidence = verify_chart_values(pages[0],chart)
        if evidence is not None:
            raw = json.dumps(pages[0]["analytics_evidence"], sort_keys=True, ensure_ascii=False, allow_nan=False)
            extra["analytics_evidence_sha256"] = sha256(raw.encode("utf-8")).hexdigest()
    elif method == METHOD:
        if 'end' not in spec.get('data', {}):
            raise ValueError('Proof requires a control total from the source evidence.')
        model=native_waterfall_data(spec)
        extra={'axis_min':0,'end':model['cumulative'][-1]}
    else:
        raise ValueError('Unknown chart proof method.')
    vector=svg(scene).encode('utf8')
    binding = json.dumps(chart, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode('utf8')
    return vector, {'method': method, 'page_id': page_id, 'chart_id': chart_id,
                    'chart_sha256': sha256(binding).hexdigest(), 'svg_sha256': sha256(vector).hexdigest(),
                    **extra}


def verify_proofs(deck, project, base):
    by_id = {p['id']:p for p in deck['pages']}
    for page in project['pages']:
        spec = by_id.get(page['slide_id'], {})
        method = spec.get('plot_authority') or deck.get('plot_authority')
        receipt = page.get('plot_proof')
        if method is None and receipt is None:
            continue
        if page.get('page_role') != 'data':
            raise ValueError(f"A chart proof must belong to a data page: {page['slide_id']}.")
        if method not in (METHOD, SIGNED) or not isinstance(receipt, dict):
            raise ValueError(f"Missing or mismatched source chart proof for {page['slide_id']}.")
        vector, expected = chart_proof(deck, page['slide_id'], receipt.get('chart_id'))
        path = receipt.get('svg_path')
        if not isinstance(path, str):
            raise ValueError(f"Missing source chart SVG path for {page['slide_id']}.")
        p = (base / path).resolve()
        if (not p.is_relative_to(base.resolve()) or p.suffix != '.svg'
                or any(receipt.get(key) != v for key, v in expected.items())
                or p.read_bytes() != vector):
            raise ValueError(f"Source chart or proof changed: {page['slide_id']}.")


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('page_id')
    cli.add_argument('chart_id')
    cli.add_argument('out',type=Path)
    args = cli.parse_args()
    if args.out.suffix != '.svg' or args.out.resolve() == args.source.resolve():
        cli.error('Choose a separate .svg output.')
    vector, proof = chart_proof(json.loads(args.source.read_text(encoding='utf-8-sig')),args.page_id,args.chart_id)
    args.out.write_bytes(vector)
    print(json.dumps(proof, ensure_ascii=False))



