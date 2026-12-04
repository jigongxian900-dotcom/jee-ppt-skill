"""Deterministic source and placement review for Slide Master copy.

This module checks declared evidence and visible qualifications. It does not
establish semantic entailment, causality, writing quality or aesthetic quality.
It reports suspected low-information copy for review and never rewrites it.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import unicodedata
from decimal import Decimal, DecimalException, localcontext, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

SCHEMA = 'slide-master/copy-review/v1'
_NUMBER = re.compile(r'(?<![A-Za-z0-9_.])[-+−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[%％])?')
_CAUSAL = re.compile(r'导致|归因于|得益于|驱动了|因此带来|caused by|causes?\b|driven by', re.I)
# These rules identify a specific repeated proposition, not a blacklist of words.
_LOW_INFO = [
    ('circular_target', re.compile(r'按.{0,16}目标.{0,20}(?:难以|无法|不能|难).{0,10}完成.{0,12}目标'),
     '用目标解释目标，没有给出现有节奏、差额或完成要求。核对相邻证据后删句或补具体比较。'),
    ('obvious_scope_warning', re.compile(r'(?:两案|两个方案|方案).{0,10}规模不同.{0,16}(?:差额|差价).{0,8}(?:不代表|不能.{0,4}当).{0,6}节省'),
     '当方案规模和预算已通过结构明示时，这句只重复防错常识。先核对必要条件是否已可见。'),
    ('unresolved_attention', re.compile(r'(?:增长|提升|改善).{0,20}(?:仍需|需要).{0,8}关注.{1,16}$'),
     '只提出关注对象，未说明对象的现象、差距或判断依据。需要人工检查信息增量。'),
]


def _normalized(text):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', str(text)))


def visible_texts(page):
    """Return visible text records; metadata titles, notes and image alt are not visible."""
    records = []
    for comp in page.get('components', []):
        cid = str(comp.get('id', ''))
        if comp.get('type') == 'primitives':
            items = [o for o in comp.get('ops', []) if o.get('kind') == 'text']
        elif comp.get('type') == 'text_group':
            items = comp.get('items', [])
        elif comp.get('type') == 'chart' and comp.get('spec', {}).get('title'):
            items = [{'id': 'title', 'text': comp['spec']['title']}]
        else:
            items = []
        for index, item in enumerate(items):
            if item.get('opacity', 1) == 0:
                continue
            oid = str(item.get('id', index))
            records.append({'object_id': oid, 'component_id': cid,
                            'aliases': [oid, f'{cid}--{oid}', f'{cid}.{oid}'],
                            'text': str(item.get('text', ''))})
    return records


def _support_objects(page):
    """Index declared visible content objects; do not judge semantic support."""
    records = [{**r, 'nonempty': bool(_normalized(r['text']))} for r in visible_texts(page)]
    for comp in page.get('components', []):
        cid = str(comp.get('id', ''))
        typ = comp.get('type')
        if typ == 'primitives':
            for index, op in enumerate(comp.get('ops', [])):
                if op.get('kind') == 'text':
                    continue
                oid = str(op.get('id', index))
                kind = op.get('kind')
                if kind == 'path':
                    nonempty = len(op.get('commands', op.get('points', []))) > 1
                else:
                    nonempty = kind in ('rect', 'dot') and op.get('w', 0) > 0 and op.get('h', 0) > 0
                records.append({'object_id': oid, 'component_id': cid,
                                'aliases': [oid, f'{cid}--{oid}', f'{cid}.{oid}'],
                                'nonempty': bool(nonempty) and op.get('opacity', 1) != 0})
        elif typ in ('chart', 'kpi', 'image', 'contour'):
            spec = comp.get('spec', {})
            if typ == 'chart':
                data = spec.get('data', {})
                nonempty = bool(data.get('rows')) or any(
                    any(v is not None for v in series.get('values', [])) for series in data.get('series', []))
            elif typ == 'kpi':
                nonempty = spec.get('value') is not None
            elif typ == 'image':
                nonempty = bool(comp.get('path')) and comp.get('w', 0) > 0 and comp.get('h', 0) > 0
            else:
                nonempty = bool(spec.get('kind'))
            records.append({'object_id': cid, 'component_id': cid,
                            'aliases': [cid], 'nonempty': bool(nonempty)})
    return records


def resolve_path(record, path=''):
    """Resolve a JSON Pointer or a dotted path with zero-based list indexes."""
    if path in ('', None):
        return record
    if not isinstance(path, str):
        raise ValueError('evidence path must be a string')
    if path.startswith('/'):
        parts = [p.replace('~1', '/').replace('~0', '~') for p in path[1:].split('/')]
    else:
        # Dot paths deliberately do not accept expressions or wildcard expansion.
        parts = path.split('.')
    value = record
    for part in parts:
        if isinstance(value, dict):
            if part not in value:
                raise ValueError('evidence path key not found: ' + part)
            value = value[part]
        elif isinstance(value, (list, tuple)):
            if not re.fullmatch(r'0|[1-9]\d*', part):
                raise ValueError('evidence list index must be a nonnegative integer')
            idx = int(part)
            if idx >= len(value):
                raise ValueError('evidence list index out of range')
            value = value[idx]
        else:
            raise ValueError('evidence path continues beyond scalar')
    return value


def _numbers(value):
    if isinstance(value, bool) or value is None:
        return []
    if isinstance(value, (int, float, Decimal)):
        try:
            n = Decimal(str(value))
            return [n] if n.is_finite() else []
        except InvalidOperation:
            return []
    if isinstance(value, str):
        result = []
        for token in _NUMBER.findall(value):
            try:
                result.append(Decimal(token.replace(',', '').replace('−', '-').rstrip('%％')))
            except InvalidOperation:
                pass
        return result
    if isinstance(value, dict):
        return [n for v in value.values() for n in _numbers(v)]
    if isinstance(value, (list, tuple)):
        return [n for v in value for n in _numbers(v)]
    return []


def _strings(value):
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for v in value.values() for s in _strings(v)]
    if isinstance(value, (list, tuple)):
        return [s for v in value for s in _strings(v)]
    return []


def _matches_number(token, supported):
    raw = token.replace(',', '').replace('−', '-').rstrip('%％')
    try:
        target = Decimal(raw)
        digits = len(raw.partition('.')[2])
        quantum = Decimal(1).scaleb(-digits)
        return any(n.quantize(quantum, rounding=ROUND_HALF_UP) == target for n in supported)
    except (InvalidOperation, ValueError):
        return False


def _depends_on_chart(expr):
    if isinstance(expr, dict):
        return 'chart' in expr or any(_depends_on_chart(v) for v in expr.values())
    if isinstance(expr, list):
        return any(_depends_on_chart(v) for v in expr)
    return False


def _binding_support(deck, page_id, record, text):
    """Recompute bindings; only chart-dependent fields support derived numbers.

    Static numbers in a template or literal binding do not become grounded just
    because the resulting sentence equals the rendered sentence.
    """
    spec = deck.get('chart_bindings', deck.get('bindings'))
    if not spec:
        return False, []
    try:
        from chart_bindings import initial_binding_receipt, evaluate
    except ImportError:
        return False, []
    receipt = initial_binding_receipt(deck)
    rows = receipt if isinstance(receipt, list) else receipt.get('bindings', receipt.get('results', []))
    charts = {}
    for key, ref in spec.get('charts', {}).items():
        matches = [c for p in deck.get('pages', [])
                   if not ref.get('page_id') or p.get('id') == ref['page_id']
                   for c in p.get('components', []) if c.get('type') == 'chart'
                   and c.get('id') == ref.get('chart_component_id', ref.get('shape_name'))]
        if len(matches) != 1:
            raise ValueError('Binding chart reference is not unique: ' + key)
        data = matches[0].get('spec', {}).get('data', {})
        charts[key] = {'categories': data.get('categories', data.get('periods', [])),
                       'series': data.get('series', [])}
    supported = []
    verified = False
    for i, binding in enumerate(spec.get('bindings', [])):
        target = binding.get('target', {})
        if binding.get('property') != 'text' or target.get('page_id') not in (None, '', page_id):
            continue
        if target.get('shape_name', target.get('object_id', '')) not in record['aliases']:
            continue
        bid = binding.get('id', str(i))
        matching = [r for r in rows if r.get('id') == bid and r.get('property') == 'text'
                    and _normalized(r.get('value')) == _normalized(text)]
        if not matching:
            continue
        expressions = list(binding.get('fields', {}).values())
        if 'value' in binding:
            expressions.append(binding['value'])
        for expr in expressions:
            if _depends_on_chart(expr):
                value = evaluate(expr, charts)
                verified = True
                # A condition can support a categorical claim; numeric support
                # comes only from numeric results, never from a returned string.
                if isinstance(value, (int, float, Decimal)) and not isinstance(value, bool):
                    supported.extend(_numbers(value))
    return verified, supported


def _analysis_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError('analysis requires a numeric scalar, not bool/string/array/object')
    number = Decimal(str(value))
    if not number.is_finite():
        raise ValueError('analysis requires finite numbers')
    return number


def _analysis_ref(sources, ref):
    if not isinstance(ref, dict) or not isinstance(ref.get('source_id'), str) or 'path' not in ref:
        raise ValueError('analysis ref requires source_id and explicit scalar path')
    if ref['source_id'] not in sources:
        raise ValueError('analysis source_id not found')
    if not isinstance(ref['path'], str):
        raise ValueError('analysis path must be a string')
    return _analysis_number(resolve_path(sources[ref['source_id']], ref['path']))


def _analysis_scopes_match(refs):
    # Only explicit sentinel values are unknown; do not infer business semantics.
    scopes = [ref.get('scope') for ref in refs]
    if not all(isinstance(scope, str) for scope in scopes):
        return False
    scopes = [scope.strip().casefold() for scope in scopes]
    unknown = {'', 'unknown', 'unconfirmed', '未知', '待核'}
    return all(scope not in unknown for scope in scopes) and scopes[0] == scopes[1]


def _analysis_check(item, sources):
    """Check only an explicit declared operation, never infer meaning from prose."""
    if not isinstance(item, dict):
        raise ValueError('analysis entry must be an object')
    op = item.get('op')
    if op == 'compare':
        relation = item.get('relation')
        if relation not in ('gt', 'lt', 'eq', 'gte', 'lte'):
            raise ValueError('unknown analysis comparison')
        left, right = _analysis_ref(sources, item.get('left')), _analysis_ref(sources, item.get('right'))
        if any('scope' in item[name] for name in ('left', 'right')):
            scopes = [item[name].get('scope') for name in ('left', 'right')]
            if not _analysis_scopes_match([item['left'], item['right']]):
                return {'status': 'review', 'code': 'analysis_scope_review',
                        'message': '比较口径缺失或声明不同；不自动断言数值关系。'}, [left, right], []
        ok = {'gt': left > right, 'lt': left < right, 'eq': left == right,
              'gte': left >= right, 'lte': left <= right}[relation]
        return {'status': 'pass' if ok else 'fail', 'code': 'analysis_compare',
                'left': str(left), 'right': str(right), 'relation': relation}, [left, right], []
    if op != 'ratio':
        raise ValueError('unknown analysis operation')
    numerator = _analysis_ref(sources, item.get('numerator'))
    denominator = _analysis_ref(sources, item.get('denominator'))
    if denominator == 0:
        raise ValueError('analysis ratio denominator must not be zero')
    value, scale = _analysis_number(item.get('value')), _analysis_number(item.get('scale'))
    tolerance = _analysis_number(item.get('tolerance'))
    decimals = item.get('decimals')
    if scale <= 0 or tolerance < 0:
        raise ValueError('analysis scale must be positive and tolerance nonnegative')
    if isinstance(decimals, bool) or not isinstance(decimals, int) or not 0 <= decimals <= 12:
        raise ValueError('analysis decimals must be an integer in [0,12]')
    scopes = [item[name].get('scope') for name in ('numerator', 'denominator')]
    if not _analysis_scopes_match([item['numerator'], item['denominator']]):
        return {'status': 'review', 'code': 'analysis_scope_review',
                'message': '分母口径缺失或声明口径不同；不自动判定比例对错。'}, [numerator, denominator], [value]
    with localcontext() as context:
        context.prec = 60
        result = numerator / denominator * scale
        shown = result.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
        if value != value.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP):
            raise ValueError('analysis value exceeds declared display precision')
        ok = abs(shown - value) <= tolerance
    if ok and shown != value:
        return {'status': 'review', 'code': 'analysis_tolerance_review',
                'message': '声明比例落在容差内但不等于计算显示值，需人工确认容差用途。',
                'computed': str(result), 'displayed': str(shown), 'declared': str(value),
                'tolerance': str(tolerance)}, [numerator, denominator, shown], [value]
    return {'status': 'pass' if ok else 'fail', 'code': 'analysis_ratio',
            'computed': str(result), 'displayed': str(shown), 'declared': str(value),
            'scale': str(scale), 'decimals': decimals, 'tolerance': str(tolerance),
            'scope': scopes[0]}, [numerator, denominator, shown], []


from audit_coverage import copy_coverage

def audit_copy(deck):
    findings = []
    analysis_results = []
    checks = {'visible_text_objects': 0, 'contract_pages': 0, 'claims': 0,
              'evidence_refs': 0, 'numeric_tokens': 0, 'protected_facts': 0, 'support_objects': 0, 'analysis': 0}
    pages = deck.get('pages', [])
    sources = deck.get('sources', {})

    def finding(level, code, page, object_id, message, **extra):
        findings.append({'severity': level, 'code': code, 'page_id': page,
                         'object_id': object_id, 'message': message, **extra})

    for page in pages:
        pid = page.get('id', '')
        records = visible_texts(page)
        checks['visible_text_objects'] += len(records)
        for rec in records:
            for code, pattern, why in _LOW_INFO:
                match = pattern.search(rec['text'])
                if match:
                    finding('review', code, pid, rec['object_id'], why, trigger=match.group(0))
        contract = page.get('content_contract')
        if contract is None:
            for rec in records:
                match = _CAUSAL.search(rec['text'])
                if match:
                    finding('review', 'undeclared_reasoning', pid, rec['object_id'],
                            '可见文字包含因果表述，但此页未声明主张证据。需要人工核对，不能据此自动增强或删除结论。', trigger=match.group(0))
            continue
        checks['contract_pages'] += 1
        if not isinstance(contract, dict):
            finding('fail', 'invalid_contract', pid, '', 'content_contract必须为对象。')
            continue
        notes = _normalized(page.get('notes', ''))
        facts = contract.get('protected_facts', [])
        if not isinstance(facts, list):
            finding('fail', 'invalid_protected_facts', pid, '', 'protected_facts必须为数组。')
            facts = []
        for fact in facts:
            checks['protected_facts'] += 1
            if not isinstance(fact, dict) or not str(fact.get('text', '')).strip():
                finding('fail', 'invalid_protected_fact', pid, '', 'protected_facts需要非空text。')
                continue
            if fact.get('placement', 'visible') != 'visible':
                finding('fail', 'unsupported_placement', pid, '', '目前仅支持placement:visible，避免把备注冒充可见条件。')
                continue
            wanted = _normalized(fact['text'])
            candidates = records
            if fact.get('object_id'):
                candidates = [r for r in records if fact['object_id'] in r['aliases']]
            if not any(wanted in _normalized(r['text']) for r in candidates):
                code = 'qualification_only_in_notes' if wanted in notes else 'missing_visible_qualification'
                finding('fail', code, pid, fact.get('object_id', ''),
                        '必要条件没有出现在可见正文中。', protected_text=fact['text'])
        claims = contract.get('claims', [])
        if not isinstance(claims, list):
            finding('fail', 'invalid_claims', pid, '', 'claims必须为数组。')
            claims = []
        for claim in claims:
            checks['claims'] += 1
            if not isinstance(claim, dict):
                finding('fail', 'invalid_claim', pid, '', 'claim必须为对象。')
                continue
            oid = claim.get('object_id', '')
            text = str(claim.get('text', ''))
            candidates = [r for r in records if oid in r['aliases']] if oid else [r for r in records if text and _normalized(text) == _normalized(r['text'])]
            if len(candidates) != 1:
                finding('fail', 'claim_target_not_unique', pid, oid,
                        'claim必须唯一对应一个可见文字对象，不能只引用页面元数据或备注。', matches=len(candidates))
                continue
            rec = candidates[0]
            if not text:
                text = rec['text']
            elif _normalized(text) != _normalized(rec['text']):
                finding('fail', 'claim_text_changed', pid, oid, '声明的主张与可见文字不一致。', declared=text, visible=rec['text'])
                continue
            support_refs = claim.get('support_objects', [])
            if not isinstance(support_refs, list):
                finding('fail', 'invalid_support_objects', pid, oid, 'support_objects必须为对象ID数组。')
                support_refs = []
            support_index = _support_objects(page)
            for support_id in support_refs:
                checks['support_objects'] += 1
                if not isinstance(support_id, str) or not support_id.strip():
                    finding('fail', 'invalid_support_object', pid, oid, '支持对象ID必须为非空字符串。')
                    continue
                matches = [r for r in support_index if support_id in r['aliases']]
                if len(matches) != 1:
                    finding('fail', 'support_object_not_unique', pid, oid,
                            '支持对象必须唯一对应本页可见内容；备注和元数据不计为可见对象。',
                            support_object=support_id, matches=len(matches))
                    continue
                support = matches[0]
                if support['object_id'] == rec['object_id'] and support['component_id'] == rec['component_id']:
                    finding('fail', 'support_object_is_claim', pid, oid,
                            '主张不能把自身声明为支持对象。', support_object=support_id)
                elif not support['nonempty']:
                    finding('fail', 'support_object_empty', pid, oid,
                            '支持对象为空、无数据或显式透明，不能算作可达的可见证据。', support_object=support_id)
            refs = claim.get('evidence_refs', [])
            supported = []
            valid_refs = 0
            if not isinstance(refs, list):
                finding('fail', 'invalid_evidence_refs', pid, oid, 'evidence_refs必须为数组。')
                refs = []
            for ref in refs:
                checks['evidence_refs'] += 1
                if not isinstance(ref, dict):
                    finding('fail', 'invalid_evidence_ref', pid, oid, 'evidence_ref必须为对象。')
                    continue
                sid = ref.get('source_id')
                try:
                    if sid not in sources:
                        raise ValueError('source_id not found: ' + str(sid))
                    value = resolve_path(sources[sid], ref.get('path', ''))
                    scale = Decimal(str(ref.get('scale', 1)))
                    if not scale.is_finite() or scale == 0:
                        raise ValueError('evidence scale must be finite and nonzero')
                except (ValueError, InvalidOperation, TypeError) as exc:
                    finding('fail', 'broken_evidence_ref', pid, oid, str(exc), evidence_ref=ref)
                    continue
                valid_refs += 1
                supported.extend(n * scale for n in _numbers(value))
                if 'quote' in ref and not any(_normalized(ref['quote']) in _normalized(s) for s in _strings(value)):
                    finding('fail', 'quote_not_in_source', pid, oid,
                            '声明引文没有在指定来源段落中找到。', quote=ref['quote'], evidence_ref=ref)
            pending_analysis_numbers = []
            analyses = claim.get('analysis', [])
            if not isinstance(analyses, list):
                finding('fail', 'invalid_analysis', pid, oid, 'analysis必须为数组。')
                analyses = []
            for index, analysis in enumerate(analyses):
                checks['analysis'] += 1
                try:
                    result, numbers, pending = _analysis_check(analysis, sources)
                    valid_refs += 1
                    supported.extend(numbers)
                    pending_analysis_numbers.extend(pending)
                except (ValueError, TypeError, KeyError, DecimalException, OverflowError) as exc:
                    result = {'status': 'fail', 'code': 'invalid_analysis', 'message': str(exc)}
                analysis_results.append({'page_id': pid, 'object_id': oid, 'index': index, **result})
                if result['status'] != 'pass':
                    finding(result['status'], result['code'], pid, oid,
                            result.get('message', '声明的数值关系与引用值矛盾。'), analysis_index=index)
            try:
                derived_verified, derived = _binding_support(deck, pid, rec, text)
                supported.extend(derived)
            except (ValueError, KeyError, TypeError) as exc:
                finding('fail', 'binding_support_invalid', pid, oid,
                        '无法复算绑定派生值：' + str(exc))
                derived_verified, derived = False, []
            if not valid_refs and not derived_verified:
                finding('fail', 'claim_without_evidence', pid, oid, '已声明主张缺少有效来源或可复算绑定。')
            tokens = _NUMBER.findall(text)
            checks['numeric_tokens'] += len(tokens)
            pending_tokens = [token for token in tokens if not _matches_number(token, supported)
                              and _matches_number(token, pending_analysis_numbers)]
            if pending_tokens:
                finding('review', 'analysis_numeric_review', pid, oid,
                        '口径或容差声明待确认，声明比例仍未验证；保留人工数字核对，不作为supported。', tokens=pending_tokens)
            unsupported = [token for token in tokens if not _matches_number(token, supported)
                           and not _matches_number(token, pending_analysis_numbers)]
            if unsupported and not claim.get('check_numbers', True):
                finding('review', 'manual_numeric_review', pid, oid, '已显式关闭此主张的数字自动核对，不能计为数值已验证。', tokens=unsupported)
            if unsupported and claim.get('check_numbers', True):
                finding('fail', 'unsupported_claim_numbers', pid, oid,
                        '可见数字未得到所引结构或可复算绑定支持。单位换算需在引用中显式声明scale。', tokens=unsupported)
            if claim.get('kind') in ('causal', 'inference') or _CAUSAL.search(text):
                finding('review', 'reasoning_requires_review', pid, oid,
                        '数值和引用一致不等于因果或推断成立。需要读者核对论证、样本与适用范围。')

    status = 'fail' if any(f['severity'] == 'fail' for f in findings) else 'review' if findings else 'pass'
    return {'coverage': copy_coverage(deck), 'schema': SCHEMA, 'status': status,
            'contract_status': 'checked' if checks['contract_pages'] else 'not_requested',
            'findings': findings, 'checks': checks, 'analysis_results': analysis_results,
            'limitations': ['analysis仅验证显式声明的运算；未自动绑定文案语义，需人工确认关系与可见主张相符。scope一致仅检查声明，不证明真实业务口径相同。',
                            '仅核对声明的来源、数字与可见限定，不证明来源本身真实或完整。',
                            '支持对象检查仅保证本页唯一可达且非空，不证明对象与主张的支持关系。',
                            '不能自动判断标题蕴含、信息增量、因果成立、自然文案或审美。',
                            'review是人工核对提示；模块不自动删除、重写或增强结论。']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    parser.add_argument('--out')
    args = parser.parse_args()
    report = audit_copy(json.loads(Path(args.input).read_text(encoding='utf-8-sig')))
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding='utf-8')
    print(text)
    return 1 if report['status'] == 'fail' else 0


if __name__ == '__main__':
    raise SystemExit(main())
