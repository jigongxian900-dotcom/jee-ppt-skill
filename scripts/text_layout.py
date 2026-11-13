"""Measure and wrap native slide text with real installed font glyph metrics.

This is a measured layout helper, not an Office rendering guarantee. It never
shrinks text or changes wording; unsupported fonts fail instead of substituting
silently. Source newlines and common number/unit groups remain intact.
"""
from pathlib import Path
import re
from PIL import ImageFont

_CLOSE=set('，。！？；：、）》】〕〉」』”’％%,.!?;:)]}')
_OPEN=set('（《【〔〈「『“‘([{')
_FONTS={'Microsoft YaHei':('msyh.ttc','msyhbd.ttc'),'微软雅黑':('msyh.ttc','msyhbd.ttc'),
        '华文中宋':('STZHONGS.TTF','STZHONGS.TTF'),'Arial':('arial.ttf','arialbd.ttf'),
        'Georgia':('georgia.ttf','georgiab.ttf')}

def font_file(font='Microsoft YaHei',bold=False):
    p=Path(font)
    if p.is_file():return p.resolve()
    if font not in _FONTS:raise ValueError('Provide an actual installed font path for '+font)
    p=Path('C:/Windows/Fonts')/_FONTS[font][bool(bold)]
    if not p.is_file():raise ValueError('Font unavailable: '+str(p))
    return p

def measure(text,size,font='Microsoft YaHei',bold=False):
    if isinstance(size,bool) or not isinstance(size,(int,float)) or size<=0:raise ValueError('Positive pixel size required')
    f=ImageFont.truetype(str(font_file(font,bold)),max(1,round(size*4)))
    return f.getlength(str(text))/4

def wrap(text,width,size,font='Microsoft YaHei',bold=False):
    if width<=0:raise ValueError('Positive text width required')
    result=[]
    # Keep Latin words, amounts and an immediately adjacent unit together.
    pattern=r'[A-Za-z][A-Za-z0-9_./%-]*|[+-]?\d[\d,.]*(?:%|％|pp|万元|亿元|万杯|万件|元|家|杯|件|单|天|月|年)?|.'
    for para in str(text).split('\n'):
        tokens=re.findall(pattern,para)
        if not tokens:result.append('');continue
        line=''
        for token in tokens:
            if measure(token,size,font,bold)>width:raise ValueError('Unbreakable token exceeds text width: '+token)
            if line and measure(line+token,size,font,bold)>width:
                if token[0] in _CLOSE:
                    # Move the preceding token with punctuation, instead of a
                    # punctuation mark opening the next line.
                    prev=re.findall(pattern,line)[-1];line=line[:-len(prev)]
                    if line:result.append(line.rstrip())
                    line=prev+token
                else:
                    if line[-1] in _OPEN:
                        opening=line[-1];line=line[:-1]
                        if line:result.append(line.rstrip())
                        line=opening+token
                    else:result.append(line.rstrip());line=token.lstrip()
            else:line+=token
        if line:result.append(line.rstrip())
    if any(measure(line,size,font,bold)>width+.1 for line in result):raise ValueError('Punctuation-safe wrapping needs a wider box')
    return result

def layout(text,width,height,size,font='Microsoft YaHei',bold=False,line_height=1.35):
    lines=wrap(text,width,size,font,bold);needed=len(lines)*size*line_height
    if needed>height+.1:raise ValueError(f'Text requires {needed:.1f}px; only {height}px declared')
    return {'text':'\n'.join(lines),'lines':lines,'measured_widths':[measure(s,size,font,bold) for s in lines],
            'height_required':needed,'font_path':str(font_file(font,bold)),
            'basis':'Pillow glyph advance at 4x pixel size; actual Office render still required','source_text_unchanged':''.join(lines).replace(' ','')==str(text).replace('\n','').replace(' ','')}
