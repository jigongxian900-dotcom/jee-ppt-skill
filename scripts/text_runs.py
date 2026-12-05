"""Optional editable text runs and display typography."""
import re


def validated_text_effects(op):
    effects = op.get('text_effects', {})
    if not isinstance(effects, dict) or effects.keys() - {'tracking', 'outline', 'gradient'}:
        raise ValueError('text_effects supports tracking, outline and gradient')

    def valid_color(color):
        return isinstance(color, str) and re.fullmatch(r'#[0-9a-fA-F]{6}', color)

    tracking = effects.get('tracking', 0)
    if type(tracking) not in (int, float) or not -400000 / 75 <= tracking <= 400000 / 75:
        raise ValueError('text_effects.tracking must fit DrawingML text spacing in canvas pixels')
    if 'outline' in effects:
        outline = effects['outline']
        if not isinstance(outline, dict) or outline.keys() != {'width', 'color'}:
            raise ValueError('text_effects.outline requires width and color')
        width = outline['width']
        if type(width) not in (int, float) or not 0 < width <= 2112 or not valid_color(outline['color']):
            raise ValueError('text_effects.outline requires positive pixel width and #RRGGBB color')
    if 'gradient' in effects:
        stops = effects['gradient']
        if not isinstance(stops, list) or len(stops) != 2 or not all(map(valid_color, stops)):
            raise ValueError('text_effects.gradient requires two #RRGGBB colors')
        if 'runs' in op:
            raise ValueError('A gradient applies to plain text. Use separate text boxes for other text fills.')
    return effects


def validated_runs(o):
    if 'runs' not in o:
        return None
    if o.get('single_line') is not True:
        raise ValueError('text.runs requires single_line=true')
    text=o.get('text')
    runs=o['runs']
    if not isinstance(text,str) or any(ord(c)<32 or c in ('\u2028','\u2029') for c in text):
        raise ValueError('text.runs requires single-line canonical text')
    if not isinstance(runs,list) or not runs:
        raise ValueError('text.runs must be a nonempty list')
    for r in runs:
        if not isinstance(r,dict) or set(r)-{'text','color','bold','italic'}:
            raise ValueError('text.runs supports text/color/bold/italic only')
        if not isinstance(r.get('text'),str) or not r['text']:
            raise ValueError('text.runs text must be nonempty string')
        for k in ('bold','italic'):
            if k in r and not isinstance(r[k],bool):
                raise ValueError('text.runs '+k+' must be boolean')
        if 'color' in r and (not isinstance(r['color'],str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',r['color'])):
            raise ValueError('text.runs color must be #RRGGBB')
    if ''.join(r['text'] for r in runs)!=text:
        raise ValueError('text.runs concatenation must equal canonical text')
    return [{**{k:o.get(k,d) for k,d in [('color','#292929'),('bold',False),('italic',False)]},**r} for r in runs]
