"""Check the selected layout decisions against the actual editable deck."""
import hashlib
import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.dml.color import MSO_COLOR_TYPE

BLEED_EDGES = frozenset(('left', 'top', 'right', 'bottom'))


def read_visual_reference(folder, ref):
    image = folder / ref['image']
    measurement = folder / ref['measurement']
    report = json.loads(measurement.read_text(encoding='utf-8-sig'))
    with Image.open(image) as page:
        size = page.size
    if report.get('ok') is not True or not any(
        Path(item['file']).name == image.name and tuple(item['source_size']) == size
        for item in report.get('slides', [])
    ):
        raise ValueError(f'Visual reference measurement does not match {image.name}')
    return {
        'image': image.name,
        'image_sha256': hashlib.sha256(image.read_bytes()).hexdigest(),
        'measurement_sha256': hashlib.sha256(measurement.read_bytes()).hexdigest(),
    }


def read_plan(path, page_ids):
    path = Path(path)
    plan = json.loads(path.read_text(encoding='utf-8-sig'))
    if plan.get('schema') != 'slide-master/art-direction/1':
        raise ValueError('Unsupported art-direction plan')
    declared = [page for group in plan['chapters'] for page in group['pages']]
    if declared != page_ids or len(set(declared)) != len(declared):
        raise ValueError('Art-direction chapters must cover the source pages in their actual order')
    for group in plan['chapters']:
        if not group.get('identity', '').strip():
            raise ValueError('Each chapter needs an explicit shared visual identity')
        if 'seed_pages' in group:
            seed = group['seed_pages']
            roles = {'opening', 'dense_evidence', 'ordinary', 'transition'}
            if not isinstance(seed, dict) or not {'dense_evidence', 'ordinary'} <= seed.keys() or seed.keys() - roles:
                raise ValueError('Chapter seed must include dense_evidence and ordinary, with only known roles')
            if len(seed) < 3 or any(not isinstance(v, str) for v in seed.values()):
                raise ValueError('Chapter seed must name at least three actual page IDs')
            if len(set(seed.values())) != len(seed) or not set(seed.values()).issubset(group['pages']):
                raise ValueError('Chapter seed IDs must be distinct pages in the same chapter')
            if 'opening' in seed and group['pages'].index(seed['opening']) > min(group['pages'].index(v) for v in seed.values()):
                raise ValueError('The opening seed must precede the other chapter seeds')
    if set(plan['pages']) != set(page_ids):
        raise ValueError('An art-direction decision is required for each page')
    plan['visual_references'] = {}
    for page_id, page in plan['pages'].items():
        if 'visual_reference' in page:
            plan['visual_references'][page_id] = read_visual_reference(path.parent, page['visual_reference'])
        if not page.get('job', '').strip() or not page.get('focus') or not page.get('objects'):
            raise ValueError(f'Missing visual job or focus: {page_id}')
        if not all(obj.get('id') and obj.get('role') in ('text', 'shape', 'picture', 'chart', 'table') for obj in page['objects']):
            raise ValueError(f'Unknown art-direction object role: {page_id}')
        ids = [obj['id'] for obj in page['objects']]
        if (len(set(ids)) != len(ids) or page['focus'] not in ids or
                any(name not in ids for name in page.get('reading_order', []))):
            raise ValueError(f'Visual focus and reading order must refer to unique declared objects: {page_id}')
        for obj in page['objects']:
            if 'bleed_edges' not in obj:
                continue
            edges = obj['bleed_edges']
            if (obj['role'] != 'picture' or not isinstance(edges, list) or not edges
                    or any(not isinstance(edge, str) or edge not in BLEED_EDGES for edge in edges)
                    or len(edges) != len(set(edges))):
                raise ValueError(f'bleed_edges must list unique canvas edges for a picture: {page_id}/{obj["id"]}')
    for group in plan['chapters']:
        anchors = group.get('shared_anchors', [])
        if (not isinstance(anchors, list) or any(not isinstance(name, str) or not name.strip() for name in anchors)
                or len(anchors) != len(set(anchors))):
            raise ValueError('Chapter anchors must be a list of unique object names')
        if anchors and not group['pages']:
            raise ValueError('Chapter anchors require at least one page')
        for page_id in group['pages']:
            ids = {obj['id'] for obj in plan['pages'][page_id]['objects']}
            if not set(anchors) <= ids:
                raise ValueError(f'Chapter anchors must be declared on each page: {page_id}')
    return plan


def audit_plan(plan, pptx, office):
    prs = Presentation(pptx)
    report = {'status': 'pass', 'design_acceptance': 'requires_render_review',
              'checks': [], 'findings': []}
    if plan.get('visual_references'):
        report['visual_references'] = plan['visual_references']

    def check(condition, page_id, item, detail):
        record = {'page_id': page_id, 'item': item, 'detail': detail}
        report['checks' if condition else 'findings'].append(record)

    page_ids = [pid for group in plan['chapters'] for pid in group['pages']]
    check([slide.name for slide in prs.slides] == page_ids, None, 'page_order', 'PowerPoint saved page order')
    pages = {s.name: s for s in prs.slides}
    overflow = {p['page_id']: p['top_level_overflow'] for p in office['pages']}

    def locate(page_id, name):
        hits = [(i,s) for i,s in enumerate(pages[page_id].shapes) if s.name == name] if page_id in pages else []
        return hits[0] if len(hits) == 1 else (None, None)

    for page_id, page in plan['pages'].items():
        check(page_id in overflow and not overflow[page_id], page_id, 'office_overflow',
              'Object text bounds measured after Office reopening')
        for rule in page['objects']:
            name, role = rule['id'], rule['role']
            _, shape = locate(page_id, name)
            if shape is None:
                check(False, page_id, name, 'Missing or ambiguous saved object')
                continue
            if role == 'chart':
                matches = shape.has_chart and shape.chart.part.chart_workbook.xlsx_part is not None
            elif role == 'table':
                matches = shape.has_table
            elif role == 'picture':
                matches = shape.shape_type == MSO_SHAPE_TYPE.PICTURE
            elif role == 'text':
                matches = shape.has_text_frame and bool(shape.text)
            else:
                matches = shape.shape_type in (MSO_SHAPE_TYPE.AUTO_SHAPE, MSO_SHAPE_TYPE.FREEFORM, MSO_SHAPE_TYPE.LINE)
            check(matches, page_id, name, f'Saved role: {role}')
            if rule.get('bleed_edges') and matches:
                gaps = {
                    'left': shape.left,
                    'top': shape.top,
                    'right': prs.slide_width - shape.left - shape.width,
                    'bottom': prs.slide_height - shape.top - shape.height,
                }
                for edge in rule['bleed_edges']:
                    distance = gaps[edge] / 9525
                    check(not shape.rotation and abs(distance) <= 1, page_id, f'{name}:bleed:{edge}',
                          f'Unrotated picture frame must meet canvas edge; measured gap {distance:.2f} px')
            if 'safe_box' in rule:
                x, y, width, height = rule['safe_box']
                l, t, w, h = (v / 9525 for v in (shape.left, shape.top, shape.width, shape.height))
                check(l >= x-.05 and t >= y-.05 and l+w <= x+width+.05 and t+h <= y+height+.05,
                      page_id, name, f'Frame must fit {rule["safe_box"]}')
            if 'color' in rule:
                if role == 'text' and shape.has_text_frame:
                    inks = [r.font.color for para in shape.text_frame.paragraphs for r in para.runs if r.text]
                elif role == 'shape' and getattr(shape, 'fill', None) and shape.fill.type == 1:
                    inks = [shape.fill.fore_color]
                else:
                    inks = []
                colors = {str(c.rgb) for c in inks if c.type == MSO_COLOR_TYPE.RGB}
                check(bool(inks) and len(colors) == 1 and colors == {rule['color'].upper().lstrip('#')} and
                      all(c.type == MSO_COLOR_TYPE.RGB for c in inks), page_id, name,
                      f'Preserve chosen identity color {rule["color"]}')
        for relation in page.get('relations', []):
            verb, before, after = relation
            i, a = locate(page_id, before)
            j, b = locate(page_id, after)
            if a is None or b is None:
                ok = False
            elif verb == 'behind':
                ok = i < j
            elif verb == 'shared_left':
                ok = abs(a.left-b.left) <= 4*9525
            elif verb == 'above':
                ok = a.top+a.height <= b.top+3*9525
            else:
                raise ValueError(f'Unsupported relation: {verb}')
            check(ok, page_id, verb, f'{before} → {after}')

    def type_roles(shape):
        if not shape.has_text_frame:
            return set()
        return {(run.font.name, run.font.size, run.font.bold, run.font.italic)
                for paragraph in shape.text_frame.paragraphs for run in paragraph.runs if run.text}

    for group in plan['chapters']:
        for name in group.get('shared_anchors', []):
            _, reference = locate(group['pages'][0], name)
            for page_id in group['pages'][1:]:
                _, actual = locate(page_id, name)
                match = (reference is not None and actual is not None
                         and abs(actual.left-reference.left) <= 2*9525
                         and abs(actual.top-reference.top) <= 2*9525
                         and type_roles(reference) == type_roles(actual))
                check(match, page_id, f'chapter_anchor:{name}',
                      'Keep the same starting edge and typography as the chapter seed')
    report['status'] = 'fail' if report['findings'] else 'pass'
    return report
