"""Transactional, narrowly scoped OOXML revision; never re-save the deck with python-pptx."""
from __future__ import annotations
import argparse
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import posixpath
import re
import tempfile
import zipfile
from lxml import etree as ET
from openpyxl import load_workbook
from openpyxl.utils.cell import range_boundaries, get_column_letter
from PIL import Image
from chart_bindings import _number, _range, BindingError

SCHEMA = 'slide-master/pptx-revision/v1'
NS = {'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
      'c':'http://schemas.openxmlformats.org/drawingml/2006/chart',
      'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
      'pr':'http://schemas.openxmlformats.org/package/2006/relationships',
      's':'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
      'ct':'http://schemas.openxmlformats.org/package/2006/content-types'}
XML_SPACE = '{http://www.w3.org/XML/1998/namespace}space'

class RevisionError(ValueError):
    pass

def _xml(blob):
    parser = ET.XMLParser(resolve_entities=False, no_network=True, remove_blank_text=False)
    return ET.fromstring(blob, parser)

def _bytes(root):
    return ET.tostring(root, encoding='UTF-8', xml_declaration=True, standalone=True)

def _hash(blob):
    return hashlib.sha256(blob).hexdigest()

def _rels_name(part):
    return posixpath.join(posixpath.dirname(part), '_rels', posixpath.basename(part)+'.rels')

def _resolve(part, target):
    result = posixpath.normpath(posixpath.join(posixpath.dirname(part), target)) if not target.startswith('/') else target[1:]
    if result.startswith('../'):
        raise RevisionError('Relationship escapes package')
    return result

def _relationship(parts, part, rid):
    rels = _xml(parts[_rels_name(part)])
    matches = [x for x in rels if x.get('Id') == rid]
    if len(matches) != 1 or matches[0].get('TargetMode') == 'External':
        raise RevisionError('Missing, duplicate or external relationship: '+rid)
    return rels, matches[0], _resolve(part, matches[0].get('Target'))

def _slide_order(parts):
    package_rels = _xml(parts['_rels/.rels'])
    office_docs = [rel for rel in package_rels if rel.get('Type') == NS['r']+'/officeDocument']
    if len(office_docs) != 1:
        raise RevisionError('Expected one presentation in the package relationships')
    _, _, presentation = _relationship(parts, '', office_docs[0].get('Id'))
    slides = _xml(parts[presentation]).findall('p:sldIdLst/p:sldId', NS)
    order = []
    for slide in slides:
        rid = slide.get('{'+NS['r']+'}id')
        _, relation, part = _relationship(parts, presentation, rid)
        if relation.get('Type') != NS['r']+'/slide' or part not in parts or part in order:
            raise RevisionError('Invalid or repeated slide in presentation order')
        order.append(part)
    return order

def _shape(parts, target, slide_order=None):
    if isinstance(target, dict) and ('slide_number' in target or 'shape_id' in target):
        if 'page_id' in target or 'shape_name' in target:
            raise RevisionError('Use one target locator per operation')
        number = target.get('slide_number')
        shape_id = target.get('shape_id')
        if slide_order is None or type(number) is not int or not 1 <= number <= len(slide_order):
            raise RevisionError('slide_number must identify a slide in the fingerprinted presentation')
        if type(shape_id) not in (int, str) or not re.fullmatch(r'[0-9]+', str(shape_id)):
            raise RevisionError('shape_id must be the numeric object ID from the selected slide')
        part = slide_order[number-1]
        root = _xml(parts[part])
        identities = root.xpath('./p:cSld/p:spTree//p:cNvPr[@id=$id]', namespaces=NS, id=str(shape_id))
        if len(identities) != 1:
            raise RevisionError('shape_id must resolve exactly once on the selected slide')
        shape = identities[0].getparent().getparent()
        if shape.tag not in {'{'+NS['p']+'}'+tag for tag in ('sp','pic','graphicFrame','cxnSp')}:
            raise RevisionError('Selected object is not a supported editable shape')
        return part, root, shape
    if not isinstance(target, dict) or not target.get('page_id') or not target.get('shape_name'):
        raise RevisionError('target requires stable page_id and shape_name')
    found = []
    page_matches = []
    for name, blob in parts.items():
        if not re.fullmatch(r'ppt/slides/slide\d+\.xml', name):
            continue
        root = _xml(blob)
        csld = root.find('p:cSld', NS)
        if csld is None or csld.get('name') != target['page_id']:
            continue
        page_matches.append(name)
        for shape in csld.xpath('.//p:sp | .//p:pic | .//p:graphicFrame | .//p:cxnSp', namespaces=NS):
            nv = shape.xpath('./*/p:cNvPr', namespaces=NS)
            if len(nv) == 1 and nv[0].get('name') == target['shape_name']:
                found.append((name, root, shape))
    if len(page_matches) != 1 or len(found) != 1:
        raise RevisionError('Page and shape must each resolve exactly once: '+str(target))
    return found[0]

def _object_snapshots(parts, slide):
    root = _xml(parts[slide])
    result = {}
    for shape in root.xpath('.//p:sp | .//p:pic | .//p:graphicFrame | .//p:cxnSp', namespaces=NS):
        nv = shape.xpath('./*/p:cNvPr', namespaces=NS)
        if len(nv) != 1 or not nv[0].get('id') or nv[0].get('id') in result:
            raise RevisionError('Slide object IDs must be present and unique')
        result[nv[0].get('id')] = {'shape_name':nv[0].get('name'),
                                  'sha256':_hash(ET.tostring(shape, method='c14n'))}
    return result

def _text(shape, operation):
    find, replacement = operation.get('find'), operation.get('replacement')
    expected = operation.get('expected_count', 1)
    if not isinstance(find, str) or not find or not isinstance(replacement, str):
        raise RevisionError('Text change requires nonempty find and string replacement')
    if any(x in find+replacement for x in '\n\r\v\t'):
        raise RevisionError('Cross-paragraph, line-break and tab replacement is unsupported')
    if type(expected) is not int or expected < 1:
        raise RevisionError('expected_count must be a positive integer')
    body = shape.find('p:txBody', NS)
    if body is None:
        raise RevisionError('Selected shape has no native text body')
    segments = []
    # Fields and hard breaks are barriers, never flatten them into adjacent runs.
    for paragraph in body.findall('a:p', NS):
        segment = []
        for child in paragraph:
            if child.tag == '{'+NS['a']+'}r':
                t = child.find('a:t', NS)
                if t is not None:
                    segment.append(t)
            elif child.tag in ('{'+NS['a']+'}br', '{'+NS['a']+'}fld'):
                if segment:
                    segments.append(segment)
                segment = []
        if segment:
            segments.append(segment)
    count = sum(''.join(t.text or '' for t in seg).count(find) for seg in segments)
    if count != expected:
        raise RevisionError(f'Text match count {count} differs from expected_count {expected}; no cross-paragraph matching')
    for seg in segments:
        text = ''.join(t.text or '' for t in seg)
        positions = [m.start() for m in re.finditer(re.escape(find), text)]
        # Right-to-left keeps original offsets valid for every earlier match.
        for start in reversed(positions):
            stop = start+len(find)
            spans = []
            offset = 0
            for t in seg:
                value = t.text or ''
                if offset < stop and offset+len(value) > start:
                    spans.append((t, max(0,start-offset), min(len(value),stop-offset)))
                offset += len(value)
            remaining = replacement
            for i, (t, left, right) in enumerate(spans):
                n = len(remaining) if i == len(spans)-1 else min(right-left, len(remaining))
                value = t.text or ''
                t.text = value[:left]+remaining[:n]+value[right:]
                remaining = remaining[n:]
                if t.text and (t.text[0].isspace() or t.text[-1].isspace()):
                    t.set(XML_SPACE, 'preserve')
    return {'matches':count, 'style_policy':'Keep all run/paragraph properties; replacement follows original run spans, final span takes remaining characters'}

def _image(parts, slide, shape, operation, base_dir):
    if shape.tag != '{'+NS['p']+'}pic':
        raise RevisionError('replace_image requires an existing picture shape')
    blips = shape.xpath('./p:blipFill/a:blip', namespaces=NS)
    if len(blips) != 1 or blips[0].get('{'+NS['r']+'}link'):
        raise RevisionError('Embedded raster picture required')
    path = Path(operation.get('path', ''))
    if not path.is_absolute():
        path = base_dir/path
    blob = path.read_bytes()
    replacement_hash = _hash(blob)
    if 'replacement_sha256' in operation and operation['replacement_sha256'] != replacement_hash:
        raise RevisionError('Replacement picture differs from replacement_sha256; review the current candidate')
    with Image.open(io.BytesIO(blob)) as im:
        im.verify()
        fmt = im.format
    formats = {'PNG':('png','image/png'), 'JPEG':('jpg','image/jpeg'), 'GIF':('gif','image/gif'), 'BMP':('bmp','image/bmp'), 'TIFF':('tiff','image/tiff')}
    if fmt not in formats:
        raise RevisionError('Supported replacement raster formats: PNG JPEG GIF BMP TIFF')
    ext, content_type = formats[fmt]
    rels, old_rel, old_part = _relationship(parts, slide, blips[0].get('{'+NS['r']+'}embed'))
    expected_hash = operation.get('expected_image_sha256')
    if 'expected_image_sha256' in operation and (
        old_part not in parts or expected_hash != _hash(parts[old_part])
    ):
        raise RevisionError('Existing picture differs from expected_image_sha256; inspect the current slide')
    i = 1
    while f'ppt/media/revision{i}.{ext}' in parts:
        i += 1
    new_part = f'ppt/media/revision{i}.{ext}'
    ids = {r.get('Id') for r in rels}
    i = 1
    while 'rIdRevision'+str(i) in ids:
        i += 1
    new_rel = copy.deepcopy(old_rel)
    new_rel.set('Id', 'rIdRevision'+str(i))
    new_rel.set('Target', posixpath.relpath(new_part, posixpath.dirname(slide)))
    rels.append(new_rel)
    blips[0].set('{'+NS['r']+'}embed', new_rel.get('Id'))
    parts[new_part] = blob
    parts[_rels_name(slide)] = _bytes(rels)
    ct = _xml(parts['[Content_Types].xml'])
    defaults = ct.xpath('./ct:Default[@Extension=$ext]', namespaces=NS, ext=ext)
    if defaults and defaults[0].get('ContentType') != content_type:
        raise RevisionError('Existing image extension has conflicting content type')
    if not defaults:
        ET.SubElement(ct, '{'+NS['ct']+'}Default', Extension=ext, ContentType=content_type)
        parts['[Content_Types].xml'] = _bytes(ct)
    return {'previous_media':old_part, 'new_media':new_part, 'new_media_sha256':replacement_hash, 'geometry_crop_name':'preserved'}

def _source_cells(formula):
    if not isinstance(formula, str) or '!' not in formula:
        raise RevisionError('Chart must use an explicit embedded worksheet range')
    sheet, address = formula.rsplit('!', 1)
    sheet = sheet.strip("'").replace("''", "'")
    if '[' in sheet or not re.fullmatch(r'\$?[A-Za-z]{1,3}\$?[1-9]\d*(?::\$?[A-Za-z]{1,3}\$?[1-9]\d*)?', address):
        raise RevisionError('Only simple A1 chart source ranges are supported')
    c1,r1,c2,r2 = range_boundaries(address)
    if c1 != c2 and r1 != r2:
        raise RevisionError('Chart source must be one row or one column')
    return sheet, [f'{get_column_letter(c)}{r}' for r in range(r1,r2+1) for c in range(c1,c2+1)]

def _unique_reference(parts, selected_part, selected_id, target_part):
    refs = []
    for relpart, blob in parts.items():
        if not relpart.endswith('.rels'):
            continue
        owner = posixpath.join(posixpath.dirname(posixpath.dirname(relpart)), posixpath.basename(relpart)[:-5])
        for rel in _xml(blob):
            if rel.get('TargetMode') != 'External' and _resolve(owner, rel.get('Target','')) == target_part:
                refs.append((owner, rel.get('Id')))
    if refs != [(selected_part, selected_id)]:
        raise RevisionError('Shared chart/workbook is unsupported; isolate it before revision: '+target_part)

def _zip_patch(blob, changes):
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(blob)) as zin, zipfile.ZipFile(output, 'w') as zout:
        zout.comment = zin.comment
        for info in zin.infolist():
            zout.writestr(info, changes.get(info.filename, zin.read(info.filename)))
    return output.getvalue()

def _chart(parts, slide, shape, operation):
    nodes = shape.xpath('./a:graphic/a:graphicData/c:chart', namespaces=NS)
    if len(nodes) != 1:
        raise RevisionError('Selected shape is not one native chart')
    rid = nodes[0].get('{'+NS['r']+'}id')
    _, _, chart_part = _relationship(parts, slide, rid)
    _unique_reference(parts, slide, rid, chart_part)
    # Two shapes on the same slide may share a single relationship.
    slide_root = _xml(parts[slide])
    if len(slide_root.xpath('.//c:chart[@r:id=$rid]', namespaces=NS, rid=rid)) != 1:
        raise RevisionError('Multiple shapes share chart relationship')
    root = _xml(parts[chart_part])
    series = root.xpath('.//c:ser', namespaces=NS)
    si, ci = operation.get('series_index'), operation.get('category_index')
    if type(si) is not int or not 0 <= si < len(series) or type(ci) is not int or ci < 0:
        raise RevisionError('series_index and category_index must be valid zero-based integers')
    if series[si].find('c:xVal', NS) is not None:
        raise RevisionError('XY/scatter charts are unsupported')
    numref = series[si].find('c:val/c:numRef', NS)
    if numref is None or numref.find('c:f', NS) is None:
        raise RevisionError('Category chart value must reference workbook cells')
    formula = numref.find('c:f', NS).text
    sheet, cells = _source_cells(formula)
    if ci >= len(cells):
        raise RevisionError('category_index is outside source range')
    value = _number(operation.get('value'), 'replacement chart value')
    axes = root.xpath('.//c:valAx', namespaces=NS)
    plot = series[si].getparent()
    ids = set(plot.xpath('./c:axId/@val', namespaces=NS))
    if axes and (ids or len(axes) > 1):
        axes = [a for a in axes if ids.intersection(a.xpath('./c:axId/@val', namespaces=NS))]
        if len(axes) != 1:
            raise RevisionError('Cannot uniquely bind chart series to a value axis')
    grouping = plot.find('c:grouping', NS)
    group = grouping.get('val') if grouping is not None else None
    if group == 'percentStacked':
        raise RevisionError('Percent-stacked chart requires normalized scale review')
    for axis in axes:
        ax = axis.find('c:scaling', NS)
        if ax is None:
            raise RevisionError('Missing value axis scale')
        if ax.find('c:logBase', NS) is not None and value <= 0:
            raise RevisionError('Logarithmic chart axis requires positive data')
        low, high = ax.find('c:min', NS), ax.find('c:max', NS)
        if low is not None and value < float(low.get('val')) or high is not None and value > float(high.get('val')):
            raise RevisionError('Replacement exceeds fixed chart axis; explicit design review required')
    ed = root.find('c:externalData', NS)
    if ed is None:
        raise RevisionError('Chart has no embedded workbook relationship')
    brid = ed.get('{'+NS['r']+'}id')
    _, _, book_part = _relationship(parts, chart_part, brid)
    _unique_reference(parts, chart_part, brid, book_part)
    book_blob = parts[book_part]
    wf = load_workbook(io.BytesIO(book_blob), data_only=False)
    wv = load_workbook(io.BytesIO(book_blob), data_only=True)
    values = _range(wf.active, wv.active, formula)
    if group == 'stacked' and axes:
        if plot.tag.rsplit('}', 1)[-1] not in ('barChart','bar3DChart'):
            raise RevisionError('Review non-bar stacked geometry before editing')
        total_pos = total_neg = 0
        for item in plot.findall('c:ser', NS):
            link = item.find('c:val/c:numRef/c:f', NS)
            if link is None or not link.text:
                raise RevisionError('Missing stacked series cell range')
            seq = _range(wf.active, wv.active, link.text)
            if len(seq) != len(cells):
                raise RevisionError('Stacked category ranges differ')
            amount = value if item is series[si] else _number(seq[ci], 'stacked chart component')
            total_pos += max(amount, 0)
            total_neg += min(amount, 0)
        if (high is not None and total_pos > float(high.get('val'))) or (low is not None and total_neg < float(low.get('val'))):
            raise RevisionError('Stack total exceeds fixed chart axis')
    if len(values) != len(cells):
        raise RevisionError('Workbook range and selected chart series differ')
    if wf[sheet][cells[ci]].data_type == 'f':
        raise RevisionError('Formula cells cannot be overwritten; recalculate at the data source')
    previous = values[ci]
    # Changing an aliased input would also change an unselected series/category.
    for other in root.xpath('.//c:f', namespaces=NS):
        if other is numref.find('c:f', NS):
            continue
        osheet, ocells = _source_cells(other.text)
        if osheet == sheet and cells[ci] in ocells:
            raise RevisionError('Selected workbook cell is also used by another chart reference')
    cache = numref.find('c:numCache', NS)
    if cache is None:
        raise RevisionError('Missing numeric chart cache')
    count = cache.find('c:ptCount', NS)
    if count is None or int(count.get('val')) != len(cells):
        raise RevisionError('Chart cache count differs from source range')
    pts = cache.xpath('./c:pt[@idx=$index]', namespaces=NS, index=str(ci))
    if len(pts) != 1 or pts[0].find('c:v', NS) is None:
        raise RevisionError('Selected chart point must have one existing numeric cache entry')
    number = format(value, '.17g')
    pts[0].find('c:v', NS).text = number
    with zipfile.ZipFile(io.BytesIO(book_blob)) as z:
        wb = _xml(z.read('xl/workbook.xml'))
        sheets = wb.xpath('./s:sheets/s:sheet[@name=$sheet]', namespaces=NS, sheet=sheet)
        if len(sheets) != 1:
            raise RevisionError('Workbook worksheet is ambiguous')
        book_parts = {n:z.read(n) for n in z.namelist()}
        _, _, worksheet_part = _relationship(book_parts, 'xl/workbook.xml', sheets[0].get('{'+NS['r']+'}id'))
        ws = _xml(z.read(worksheet_part))
    cell = ws.xpath('.//s:sheetData/s:row/s:c[@r=$address]', namespaces=NS, address=cells[ci])
    if len(cell) != 1 or cell[0].find('s:f', NS) is not None:
        raise RevisionError('Selected numeric worksheet cell is missing or formula-driven')
    c = cell[0]
    if c.get('t') not in (None, 'n'):
        raise RevisionError('Selected worksheet cell is not numeric')
    v = c.find('s:v', NS)
    if v is None:
        raise RevisionError('Selected numeric worksheet cell has no value')
    v.text = number
    parts[book_part] = _zip_patch(book_blob, {worksheet_part:_bytes(ws)})
    parts[chart_part] = _bytes(root)
    return {'chart_part':chart_part, 'workbook_part':book_part, 'cell':sheet+'!'+cells[ci], 'before':previous, 'after':value,
            'dependency_refresh':'Call chart_bindings.refresh_pptx explicitly to update any declared text/width dependencies; no automatic Office event',
            'workbook_other_entries_preserved':True}

def revise_pptx(source, changes, out):
    """Preflight all operations in memory, then atomically write a distinct output.

    changes may be a dict or a JSON path (relative image paths resolve beside it).
    Existing output remains untouched on validation failure. No source is modified.
    """
    source, out = Path(source), Path(out)
    if source.resolve() == out.resolve():
        raise RevisionError('Output must differ from source')
    base_dir = Path.cwd()
    if isinstance(changes, (str, Path)):
        changes_path = Path(changes)
        base_dir = changes_path.resolve().parent
        changes = json.loads(changes_path.read_text(encoding='utf-8-sig'))
    if not isinstance(changes, dict) or changes.get('schema') != SCHEMA or not isinstance(changes.get('operations'), list) or not changes['operations']:
        raise RevisionError('Expected schema '+SCHEMA+' and nonempty operations list')
    original_blob = source.read_bytes()
    source_hash = _hash(original_blob)
    if 'source_sha256' in changes and changes['source_sha256'] != source_hash:
        raise RevisionError('Source fingerprint differs from source_sha256; inspect the current file before editing')
    with zipfile.ZipFile(io.BytesIO(original_blob)) as z:
        if len(set(z.namelist())) != len(z.namelist()):
            raise RevisionError('Duplicate ZIP entries are unsupported')
        infos, comment = z.infolist(), z.comment
        original = {info.filename:z.read(info.filename) for info in infos}
    parts = original.copy()
    records = []
    targets = set()
    target_objects = set()
    slide_order = None
    for index, op in enumerate(changes['operations']):
        if not isinstance(op, dict):
            raise RevisionError('Operation must be an object')
        target = op.get('target')
        if isinstance(target, dict) and ('slide_number' in target or 'shape_id' in target):
            if 'source_sha256' not in changes:
                raise RevisionError('slide_number and shape_id require the inspected source_sha256')
            if slide_order is None:
                slide_order = _slide_order(parts)
        slide, root, shape = _shape(parts, target, slide_order)
        identity = shape.xpath('./*/p:cNvPr', namespaces=NS)[0]
        kind = op.get('op')
        if kind == 'replace_text':
            detail = _text(shape, op)
            parts[slide] = _bytes(root)
        elif kind == 'replace_image':
            detail = _image(parts, slide, shape, op, base_dir)
            parts[slide] = _bytes(root)
        elif kind == 'set_chart_point':
            detail = _chart(parts, slide, shape, op)
        else:
            raise RevisionError('Unsupported operation: '+str(kind))
        targets.add(slide)
        target_objects.add((slide, identity.get('id')))
        records.append({'operation_index':index, 'op':kind, 'target':copy.deepcopy(target), 'slide_part':slide,
                        'shape_id':identity.get('id'), 'shape_name':identity.get('name'), **detail})
    changed = sorted(n for n in parts if parts[n] != original.get(n))
    unchanged_slides = [{'part':n, 'sha256':_hash(blob), 'unchanged':parts[n] == blob} for n, blob in original.items()
                        if (n in (slide_order or ()) or re.fullmatch(r'ppt/slides/slide\d+\.xml', n)) and n not in targets]
    if not all(x['unchanged'] for x in unchanged_slides):
        raise RevisionError('Non-target slide XML changed')
    unchanged_objects = []
    for slide in sorted(targets):
        old_objects, new_objects = _object_snapshots(original, slide), _object_snapshots(parts, slide)
        if set(old_objects) != set(new_objects):
            raise RevisionError('Slide object inventory changed')
        for object_id, before in old_objects.items():
            if (slide, object_id) in target_objects:
                continue
            if before != new_objects[object_id]:
                raise RevisionError('Unauthorized object changed: '+before['shape_name'])
            unchanged_objects.append({'slide_part':slide, 'shape_id':object_id, **before, 'unchanged':True})
    report = {'schema':SCHEMA, 'status':'pass', 'source':str(source.resolve()), 'output':str(out.resolve()),
              'source_sha256':source_hash, 'changed_parts':changed, 'changed_objects':records,
              'changed_part_hashes':[{'part':n, 'before_sha256':_hash(original[n]) if n in original else None, 'after_sha256':_hash(parts[n])} for n in changed],
              'unchanged_objects_on_target_slides':unchanged_objects,
              'unchanged_slide_parts':unchanged_slides, 'unchanged_entry_count':sum(parts[n] == b for n,b in original.items()),
              'structure_fidelity':'Non-target slide XML and all unmodified ZIP entry payloads retained byte-for-byte; modified XML reserialized',
              'visual_fidelity':'not_verified', 'manual_review':['Open/render in PowerPoint; review replacement text wrapping, picture crop/composition and chart axis/labels'],
              'requires_explicit_binding_refresh':any(r['op'] == 'set_chart_point' for r in records)}
    if report['requires_explicit_binding_refresh']:
        report['manual_review'].append('Declared text/width bindings require explicit refresh_pptx; dependent workbook formulas are not recalculated by this patch')
    out.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=out.parent, suffix='.pptx', delete=False) as f:
            temporary = Path(f.name)
        with zipfile.ZipFile(temporary, 'w') as z:
            z.comment = comment
            for info in infos:
                z.writestr(info, parts[info.filename])
            for name in sorted(set(parts)-set(original)):
                z.writestr(name, parts[name], compress_type=zipfile.ZIP_DEFLATED)
        # Verify the written package before publishing it.
        with zipfile.ZipFile(temporary) as z:
            if set(z.namelist()) != set(parts) or any(z.read(n) != b for n,b in parts.items()):
                raise RevisionError('Output ZIP verification failed')
        if source.read_bytes() != original_blob:
            raise RevisionError('Source changed during revision')
        report['output_sha256'] = _hash(temporary.read_bytes())
        os.replace(temporary, out)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pptx')
    parser.add_argument('changes')
    parser.add_argument('--out', required=True)
    parser.add_argument('--report')
    args = parser.parse_args()
    try:
        # Never allow a report path to overwrite input/output/change instructions.
        if args.report and Path(args.report).resolve() in {Path(args.pptx).resolve(), Path(args.out).resolve(), Path(args.changes).resolve()}:
            raise RevisionError('Report path must differ from source/output/changes')
        report = revise_pptx(args.pptx, args.changes, args.out)
        code = 0
    except (RevisionError, BindingError, OSError, ValueError, KeyError, zipfile.BadZipFile, ET.XMLSyntaxError) as exc:
        report = {'schema':SCHEMA, 'status':'fail', 'message':str(exc)}
        code = 2
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.report and Path(args.report).resolve() not in {Path(args.pptx).resolve(), Path(args.out).resolve(), Path(args.changes).resolve()}:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(text, encoding='utf8')
    print(text)
    return code

if __name__ == '__main__':
    raise SystemExit(main())
