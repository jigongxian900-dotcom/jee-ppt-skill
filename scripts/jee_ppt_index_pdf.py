"""Import selected local PDF slides into Jee PPT Studio's read-only reference catalog."""
import argparse, json, re
from contextlib import closing
from pathlib import Path
from urllib.parse import urlparse

def save(path, value):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(path)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project',type=Path,required=True)
    p.add_argument('--spec',type=Path,required=True,help='JSON array with id, file, title, topic, style, purpose, desc, pages')
    a=p.parse_args()
    root=a.project.resolve()
    if not (root/'studio-project.json').is_file():p.error('Expected an existing studio project')
    import pypdfium2 as pdf
    rows=json.loads(a.spec.read_text('utf-8-sig'))
    if not isinstance(rows,list):p.error('Expected an array')
    output=root/'studio-free-sources.json'
    result=json.loads(output.read_text('utf-8-sig')) if output.exists() else {'sources':[],'private_previews':{},'open_previews':{}}
    for row in rows:
        deck=row['id']
        if not re.fullmatch(r'[a-z][a-z0-9-]{0,43}',deck):raise ValueError('Invalid id')
        mode=row.get('scope','private')
        if mode not in {'private','open'}:raise ValueError('Invalid scope')
        dst=(root/'inspiration-cache'/mode/deck).resolve()
        if not dst.is_relative_to(root):raise ValueError('Path outside project')
        if mode=='open':
            for f in ('url','license_url'):
                u=urlparse(row.get(f,''))
                if u.scheme!='https' or not u.hostname:raise ValueError('Open material requires source and license URL')
            if not all(row.get(f) for f in ('author','license')):raise ValueError('Open material requires attribution')
        reference=Path(row['file']).resolve()
        if reference.suffix.lower()!='.pdf':raise ValueError('Expected local PDF')
        with pdf.PdfDocument(reference) as doc:
            nums=sorted(set(row['pages']))
            if not nums or any(type(n)!=int or not 1<=n<=min(99,len(doc)) for n in nums):
                raise ValueError('Preview pages must exist and be between 1 and 99')
            dst.mkdir(parents=True,exist_ok=True)
            cards=[]
            for n in nums:
                with closing(doc[n-1]) as pg:
                    w,h=pg.get_size()
                    with closing(pg.render(scale=1152/max(w,h))) as bitmap:
                        bitmap.to_pil().convert('RGB').save(dst/f'page-{n}.png',optimize=True)
                    with closing(pg.get_textpage()) as txt:
                        keywords=' '.join(txt.get_text_range().split())[:1500]
                notes=row.get('page_notes',{}).get(str(n),{})
                card={k:row[k] for k in ('topic','style','purpose','desc')}
                card.update({k:notes[k] for k in ('purpose','desc') if k in notes})
                card.update(id=f'{deck}-p{n}',title=f"{row['title']} · {n:02}",domain='presentation',kind='本地参考' if mode=='private' else '开放许可原稿',thumb=[deck,n],scope=mode,_search=keywords)
                for k in ('url','author','license','license_url'):
                    if mode=='open' and k in row:card[k]=row[k]
                cards.append(card)
        result['sources']=[s for s in result['sources'] if s.get('thumb',[None])[0]!=deck]+cards
        result['open_previews'].pop(deck,None);result['private_previews'].pop(deck,None)
        result[f'{mode}_previews'][deck]={'folder':dst.relative_to(root).as_posix(),'prefix':'page-','pages':nums}
    save(output,result)
    print(f"{len(result['sources'])} slide cards indexed")

if __name__=='__main__':main()

