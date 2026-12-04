"""Read-only MCP stdio: search curated deck references and open local slide previews."""
import argparse,base64,json,sys
from pathlib import Path
from jee_ppt_catalog import read_catalog,card_public,search_catalog
import re
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--project',type=Path,required=True);ap.add_argument('--include-private',action='store_true');a=ap.parse_args()
 root=a.project.resolve()
 def within(p):
  q=(root/p).resolve()
  if not q.is_relative_to(root):raise ValueError('Path outside project')
  return q
 def load():
  m=json.loads(within('studio-project.json').read_text('utf-8-sig'));assert m['schema']=='jee-ppt-studio/v1';return m
 def desc(x):
  return card_public(x)
 def result(v,image=None):
  c=[{'type':'text','text':json.dumps(v,ensure_ascii=False)}]
  if image:
   raw=image.read_bytes()
   if len(raw)>3_000_000:raise ValueError('Preview above 3 MB; use the Studio preview')
   c += [{'type':'image','mimeType':'image/png','data':base64.b64encode(raw).decode()}]
  return {'content':c}
 ann={'readOnlyHint':True,'destructiveHint':False,'openWorldHint':False}
 def tool(name,description,fields,req=[]):
  return dict(name=name,description=description,annotations=ann,inputSchema=dict(type='object',properties=fields,required=req,additionalProperties=False))
 string={'type':'string'}
 ls=[
  tool('search_slides','Search presentation-specific sources and slides by query, industry, style, and page purpose. This searches the configured project catalog, not external sites.',{**{k:string for k in ('query','topic','style','purpose')},'offset':{'type':'integer','minimum':0}}),
  tool('get_slide_reference','Get reference metadata and a genuine PNG when the project has a registered local render. Public gallery results return links only.',{'id':string,'page':{'type':'integer','minimum':1,'maximum':99}},['id']),
  tool('list_deck_pages','List the available local pages of a deck registered via a reference item.',{'id':string},['id'])]
 def run(name,kw):
  m=load(); catalogue=read_catalog(root,m,include_private=a.include_private)
  cards={x['id']:x for x in catalogue['sources'] if x.get('domain')=='presentation'}
  if name=='search_slides':
   matches=search_catalog(cards.values(),kw)
   offset=kw.get('offset',0)
   if type(offset)!=int or offset<0:raise ValueError('Invalid offset')
   return result({'matches':[desc(x) for x in matches[offset:offset+30]],'total':len(matches),'next_offset':offset+30 if len(matches)>offset+30 else None})
  item=cards.get(kw.get('id'))
  if not item:raise ValueError('Unknown or unavailable reference')
  data=desc(item)
  if not item.get('thumb'):return result({'reference':data,'preview':'Open the original link; no indexed page images'})
  deck,k=item['thumb']; private=catalogue['previews'].get(deck)
  if private:
   if not re.fullmatch('[a-z0-9-]+',private['prefix']):raise ValueError('Invalid preview prefix')
   folder=within(private['folder']); prefix=private['prefix']; pages=[x for x in private['pages'] if (folder/f'{prefix}{x}.png').is_file()]
  else:
   v=next(x for x in m['versions'] if x['id']==deck)
   folder=within(v['renders']);prefix='office-'; pages=sorted(int(x.stem.split('-')[1]) for x in folder.glob('office-*.png') if re.fullmatch(r'office-[1-9][0-9]?',x.stem))
  if name=='list_deck_pages':return result({'reference':data,'available_pages':pages})
  n=kw.get('page',k)
  if not isinstance(n,int) or isinstance(n,bool) or n not in pages:raise ValueError('Page not registered')
  q=(folder/f'{prefix}{n}.png').resolve()
  if not q.is_relative_to(root):raise ValueError('Invalid preview')
  return result({'reference':data,'page':n,'available_pages':pages},q)
 for raw in sys.stdin.buffer:
  if len(raw)>100000:continue
  try: req=json.loads(raw)
  except ValueError:continue
  if not isinstance(req,dict) or 'id' not in req:continue
  id=req['id']; method=req.get('method'); p=req.get('params') or {}
  r={'jsonrpc':'2.0','id':id}
  try:
   if method=='initialize':
    protocol=p.get('protocolVersion'); protocol=protocol if protocol in ('2024-11-05','2025-03-26','2025-06-18','2025-11-25') else '2025-11-25'
    value={'protocolVersion':protocol,'capabilities':{'tools':{}},'serverInfo':{'name':'jee-ppt-inspiration','version':'0.2.0'}}
   elif method=='ping':value={}
   elif method=='tools/list':value={'tools':ls}
   elif method=='tools/call':
    n=p.get('name')
    if n not in {x['name'] for x in ls}:r['error']={'code':-32602,'message':'Unknown tool'};value=None
    else:
     try:value=run(n,p.get('arguments') or {})
     except Exception as err:value={'isError':True,'content':[{'type':'text','text':str(err)}]}
   else:r['error']={'code':-32601,'message':'Method not found'};value=None
   if 'error' not in r:r['result']=value
  except Exception as err:r['error']={'code':-32603,'message':str(err)}
  sys.stdout.buffer.write(json.dumps(r,ensure_ascii=False).encode()+b'\n');sys.stdout.buffer.flush()
if __name__=='__main__':main()

