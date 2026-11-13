"""Import selected original OOXML shapes, with isolated recursive OPC dependencies.

Coordinates are pixels at 96 dpi. No raster fallback and no source-package writes.
"""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path, PurePosixPath
import math
import re
from lxml import etree
from pptx import Presentation
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

EMU = 9525
RNS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
ANS = 'http://schemas.openxmlformats.org/drawingml/2006/main'
ALLOWED = {'image', 'chart', 'package', 'chartStyle', 'chartColorStyle',
           'themeOverride', 'diagramData', 'diagramLayout', 'diagramQuickStyle',
           'diagramColors', 'diagramDrawing', 'audio', 'video', 'media'}


class FragmentImportError(ValueError):
    """Unsupported or ambiguous fragments are refused before slide mutation."""


def _box(value, label):
    if not isinstance(value, (list, tuple)) or len(value) != 4:
        raise FragmentImportError(f'{label} must be [x,y,w,h] in 96dpi pixels')
    vals = tuple(float(v) for v in value)
    if not all(math.isfinite(v) for v in vals) or min(vals[2:]) <= 0:
        raise FragmentImportError(f'{label} must have finite coordinates and positive extent')
    return tuple(round(v * EMU) for v in vals)


def _bounds(shapes):
    # OOXML xfrm bounds, not visible ink extents (strokes/effects may extend outside).
    left = min(s.left for s in shapes); top = min(s.top for s in shapes)
    right = max(s.left + s.width for s in shapes)
    bottom = max(s.top + s.height for s in shapes)
    return left, top, max(1, right-left), max(1, bottom-top)


def _source_theme(slide):
    master = slide.slide_layout.slide_master
    rel = next((r for r in master.part.rels.values() if r.reltype.endswith('/theme')), None)
    if rel is None:
        raise FragmentImportError('Source slide has no theme to resolve explicit theme references')
    root = etree.fromstring(rel.target_part.blob)
    colors = {}
    for node in root.findall('.//' + qn('a:clrScheme') + '/*'):
        child = next(iter(node), None)
        if child is not None:
            colors[etree.QName(node).localname] = child.get('val') if child.tag == qn('a:srgbClr') else child.get('lastClr')
    mapping = {'bg1': 'lt1', 'tx1': 'dk1', 'bg2': 'lt2', 'tx2': 'dk2'}
    cmap = master._element.find(qn('p:clrMap'))
    if cmap is not None:
        mapping.update(cmap.attrib)
    for owner in (slide.slide_layout, slide):
        override = owner._element.find('.//' + qn('a:overrideClrMapping'))
        if override is not None:
            mapping.update(override.attrib)
    return root, colors, mapping


def _freeze_theme(element, theme):
    root, colors, mapping = theme
    # Materialize theme shape styles into explicit properties, without importing a master.
    for style in list(element.iter(qn('p:style'))):
        shape = style.getparent(); props = shape.find(qn('p:spPr'))
        if props is None:
            continue
        for ref_tag, list_tag, property_tags in (
            ('fillRef', 'fillStyleLst', ('solidFill','gradFill','blipFill','pattFill','noFill','grpFill')),
            ('lnRef', 'lnStyleLst', ('ln',)),
            ('effectRef', 'effectStyleLst', ('effectLst','effectDag')),
        ):
            ref = style.find(qn('a:' + ref_tag))
            if ref is None or any(props.find(qn('a:' + t)) is not None for t in property_tags):
                continue
            idx = int(ref.get('idx', '0'))
            if idx == 0:
                continue
            lst = root.find('.//' + qn('a:' + list_tag))
            if ref_tag == 'fillRef' and idx >= 1001:
                lst = root.find('.//' + qn('a:bgFillStyleLst')); idx -= 1000
            if lst is None or not 1 <= idx <= len(lst):
                raise FragmentImportError(f'Unresolvable source theme {ref_tag} index {idx}')
            value = deepcopy(lst[idx-1])
            if ref_tag == 'effectRef':
                value = deepcopy(next(iter(value))) if len(value) else OxmlElement('a:effectLst')
            for color in list(value.iter(qn('a:schemeClr'))):
                if color.get('val') == 'phClr':
                    if len(ref) == 0:
                        raise FragmentImportError('Theme placeholder color has no explicit reference color')
                    replacement = deepcopy(ref[0])
                    replacement.extend(deepcopy(list(color)))
                    color.getparent().replace(color, replacement)
            # OOXML spPr order: transform, geometry, fill, line, effects, 3d, extensions.
            rank = {**{t: 2 for t in ('solidFill','gradFill','blipFill','pattFill','noFill','grpFill')},
                    'xfrm': 0, 'prstGeom': 1, 'custGeom': 1, 'ln': 3,
                    'effectLst': 4, 'effectDag': 4, 'scene3d': 5, 'sp3d': 6, 'extLst': 7}
            pos = len(props)
            for i, child in enumerate(props):
                if rank.get(etree.QName(child).localname, 7) > rank.get(etree.QName(value).localname, 7):
                    pos = i; break
            props.insert(pos, value)
    for color in list(element.iter(qn('a:schemeClr'))):
        key = color.get('val'); val = colors.get(mapping.get(key, key))
        if not val:
            raise FragmentImportError(f'Unresolvable source theme color {key!r}')
        color.tag = qn('a:srgbClr'); color.set('val', val)
    for font in element.iter():
        face = font.get('typeface', '')
        if face.startswith(('+mj-', '+mn-')):
            family = 'majorFont' if face.startswith('+mj') else 'minorFont'
            kind = {'lt': 'latin', 'ea': 'ea', 'cs': 'cs'}.get(face[-2:])
            source = root.find('.//' + qn('a:' + family) + '/' + qn('a:' + kind)) if kind else None
            if source is not None and source.get('typeface'):
                font.set('typeface', source.get('typeface'))


def _rewrite_relationships(element, mapping):
    for node in element.iter():
        for key, value in list(node.attrib.items()):
            if key.startswith('{' + RNS + '}'):
                if value not in mapping:
                    raise FragmentImportError(f'Unresolved relationship {value}')
                node.set(key, mapping[value])


def _apply_text_overrides(elements, source, overrides, mapping_bounds):
    if overrides is None:
        return []
    if not isinstance(overrides, dict):
        raise FragmentImportError('text_overrides must be a dictionary keyed by unique source shape name')
    allowed = {'font_size_pt','font','x','y','w','h','align','vertical_anchor','color'}
    all_names = [n.get('name') for n in source._element.iter(qn('p:cNvPr'))]
    candidates = {}
    for root in elements:
        for node in root.iter(qn('p:cNvPr')):
            candidates.setdefault(node.get('name'), []).append(node.getparent().getparent())
    sx,sy,sw,sh = mapping_bounds
    receipts = []
    for name, values in overrides.items():
        if not isinstance(name,str) or all_names.count(name) != 1 or len(candidates.get(name,[])) != 1:
            raise FragmentImportError(f'Text override source name missing, unselected or ambiguous: {name}')
        element = candidates[name][0]; body = element.find(qn('p:txBody'))
        if body is None:
            raise FragmentImportError(f'Text override requires a native txBody: {name}')
        if not isinstance(values,dict) or set(values)-allowed:
            raise FragmentImportError(f'Invalid text override fields for {name}')
        if not values:
            continue
        numeric = {}
        for field in ('font_size_pt','x','y','w','h'):
            if field not in values: continue
            value = values[field]
            if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
                raise FragmentImportError(f'{name}.{field} must be finite numeric')
            if value < 0 or (field not in ('x','y') and value == 0):
                raise FragmentImportError(f'{name}.{field} must be positive (coordinates may be zero)')
            numeric[field] = float(value)
        if 'font_size_pt' in numeric and round(numeric['font_size_pt']*100) < 1:
            raise FragmentImportError('font_size_pt is below OOXML precision')
        if 'font' in values and (not isinstance(values['font'],str) or not values['font'].strip()):
            raise FragmentImportError(f'{name}.font must be a nonempty font name')
        if 'color' in values and (not isinstance(values['color'],str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',values['color'])):
            raise FragmentImportError(f'{name}.color must be #RRGGBB')
        if 'align' in values and values['align'] not in ('left','center','right'):
            raise FragmentImportError(f'{name}.align must be left, center or right')
        if 'vertical_anchor' in values and values['vertical_anchor'] not in ('top','center','bottom'):
            raise FragmentImportError(f'{name}.vertical_anchor must be top, center or bottom')
        geometry = any(k in values for k in ('x','y','w','h'))
        before_geometry = None; after_geometry = None
        if geometry:
            # Nested group coordinates need inverse group transforms; reject rather than guess.
            if element.getparent() is not None and element.getparent().tag == qn('p:grpSp'):
                raise FragmentImportError(f'Nested text geometry override is unsupported: {name}; font/alignment overrides are supported')
            props = element.find(qn('p:spPr')); xfrm = props.find(qn('a:xfrm')) if props is not None else None
            if xfrm is None or xfrm.find(qn('a:off')) is None or xfrm.find(qn('a:ext')) is None:
                raise FragmentImportError(f'Text geometry requires explicit source xfrm: {name}')
            off=xfrm.find(qn('a:off'));ext=xfrm.find(qn('a:ext'))
            old=[int(off.get('x')),int(off.get('y')),int(ext.get('cx')),int(ext.get('cy'))]
            new=[round(numeric[k]*EMU) if k in numeric else value for k,value in zip(('x','y','w','h'),old)]
            x,y,w,h=new
            if min(w,h)<=0 or x<sx or y<sy or x+w>sx+sw or y+h>sy+sh:
                raise FragmentImportError(f'Text override exceeds mapping window: {name}; provide an explicit larger mapping_box')
            before_geometry=[v/EMU for v in old];after_geometry=[v/EMU for v in new]
            off.set('x',str(x));off.set('y',str(y));ext.set('cx',str(w));ext.set('cy',str(h))
        paragraphs=list(body.iter(qn('a:p')))
        for paragraph in paragraphs:
            ppr=paragraph.find(qn('a:pPr'))
            if ppr is None:
                ppr=OxmlElement('a:pPr');paragraph.insert(0,ppr)
            if 'align' in values:
                ppr.set('algn',{'left':'l','center':'ctr','right':'r'}[values['align']])
            if any(k in values for k in ('font_size_pt','font','color')):
                if ppr.find(qn('a:defRPr')) is None:
                    pos=next((i for i,n in enumerate(ppr) if n.tag==qn('a:extLst')),len(ppr))
                    ppr.insert(pos,OxmlElement('a:defRPr'))
                for run in paragraph:
                    if run.tag in (qn('a:r'),qn('a:fld')) and run.find(qn('a:rPr')) is None:
                        run.insert(0,OxmlElement('a:rPr'))
                if paragraph.find(qn('a:endParaRPr')) is None:paragraph.append(OxmlElement('a:endParaRPr'))
        if any(k in values for k in ('font_size_pt','font','color')):
            for tag in ('a:rPr','a:defRPr','a:endParaRPr'):
                for props in body.iter(qn(tag)):
                    if 'font_size_pt' in numeric:props.set('sz',str(round(numeric['font_size_pt']*100)))
                    if 'font' in values:
                        for kind in ('latin','ea'):
                            child=props.find(qn('a:'+kind))
                            if child is None:
                                child=OxmlElement('a:'+kind)
                                # Font children precede hyperlink/extension children in CT_TextCharacterProperties.
                                following=('ea','cs','sym','hlinkClick','hlinkMouseOver','rtl','extLst') if kind=='latin' else ('cs','sym','hlinkClick','hlinkMouseOver','rtl','extLst')
                                later=next((i for i,n in enumerate(props) if etree.QName(n).localname in following),len(props))
                                props.insert(later,child)
                            child.set('typeface',values['font'])
                    if 'color' in values:
                        for child in list(props):
                            if etree.QName(child).localname in ('noFill','solidFill','gradFill','blipFill','pattFill','grpFill'):
                                props.remove(child)
                        fill=OxmlElement('a:solidFill');rgb=OxmlElement('a:srgbClr');rgb.set('val',values['color'][1:].upper());fill.append(rgb)
                        pos=next((i for i,n in enumerate(props) if etree.QName(n).localname not in ('ln',)),len(props));props.insert(pos,fill)
        if 'vertical_anchor' in values or 'font_size_pt' in values:
            bodypr=body.find(qn('a:bodyPr'))
            if bodypr is None:bodypr=OxmlElement('a:bodyPr');body.insert(0,bodypr)
            if 'vertical_anchor' in values:bodypr.set('anchor',{'top':'t','center':'ctr','bottom':'b'}[values['vertical_anchor']])
            if 'font_size_pt' in values:
                for tag in ('a:normAutofit','a:spAutoFit','a:noAutofit'):
                    for node in list(bodypr.findall(qn(tag))):bodypr.remove(node)
                pos=next((i for i,n in enumerate(bodypr) if n.tag==qn('a:extLst')),len(bodypr))
                bodypr.insert(pos,OxmlElement('a:noAutofit'))
        receipts.append({'source_name':name,'overrides':dict(values),
                         'geometry_before_px':before_geometry,'geometry_after_px':after_geometry,
                         'review_required':False,'autofit':'disabled for explicit font size' if 'font_size_pt' in values else 'unchanged'})
    return receipts


class _CloneContext:
    def __init__(self, package, theme):
        self.package = package; self.theme = theme; self.memo = {}; self.receipts = []
        self.used = {str(p.partname) for p in package.iter_parts()}

    def clone(self, source):
        if source in self.memo:
            return self.memo[source]
        old = PurePosixPath(str(source.partname)); n = 1
        while True:
            name = str(old.parent / f'{old.stem}_fragment{n}{old.suffix}')
            if name not in self.used:
                break
            n += 1
        self.used.add(name)
        target = Part(PackURI(name), source.content_type, self.package, bytes(source.blob))
        self.memo[source] = target
        mapping = {}
        for rel in source.rels.values():
            self.check_rel(rel)
            mapping[rel.rId] = target.relate_to(self.clone(rel.target_part), rel.reltype)
        if source.content_type.endswith('+xml') or source.content_type in ('application/xml', 'text/xml'):
            xml = etree.fromstring(source.blob)
            _rewrite_relationships(xml, mapping)
            target._blob = etree.tostring(xml, xml_declaration=True, encoding='UTF-8', standalone=True)
        elif mapping:
            raise FragmentImportError(f'Binary dependency with relationships is unsupported: {source.partname}')
        if source.content_type == 'application/vnd.openxmlformats-officedocument.drawingml.chart+xml':
            if not any(r.reltype.endswith('/themeOverride') for r in source.rels.values()):
                # Charts otherwise inherit the destination presentation's theme palette.
                root = etree.Element(qn('a:themeOverride'), nsmap={'a': ANS})
                source_elements = self.theme[0].find(qn('a:themeElements'))
                for child in source_elements:
                    root.append(deepcopy(child))
                override_name = str(PurePosixPath(name).with_suffix('')) + '_theme.xml'
                base = override_name; suffix = 1
                while override_name in self.used:
                    override_name = base[:-4] + f'_{suffix}.xml'; suffix += 1
                self.used.add(override_name)
                override = Part(PackURI(override_name),
                    'application/vnd.openxmlformats-officedocument.themeOverride+xml',
                    self.package, etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True))
                target.relate_to(override, RNS + '/themeOverride')
                self.receipts.append({'source':'source-slide-theme', 'target':override_name,
                    'content_type':override.content_type, 'relationships':0,
                    'purpose':'preserve original chart palette/fonts without copying slide master'})
        self.receipts.append({'source': str(source.partname), 'target': name,
                              'content_type': source.content_type, 'relationships': len(mapping),
                              'source_sha256': sha256(source.blob).hexdigest()})
        return target

    @staticmethod
    def check_rel(rel):
        if rel.is_external:
            raise FragmentImportError(f'External relationship is unsupported: {rel.reltype}')
        if rel.reltype.rsplit('/', 1)[-1] not in ALLOWED:
            raise FragmentImportError(f'Unsupported relationship: {rel.reltype}')


def import_fragment(target_slide, spec, package=None):
    """Return a JSON-serializable receipt after importing original editable objects.

    Exactly one selector is required. ``shape_paths`` currently accepts only top-level
    zero-based indices; nested paths fail explicitly. ``box`` uses centered contain fit.
    ``source_box`` selects fully enclosed shapes and also preserves that viewport padding.
    """
    path = Path(spec['source_pptx'])
    if not path.is_absolute() or not path.is_file():
        raise FragmentImportError('source_pptx must be an existing absolute file path')
    source_bytes = path.read_bytes(); before = sha256(source_bytes).hexdigest()
    source_prs = Presentation(path); page = spec.get('source_page')
    if isinstance(page, bool) or not isinstance(page, int) or not 1 <= page <= len(source_prs.slides):
        raise FragmentImportError('source_page must be a valid 1-based page number')
    source = source_prs.slides[page-1]
    selectors = [key for key in ('shape_names', 'shape_paths', 'source_box') if key in spec]
    if len(selectors) != 1:
        raise FragmentImportError('Specify exactly one of shape_names, shape_paths, source_box')
    selector = selectors[0]
    if selector == 'shape_names':
        wanted = spec[selector]
        if not isinstance(wanted, (list, tuple)) or not wanted or len(set(wanted)) != len(wanted):
            raise FragmentImportError('shape_names must be a nonempty list of unique names')
        for name in wanted:
            if sum(s.name == name for s in source.shapes) != 1:
                raise FragmentImportError(f'Shape name missing or ambiguous: {name}')
        selected = [(i,s) for i,s in enumerate(source.shapes) if s.name in wanted]
    elif selector == 'shape_paths':
        values = spec[selector]
        if not values or any(not str(v).isdigit() for v in values):
            raise FragmentImportError('Only top-level shape_paths are supported; nested paths are refused')
        indices = [int(v) for v in values]
        if len(set(indices)) != len(indices) or any(i >= len(source.shapes) for i in indices):
            raise FragmentImportError('shape_paths indices must be unique and in range')
        selected = [(i,s) for i,s in enumerate(source.shapes) if i in indices]
    else:
        sx, sy, sw, sh = _box(spec[selector], 'source_box')
        selected = [(i,s) for i,s in enumerate(source.shapes)
                    if s.left >= sx and s.top >= sy and s.left+s.width <= sx+sw and s.top+s.height <= sy+sh]
    if not selected:
        raise FragmentImportError('Selector contains no complete source shape')
    dx, dy, dw, dh = _box(spec['box'], 'box')
    selected_bounds = _bounds([s for _,s in selected])
    sx, sy, sw, sh = _box(spec['source_box'], 'source_box') if selector == 'source_box' else selected_bounds
    if 'mapping_box' in spec:
        sx,sy,sw,sh = _box(spec['mapping_box'],'mapping_box')
        bx,by,bw,bh=selected_bounds
        if bx<sx or by<sy or bx+bw>sx+sw or by+bh>sy+sh:
            raise FragmentImportError('mapping_box must contain all selected source xfrm bounds')
    ratio = min(dw/sw, dh/sh); fw, fh = round(sw*ratio), round(sh*ratio)
    fx, fy = dx+(dw-fw)//2, dy+(dh-fh)//2
    package = package or target_slide.part.package
    if package is not target_slide.part.package:
        raise FragmentImportError('package must be the target slide package')
    theme = _source_theme(source); context = _CloneContext(package, theme)
    prefix = spec.get('name_prefix', 'fragment--')
    if not isinstance(prefix, str) or not prefix:
        raise FragmentImportError('name_prefix must be a nonempty string')
    elements = [deepcopy(s._element) for _,s in selected]
    overrides_applied = _apply_text_overrides(elements,source,spec.get('text_overrides'),(sx,sy,sw,sh))
    existing_ids = [int(n.get('id')) for n in target_slide._element.iter(qn('p:cNvPr'))]
    next_id = max(existing_ids, default=0)+1; group_id = next_id; next_id += 1
    id_map = {}; rels_needed = set()
    for element in elements:
        if any(True for _ in element.iter(qn('p:ph'))):
            raise FragmentImportError('Placeholders require layout/master inheritance and are unsupported')
        for node in element.iter(qn('p:cNvPr')):
            old = node.get('id')
            if old in id_map:
                raise FragmentImportError(f'Duplicate source shape id {old}')
            id_map[old] = str(next_id); next_id += 1
            node.set('id', id_map[old]); node.set('name', prefix+node.get('name', 'shape'))
        _freeze_theme(element, theme)
        for node in element.iter():
            for key, value in node.attrib.items():
                if key.startswith('{' + RNS + '}'):
                    rels_needed.add(value)
    for element in elements:
        for tag in ('a:stCxn', 'a:endCxn'):
            for node in element.iter(qn(tag)):
                old = node.get('id')
                if old not in id_map:
                    raise FragmentImportError(f'Connector references unselected shape {old}')
                node.set('id', id_map[old])
    cloned_rels = {}
    for rid in sorted(rels_needed):
        if rid not in source.part.rels:
            raise FragmentImportError(f'Missing source relationship {rid}')
        rel = source.part.rels[rid]; context.check_rel(rel)
        cloned_rels[rid] = (context.clone(rel.target_part), rel.reltype)
    # All unsupported-content checks precede any target-slide mutation.
    if sha256(path.read_bytes()).hexdigest() != before:
        raise FragmentImportError('Source file changed during import')
    rid_map = {rid: target_slide.part.relate_to(part, reltype) for rid,(part,reltype) in cloned_rels.items()}
    group = OxmlElement('p:grpSp'); nv = OxmlElement('p:nvGrpSpPr')
    cnv = OxmlElement('p:cNvPr'); cnv.set('id', str(group_id)); cnv.set('name', prefix+'group')
    nv.append(cnv); nv.append(OxmlElement('p:cNvGrpSpPr')); nv.append(OxmlElement('p:nvPr')); group.append(nv)
    props = OxmlElement('p:grpSpPr'); xfrm = OxmlElement('a:xfrm')
    for name, attrs in (('off', {'x':fx,'y':fy}), ('ext', {'cx':fw,'cy':fh}),
                        ('chOff', {'x':sx,'y':sy}), ('chExt', {'cx':sw,'cy':sh})):
        node = OxmlElement('a:'+name)
        for key,value in attrs.items(): node.set(key,str(value))
        xfrm.append(node)
    props.append(xfrm); group.append(props)
    for element in elements:
        _rewrite_relationships(element, rid_map); group.append(element)
    target_slide.shapes._spTree.insert_element_before(group, 'p:extLst')
    return {'status':'imported', 'source_pptx':str(path), 'source_page':page,
            'source_sha256':before, 'source_unchanged':True, 'group_name':prefix+'group',
            'objects':[{'source_path':str(i),'source_name':s.name,'target_name':prefix+s.name,
                        'shape_type':str(s.shape_type)} for i,s in selected],
            'dependencies':context.receipts, 'shape_ids':id_map,
            'text_overrides_applied':overrides_applied,
            'original_geometry_preserved_except_declared_overrides':True,
            'source_bounds_px':[v/EMU for v in selected_bounds],
            'mapping_bounds_px':[sx/EMU,sy/EMU,sw/EMU,sh/EMU],
            'destination_bounds_px':[fx/EMU,fy/EMU,fw/EMU,fh/EMU], 'uniform_scale':ratio,
            'editing':{'native_shapes':True,'nested_groups_preserved':True,
                       'freeform_geometry_preserved':True,'chart_workbooks':'copied if present',
                       'raster_fallback':False,'master_layout_imported':False,
                       'data_reconstruction':False,'scaling':'centered uniform contain via outer group',
                       'limitations':['Selection uses xfrm bounds, not ink bounds.',
                                      'Original source caches/workbooks are preserved, not independently corrected.',
                                      'Theme defaults not explicit in source text may still follow target defaults.']}}
