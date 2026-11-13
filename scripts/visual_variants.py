"""Content-preserving visual variants owned by slide-master.

This is a presentation adapter, not an LLM, external Skill or automatic designer.
One source deck, explicit theme tokens, explicit component-level layout.
Quantitative primitives can only move through a positive affine group transform.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
from typing import Any

TEXT_STYLE = frozenset({'color', 'font', 'size', 'bold', 'italic', 'align'})
TOKEN_FIELDS = frozenset({'color', 'fill', 'font', 'background'})


def digest(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def content_projection(deck: dict) -> dict:
    """Facts/claims/qualifiers/series identity, not a copy of a claimed hash."""
    pages = []
    for page in deck['pages']:
        components = []
        for c in page['components']:
            r = {'id': c['id'], 'type': c['type']}
            if c['type'] == 'primitives':
                r['objects'] = [{k: o[k] for k in ('id', 'kind', 'text', 'data_ref', 'semantic_role') if k in o}
                                for o in c['ops']]
            elif c['type'] in ('chart', 'kpi'):
                spec = copy.deepcopy(c['spec'])
                for k in ('colors', 'palette', 'gridlines', 'width', 'height', 'size', 'style', 'theme'):
                    spec.pop(k, None)
                r['spec'] = spec
            elif c['type'] == 'image':
                r.update({k: c[k] for k in ('path', 'alt', 'source_ref') if k in c})
            else:
                raise ValueError('Unsupported component type: ' + str(c['type']))
            components.append(r)
        p = {k: page[k] for k in ('id', 'title', 'primary_task', 'source_ids', 'notes', 'evidence', 'logic') if k in page}
        p['components'] = components
        pages.append(p)
    return {'schema': deck['schema'], 'title': deck['title'], 'sources': deck['sources'], 'pages': pages}


def _finite_positive(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0


def _token(v: Any, tokens: dict) -> Any:
    if isinstance(v, str) and v.startswith('@'):
        name = v[1:]
        if name not in tokens:
            raise ValueError('Unknown visual token: ' + name)
        return copy.deepcopy(tokens[name])
    return v


def apply_variant(deck: dict, theme: dict, layout: dict) -> tuple[dict, dict]:
    """No text rewriting, data updates, per-mark moves, negative scale or hidden deletion."""
    source_hash = digest(content_projection(deck))
    out = copy.deepcopy(deck)
    tokens = theme.get('tokens', {})
    known_pages = {p['id'] for p in out['pages']}
    if set(layout) - known_pages:
        raise ValueError('Layout refers to unknown page')
    used = []
    for page in out['pages']:
        page['background'] = _token(page.get('background', '@surface'), tokens)
        placements = layout.get(page['id'], {})
        known = {c['id'] for c in page['components']}
        if set(placements) - known:
            raise ValueError('Layout refers to unknown component')
        for c in page['components']:
            placement = placements.get(c['id'], {})
            if set(placement) - {'x', 'y', 'sx', 'sy'}:
                raise ValueError('Layout only accepts x/y/sx/sy; content edits and individual mark overrides are forbidden')
            x, y = placement.get('x', 0), placement.get('y', 0)
            sx, sy = placement.get('sx', 1), placement.get('sy', 1)
            if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in (x, y)):
                raise ValueError('Layout position must be finite')
            if not all(_finite_positive(v) for v in (sx, sy)):
                raise ValueError('Scale must be finite and positive')
            used.append({'page_id': page['id'], 'component_id': c['id'], 'transform': [x, y, sx, sy]})
            if c['type'] == 'primitives':
                for o in c['ops']:
                    if 'points' in o:
                        o['points'] = [[x + px*sx, y + py*sy] for px, py in o['points']]
                        o['width'] = o.get('width', 1) * min(sx, sy)
                    else:
                        o['x'] = x + o['x']*sx; o['y'] = y + o['y']*sy
                        o['w'] *= sx; o['h'] *= sy
                    if o['kind'] == 'text':
                        style = theme.get('text_roles', {}).get(o.get('style_role', ''), {})
                        if set(style) - TEXT_STYLE:
                            raise ValueError('Theme text roles cannot change content or geometry')
                        o.update(copy.deepcopy(style))
                        o['size'] = o.get('size', 18) * min(sx, sy)
                    for field in TOKEN_FIELDS:
                        if field in o:
                            o[field] = _token(o[field], tokens)
            elif c['type'] in ('chart', 'kpi'):
                at = c.get('at', [0, 0]); c['at'] = [x + at[0]*sx, y + at[1]*sy]
                # Resizing a native chart needs its declared frame, not a guessed default.
                if (sx, sy) != (1, 1):
                    if 'width' not in c['spec'] or 'height' not in c['spec']:
                        raise ValueError('Chart resize requires explicit width and height')
                    c['spec']['width'] *= sx; c['spec']['height'] *= sy
                if 'colors' in c['spec']:
                    c['spec']['colors'] = [_token(v, tokens) for v in c['spec']['colors']]
            elif c['type'] == 'image':
                for key, scale, offset in (('x', sx, x), ('y', sy, y), ('w', sx, 0), ('h', sy, 0)):
                    c[key] = c[key]*scale + offset
            else:
                raise ValueError('Unsupported component type')
    output_hash = digest(content_projection(out))
    if source_hash != output_hash:
        raise ValueError('Visual transformation changed protected content')
    receipt = {'schema': 'slide-master/visual-variant-v1', 'status': 'pass',
               'content_sha256': source_hash, 'output_content_sha256': output_hash,
               'source_deck_sha256': digest(deck), 'output_deck_sha256': digest(out),
               'theme_sha256': digest(theme), 'layout_sha256': digest(layout),
               'theme_id': theme['id'], 'transforms': used,
               'limits': ['Content identity is tested; aesthetics requires actual render review.',
                          'Positive affine group transforms preserve data positions relationally, not legibility.',
                          'Font replacement and aspect ratio changes require output review.']}
    return out, receipt


def verify_variant(deck: dict, output: dict, theme: dict, layout: dict) -> dict:
    expected, receipt = apply_variant(deck, theme, layout)
    if digest(output) != digest(expected):
        raise ValueError('Output differs from reproducible visual transform; inspect text/data/geometry edits')
    return receipt


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('source'); p.add_argument('--theme', required=True)
    p.add_argument('--layout', required=True); p.add_argument('--out', required=True)
    a = p.parse_args()
    read = lambda name: json.loads(Path(name).read_text(encoding='utf-8-sig'))
    output, receipt = apply_variant(read(a.source), read(a.theme), read(a.layout))
    path = Path(a.out); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding='utf-8')
    path.with_suffix('.variant.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(receipt, ensure_ascii=False))

if __name__ == '__main__':
    main()
