"""Compose the local slide library without network or paid backends."""
import json
import re

def read_catalog(root, m, include_private=False):
    side=root/'studio-free-sources.json'
    extra=json.loads(side.read_text('utf-8-sig')) if side.is_file() else {}
    pvt={**m.get('private_previews',{}),**extra.get('private_previews',{})}
    open_={**m.get('open_previews',{}),**extra.get('open_previews',{})}
    pub=root/'studio-free-public.json'
    links=json.loads(pub.read_text('utf-8-sig')) if pub.is_file() else []
    ranked=[*extra.get('sources',[]),*m.get('sources',[]),*links]
    # Public endpoints with paid tiers and website references never enter the default catalog.
    cards={}
    for x in ranked:
        thumb=x.get('thumb') or [None]
        if x['id']=='deck-gallery-mcp' or 'deck.gallery/mcp' in x.get('url','') or x.get('domain')!='presentation':continue
        if not include_private and (x.get('scope')=='private' or thumb[0] in pvt):continue
        cards.setdefault(x['id'],x)
    previews={**open_,**pvt} if include_private else open_
    return dict(sources=list(cards.values()),previews=previews)

def card_public(x):
    # Indexed deck body is used for matching only, not reproduced in a discovery result.
    return {k:v for k,v in x.items() if not k.startswith('_')}

def search_catalog(cards, kw):
    terms=re.findall(r'[\w%]+',str(kw.get('query','')).casefold())
    matches=[]
    for n,x in enumerate(cards):
        if any(kw.get(f) and str(kw[f]).casefold() not in str(x.get(f,'')).casefold() for f in ('topic','style','purpose')):continue
        title=' '.join(str(x.get(k,'')) for k in ('title','topic','purpose','style')).casefold()
        meta=json.dumps(card_public(x),ensure_ascii=False).casefold()
        body=x.get('_search','').casefold()
        if all(z in meta or z in body for z in terms):
            score=sum(5 if z in title else 2 if z in meta else 1 for z in terms)
            matches.append((-score,n,x))
    return [row[2] for row in sorted(matches,key=lambda row:row[:2])]

