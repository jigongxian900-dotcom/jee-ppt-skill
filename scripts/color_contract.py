"""Opt-in color checks for scoped presentation profiles. Never recolors source."""
from __future__ import annotations
import argparse,colorsys,json,math,re
from pathlib import Path
from palette import color_profile

HEX=re.compile(r'#[0-9A-Fa-f]{6}')

def hex_rgb(value):
    if not isinstance(value,str) or not HEX.fullmatch(value):raise ValueError('Expected #RRGGBB: '+str(value))
    return tuple(int(value[i:i+2],16)/255 for i in (1,3,5))

def hsv(value):
    h,s,v=colorsys.rgb_to_hsv(*hex_rgb(value));return {'hue_degrees':h*360,'saturation':s,'value':v,'model':'HSV/HSB, not HSL lightness'}

def luminance(value):
    rgb=hex_rgb(value) if isinstance(value,str) else value
    linear=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb]
    return .2126*linear[0]+.7152*linear[1]+.0722*linear[2]

def contrast_ratio(a,b):
    l1,l2=sorted([luminance(a),luminance(b)],reverse=True);return (l1+.05)/(l2+.05)

def contract_profile(contract):
    """Resolve explicit semantic colors without requiring a named sample palette."""
    if 'colors' not in contract:return color_profile(contract['profile'])
    colors=contract['colors']
    if not isinstance(colors,dict) or not all(k in colors for k in ('BG','TXT')):
        raise ValueError('colors requires semantic BG and TXT roles')
    if contract.get('profile'):raise ValueError('Choose semantic colors or a named example profile, not both')
    for key,value in colors.items():
        if key in ('RAMP','CAT'):
            if not isinstance(value,list):raise ValueError(key+' must be a color list')
            for c in value:hex_rgb(c)
        else:hex_rgb(value)
    return {'name':'custom-semantic','kind':'custom','BG':colors['BG'],'TXT':colors['TXT'],
            'MUT':colors.get('MUT',colors['TXT']),'DATA':colors.get('DATA',colors['TXT']),
            'TITLE':colors.get('TITLE',colors['TXT']),'ACCENT':colors.get('ACCENT'),
            'guidance':{'body_contrast_min':4.5},**colors}

def _blend(fg,bg,alpha):return tuple(alpha*a+(1-alpha)*b for a,b in zip(fg,bg))
def _box(op):
    if op.get('kind')=='path':
        points=op.get('points')
        if points is None:points=[(c[i],c[i+1]) for c in op.get('commands',[]) for i in range(1,len(c),2)]
        if not points:return None
        xs,ys=zip(*points);return min(xs),min(ys),max(xs)-min(xs),max(ys)-min(ys)
    if all(k in op for k in ('x','y','w','h')):return tuple(op[k] for k in ('x','y','w','h'))
    return None

def _overlap(a,b):return a[0]<b[0]+b[2] and b[0]<a[0]+a[2] and a[1]<b[1]+b[3] and b[1]<a[1]+a[3]
def _contains(a,b):return a[0]<=b[0] and a[1]<=b[1] and a[0]+a[2]>=b[0]+b[2] and a[1]+a[3]>=b[1]+b[3]

def _ops(page):
    for c in page.get('components',[]):
        if c['type']=='primitives':
            for o in c['ops']:yield {**o,'component_id':c['id']}
        elif c['type']=='image':yield {**c,'kind':'image','component_id':c['id']}
        elif c['type']=='chart':
            s=c['spec'];x,y=c.get('at',[0,0]);w=s.get('width',s.get('size',[1100,470])[0]);h=s.get('height',s.get('size',[1100,470])[1])
            if s.get('title'):yield {'id':c['id']+'-title','component_id':c['id'],'kind':'text','text':s['title'],'x':x,'y':y,'w':w,'h':40,'color':s.get('title_color','#292929'),'text_role':'title','size':s.get('title_size',18)*96/72}
            yield {'id':c['id']+'-labels','component_id':c['id'],'kind':'text','text':'[native chart labels]','x':x,'y':y,'w':w,'h':h,'color':s.get('label_color','#444444'),'text_role':'chart_label','size':s.get('axis_font_size',9)*96/72,'contrast_background':s.get('label_background',page.get('background','#FFFFFF')),'basis':'declared chart labels/background; actual plot label placement still needs render review'}

def _backgrounds(op,layers,base):
    if op.get('contrast_background') is not None:
        raw=op['contrast_background'];raw=raw if isinstance(raw,list) else [raw]
        if not raw:raise ValueError('contrast_background requires at least one color')
        return [hex_rgb(x) for x in raw],False,'explicit background declaration'
    box=_box(op);colors=[hex_rgb(base)];unknown=False;uncertain=False
    for layer in layers:
        lb=_box(layer)
        if not box or not lb or not _overlap(box,lb):continue
        if layer.get('kind')=='image':unknown=True;continue
        fill=layer.get('fill') if layer.get('kind')=='path' else layer.get('color')
        if not fill:continue
        alpha=layer.get('opacity',1);new=[_blend(hex_rgb(fill),c,alpha) for c in colors]
        if layer.get('kind')=='rect' and _contains(lb,box):
            colors=new
            if alpha==1:unknown=False;uncertain=False
        else:colors+=new;uncertain=True
    return colors,unknown,'possible flat backgrounds (path/partial coverage conservatively included)' if uncertain else 'opaque source geometry'

def audit_color(deck):
    defaults=deck.get('color_contract',{})
    if not defaults and not any(p.get('color_contract') for p in deck.get('pages',[])):
        return {'schema':'slide-master/color-check/v1','status':'not_requested','findings':[],'pages':[],'changed_source':False}
    from design_composition import expand_design
    deck=expand_design(deck)
    findings=[];pages=[];dark_ids=[];red_page_ids=[]
    def finding(level,code,pid,detail,**kw):findings.append({'severity':level,'code':code,'page_id':pid,'detail':detail,**kw})
    for p in deck['pages']:
        contract={**defaults,**p.get('color_contract',{})};pid=p['id']
        if not contract:continue
        try:
            profile=contract_profile(contract);bg=p.get('background',profile['BG']);hex_rgb(bg)
            body_min=float(contract.get('body_min_contrast',profile['guidance'].get('body_contrast_min',4.5)))
            if not 4.5<=body_min<=21:raise ValueError('body_min_contrast must be 4.5..21 for these profiles')
        except (ValueError,KeyError,TypeError) as e:finding('fail','invalid_color_contract',pid,str(e));continue
        mode=contract.get('mode','light');dark=mode=='dark';page_report={'page_id':pid,'profile':profile['name'],'mode':mode,'background_hsv':hsv(bg),'text_checks':[],'accent_source_objects':[],'source_area':'not measured; use analyze_render after real export'}
        if mode not in ('light','dark'):finding('fail','invalid_color_mode',pid,'mode must be light or dark')
        if profile['kind']=='red_gold':
            red_page_ids.append(pid);g=profile['guidance'];bs=hsv(bg)
            if dark:
                dark_ids.append(pid);role=contract.get('page_role',p.get('page_role',p.get('role','unknown')))
                if role not in g['dark_page_roles']:finding('review','dark_page_role',pid,'Deep red is reserved by this profile for cover/section/conclusion; confirm current role.',role=role)
                if bs['value']>.60:finding('review','dark_background_too_bright',pid,'Declared dark page has high HSV Value; inspect whether red overwhelms content.')
            elif bs['saturation']>.15+1e-9 or bs['value']<.92-1e-9:finding('review','light_background_outside_profile',pid,'This scoped red profile recommends HSV S<=0.15 and V>=0.92; not a universal PPT rule.',measured=bs)
            # Count hue families, not every tonal step of one red.
            colors=[profile['DATA']]+([profile['ACCENT']] if profile.get('ACCENT') and contract.get('accent_enabled',True) else [])
            bins=set(round(hsv(c)['hue_degrees']/30)%12 for c in colors if hsv(c)['saturation']>=.60)
            if len(bins)>1:finding('review','multiple_saturated_families',pid,'This red/gold profile intends one high-saturation hue family.')
        layers=[];used_hues=[]
        text_backgrounds=contract.get('text_backgrounds',{})
        if not isinstance(text_backgrounds,dict):finding('fail','invalid_text_backgrounds',pid,'text_backgrounds must map stable text object IDs to #RRGGBB colors');text_backgrounds={}
        for op in _ops(p):
            if op.get('id') in text_backgrounds:op={**op,'contrast_background':text_backgrounds[op['id']]}
            kind=op.get('kind');fill=op.get('fill') if kind=='path' else op.get('color') if kind in ('rect','dot') else None
            if fill:
                try:hex_rgb(fill)
                except ValueError as e:finding('fail','invalid_hex',pid,str(e),object_id=op.get('id'));continue
                if profile.get('ACCENT') and fill.upper()==profile['ACCENT'].upper():page_report['accent_source_objects'].append(op.get('id'))
                if op.get('color_role')!='data' and not op.get('data_ref') and hsv(fill)['saturation']>=.60:used_hues.append(hsv(fill)['hue_degrees'])
            if kind in ('rect','dot','path','image'):
                if kind=='image' or fill:layers.append(op)
                continue
            if kind!='text' or not str(op.get('text','')).strip() or op.get('opacity',1)==0:continue
            try:
                fg=hex_rgb(op.get('color','#1A1A1A'));backs,unknown,basis=_backgrounds(op,layers,bg)
                alpha=op.get('opacity',1)
                if not isinstance(alpha,(int,float)) or not math.isfinite(alpha) or not 0<=alpha<=1:raise ValueError('opacity must be 0..1')
                values=[contrast_ratio(_blend(fg,b,alpha),b) for b in backs]
            except (ValueError,TypeError) as e:finding('fail','invalid_hex_or_opacity',pid,str(e),object_id=op.get('id'));continue
            role=op.get('text_role',op.get('semantic_role','body'))
            threshold=3.0 if role in ('title','claim','headline','number','hero') and op.get('size',18)>=24 else body_min
            check={'object_id':op.get('id'),'role':role,'minimum_contrast':min(values),'required':threshold,'background_basis':op.get('basis',basis),'unknown_image_background':unknown}
            page_report['text_checks'].append(check)
            if op.get('color_role')!='data' and not op.get('data_ref') and hsv(op.get('color','#1A1A1A'))['saturation']>=.60:used_hues.append(hsv(op.get('color','#1A1A1A'))['hue_degrees'])
            if unknown:finding('review','unverified_image_text_contrast',pid,'Text overlaps an image; source colors cannot certify actual contrast. Declare a verified background or inspect the rendered region.',object_id=op.get('id'))
            elif min(values)+1e-12<threshold:
                level='review' if 'possible' in basis else 'fail'
                finding(level,'low_text_contrast',pid,'Text/background contrast is below the declared threshold.',object_id=op.get('id'),ratio=min(values),required=threshold,basis=basis)
        families=[]
        for hue in used_hues:
            if not any(min(abs(hue-h),360-abs(hue-h))<=25 for h in families):families.append(hue)
        page_report['source_saturated_hue_families']=families
        family_limit=profile['guidance'].get('high_saturation_families_max')
        if family_limit is not None and len(families)>family_limit:finding('review','source_saturation_competition',pid,'Layout/text use more high-saturation hue families than this profile recommends. Declared data/category colors are exempt.',hue_families=families)
        regions=contract.get('accent_regions')
        region_limit=contract.get('accent_max_regions',profile['guidance'].get('accent_max_regions'))
        if regions is not None:
            if not isinstance(regions,list) or any(not isinstance(b,list) or len(b)!=4 or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in b) or b[2]<=0 or b[3]<=0 for b in regions):finding('fail','invalid_accent_regions',pid,'accent_regions must be finite positive [x,y,w,h] boxes')
            elif any(b[0]<0 or b[1]<0 or b[0]+b[2]>deck['size'][0] or b[1]+b[3]>deck['size'][1] for b in regions):finding('fail','accent_region_outside_canvas',pid,'Declared accent regions must stay inside the canvas')
            elif region_limit is not None and len(regions)>region_limit:finding('review','too_many_accent_regions',pid,'Declared accent placements exceed this scoped profile guidance.',count=len(regions))
        elif page_report['accent_source_objects']:page_report['accent_region_check']='not declared; source objects are not the same as perceptual placements'
        pages.append(page_report)
    if red_page_ids and len(dark_ids)/max(1,len(deck['pages']))>1/3+1e-9:finding('review','dark_page_rhythm','', 'Deep-red pages exceed one third of this deck under the selected red profile.',dark_pages=dark_ids,total_pages=len(deck['pages']))
    status='fail' if any(f['severity']=='fail' for f in findings) else 'review' if findings else 'pass'
    return {'schema':'slide-master/color-check/v1','status':status,'findings':findings,'pages':pages,'changed_source':False,'limitations':['Contrast uses declared source colors and conservative flat-background candidates, not OCR or a full compositing renderer.','Area ratios and the three-placement rule are scoped design guidance. Source object counts do not establish visible color area or perceptual placements.','Red/blue editorial and categorical data are not globally prohibited by red/gold examples.'],'source':'https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html'}

def analyze_render(png,profile_name,tolerance=26):
    """Estimate visible solid-color families. Photos/gradients remain unclassified."""
    from PIL import Image
    if not isinstance(tolerance,(int,float)) or not math.isfinite(tolerance) or not 0<=tolerance<=255:raise ValueError('tolerance must be 0..255')
    profile=color_profile(profile_name);im=Image.open(png).convert('RGB');im.thumbnail((400,225),Image.Resampling.NEAREST)
    roles={'background':[profile['BG']],'theme':[profile['DATA'],profile['TITLE'],profile['DARK_BG']]+profile.get('RAMP',[]),'accent':[profile['ACCENT']] if profile.get('ACCENT') else [],'ink':[profile['TXT'],profile['MUT']]}
    if profile.get('SECONDARY'):roles['secondary']=[profile['SECONDARY']]
    anchors=[(role,tuple(round(x*255) for x in hex_rgb(c))) for role,colors in roles.items() for c in colors]
    counts={k:0 for k in roles};counts['unclassified']=0
    pixels=im.get_flattened_data() if hasattr(im,'get_flattened_data') else im.getdata()
    for px in pixels:
        role,dist=min(((role,sum((a-b)**2 for a,b in zip(px,c))) for role,c in anchors),key=lambda z:z[1])
        counts[role if dist<=tolerance*tolerance else 'unclassified']+=1
    total=im.width*im.height;fractions={k:v/total for k,v in counts.items()};warnings=[]
    if fractions['unclassified']>.15:warnings.append('Low palette-family coverage: do not infer a complete area budget from this image.')
    accent_max=profile['guidance'].get('accent_area',[None,None])[1]
    if accent_max is not None and fractions.get('accent',0)>accent_max:warnings.append('Accent-family estimate exceeds 10%; inspect scope and true placements.')
    if profile['kind']=='red_gold' and fractions.get('theme',0)>.30:warnings.append('Theme-family estimate exceeds 30%; inspect whether intentional deep-page emphasis is appropriate.')
    return {'schema':'slide-master/render-color-estimate/v1','profile':profile_name,'image':str(Path(png).resolve()),'fractions':fractions,'classified_coverage':1-fractions['unclassified'],'sample_size':[im.width,im.height],'rgb_distance_tolerance':tolerance,'status':'review' if warnings else 'measured','warnings':warnings,'precision':'estimate: RGB-nearest palette anchors after downsampling; not exact design area, perceptual saturation, semantic region count or photo analysis'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--out');ap.add_argument('--render',action='store_true');ap.add_argument('--profile',default='wine');a=ap.parse_args()
    r=analyze_render(a.input,a.profile) if a.render else audit_color(json.loads(Path(a.input).read_text(encoding='utf-8-sig')))
    text=json.dumps(r,ensure_ascii=False,indent=2)
    if a.out:Path(a.out).write_text(text,encoding='utf8')
    print(text);return 1 if r['status']=='fail' else 0
if __name__=='__main__':raise SystemExit(main())
