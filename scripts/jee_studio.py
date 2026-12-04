from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from threading import Lock,Thread
from jee_ppt_catalog import read_catalog,card_public,search_catalog
from urllib.parse import parse_qs, urlsplit
import argparse,copy,hashlib,json,os,re,secrets,subprocess,sys,time
def read(p):return json.loads(p.read_text('utf-8-sig'))
def dump(p,obj):
 tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,p)
def flatten(p):return [o for c in p.get('components',[]) for o in c.get('ops',[])]

SOURCE_SCOPE_LABELS = {
    'private': '内部资料',
    'public': '公开资料',
    'concept': '概念示意',
    'demo': '模拟数据',
}

def page_source_label(page, sources):
    scopes = []
    for source_id in page.get('source_ids', []):
        fallback = 'demo' if source_id == 'demo' else None
        scope = sources.get(source_id, {}).get('scope', fallback)
        label = SOURCE_SCOPE_LABELS.get(scope, '来源未分类')
        if label not in scopes:
            scopes.append(label)
    return ' / '.join(scopes) if scopes else '来源未分类'

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--port',type=int,default=8769);ap.add_argument('--skill-root');ap.add_argument('--init-source');ap.add_argument('--init-renders',default='deliver');ap.add_argument('--title');a=ap.parse_args()
 root=Path(a.project).resolve();skill=Path(a.skill_root).resolve() if a.skill_root else Path(__file__).resolve().parents[1]
 home=Path(__file__).resolve().parent; html=home/'studio.html' if (home/'studio.html').exists() else skill/'assets/jee-studio.html'
 manifest=root/'studio-project.json'
 if a.init_source:
  if manifest.exists():raise ValueError('项目已存在，未覆盖配置')
  if not (root/a.init_source).resolve().is_relative_to(root) or not (root/a.init_renders).resolve().is_relative_to(root):raise ValueError('请使用项目目录内的母稿和输出位置')
  d=read(root/a.init_source)
  collection=read(skill/'assets/inspiration-sources.json')
  refs=[]
  for item in collection.get('sources',[]):
   if not re.fullmatch('https://[^\\s]+',item.get('url','')):continue
   labels=item.get('tags',[]);ks=item.get('kinds',[])
   refs.append(dict(id=item['id'],title=item['name'],topic='通用',style='来源索引',purpose=' / '.join(ks) or '研究',kind='公开原站',domain=('presentation' if set(ks).intersection(('ppt','report','chart')) else 'web'),desc=item.get('strength',''),url=item['url'],tags=labels))
  dump(manifest,dict(schema='jee-ppt-studio/v1',title=a.title or d.get('title','Jee PPT'),active='draft',brief='填写受众、用途、交付要求和视觉方向。',stages=['需求','灵感','大纲','视觉方向','预览','审稿','导出'],versions=[dict(id='draft',label='当前母稿',desc='从项目现有结构化母稿开始',source=a.init_source,renders=a.init_renders)],sources=refs))
  seed=skill/'assets/studio-free-public.json'
  if seed.is_file() and not (root/'studio-free-public.json').exists():dump(root/'studio-free-public.json',read(seed))
 mf=read(manifest); assert mf.get('schema')=='jee-ppt-studio/v1'
 def catalog():return read_catalog(root,mf,include_private=True)
 def within(val):
  path=(root/val).resolve()
  if not path.is_relative_to(root):raise ValueError('项目路径不合法')
  return path
 versions={v['id']:v for v in mf['versions']}
 if not all(re.fullmatch('[a-z0-9-]+',k) for k in versions):raise ValueError('版本编号不合法')
 mode=mf['active']; fresh=read(within(versions[mode]['source']))
 statepath=root/f'studio-state-{a.port}.json'; state=read(statepath) if statepath.exists() else {'brief':mf['brief'],'direction':mode,'references':[],'private_refs':[],'revs':0,'titles':{},'comments':{},'approval':{},'history':[]}
 job={}; lock=Lock(); token=secrets.token_urlsafe(28); origin=f'http://127.0.0.1:{a.port}'
 def version_source(k):return read(within(versions[k]['source']))
 def report(k):return within(versions[k]['renders'])
 def visible_source():
  v=state['direction']; source=within(versions[v]['source']); raw=source.read_bytes()
  stamp=hashlib.sha256(raw).hexdigest(); previous=state.get('source_stamp')
  if previous and stamp!=previous:
   invalidate();state['titles']={};state['source_stamp']=stamp;state['needs_render']=True;log('母稿更新，旧实渲和确认已过期')
  else:state['source_stamp']=stamp
  return json.loads(raw.decode('utf-8-sig'))
 def current_folder():
  if job.get('status')=='done' and job.get('revision')==state['revs'] and job.get('version')==state['direction']: return within(job['folder'])
  generated=root/f"studio-render-{a.port}-{state['revs']}"
  if (generated/'office-render.json').is_file():
   check=read(generated/'office-render.json')
   if check.get('status')=='rendered_saved_reopened' and not any(p.get('top_level_overflow') for p in check.get('pages',[])): return generated
  if not state['titles'] and not state.get('needs_render'):return report(state['direction'])
  return None
 def info():
  d=visible_source(); folder=current_folder(); check=read(folder/'office-render.json') if folder and (folder/'office-render.json').is_file() else None
  active=state['direction']
  return {'project':mf['title'],'versions':[{k:v[k] for k in ('id','label','desc','reference_only') if k in v} for v in versions.values()],'stages':mf['stages'],'sources':[card_public(x) for x in catalog()['sources']],'state':state,'pages':[{'id':p['id'],'title':state['titles'].get(p['id'],p['title']),'origin':p['title'],'scope':page_source_label(p,d.get('sources',{}))} for p in d['pages']],'job':job,'renderReady':bool(check and not any(x.get('top_level_overflow') for x in check.get('pages',[]))),'exportAllowed':bool(check and not any(x.get('top_level_overflow') for x in check.get('pages',[])) and all(state['approval'].get(p['id'])==state['revs'] for p in d['pages'])),'active':active}
 def log(txt):
  state['history'].append({'at':time.strftime('%H:%M:%S'),'detail':txt});state['history']=state['history'][-30:]
  dump(statepath,state)
 def invalidate():
  state['revs']+=1;state['approval']={}
 def worker(src,folder,revs,ver):
  try:
   script=skill/'scripts/produce.py'
   done=subprocess.run([sys.executable,str(script),str(src),'--out',str(folder),'--render-office'],cwd=root,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=420)
   status=read(folder/'office-render.json') if (folder/'office-render.json').exists() else {}
   bad=[p['index'] for p in status.get('pages',[]) if p.get('top_level_overflow')]
   with lock:
    if done.returncode or status.get('status')!='rendered_saved_reopened' or bad:
     job.update(status='failed',message=(f'页面文字溢出：{bad}' if bad else (done.stderr or done.stdout or '未生成 PowerPoint 验收报告')[-1800:]));log('渲染未通过')
    else:job.update(status='done',message='已生成并复开 PowerPoint，未检测到文字溢出。');log('PowerPoint 渲染通过')
  except Exception as exc:
   with lock:job.update(status='failed',message=str(exc));log('渲染失败')
 class Handler(BaseHTTPRequestHandler):
  def out(self,body,typ='application/json; charset=utf-8',code=200,attachment=None):
   if isinstance(body,dict):body=json.dumps(body,ensure_ascii=False).encode()
   self.send_response(code);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(body)));self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-store')
   self.send_header('Referrer-Policy','no-referrer')
   if attachment:self.send_header('Content-Disposition','attachment; filename="'+attachment+'"')
   self.end_headers();self.wfile.write(body)
  def allowed(self):return self.headers.get('Host')==f'127.0.0.1:{a.port}'
  def do_GET(self):
   if not self.allowed():self.out({'error':'仅供本机浏览器使用'},code=403);return
   try:
    if self.path=='/':self.out(html.read_text('utf8').replace('__STUDIO_TOKEN__',token).encode(),'text/html; charset=utf-8');return
    if self.path=='/api/state':
     with lock:self.out(info())
     return
    u=urlsplit(self.path)
    if u.path=='/api/inspiration':
     if len(u.query)>1600:raise ValueError('搜索词太长')
     filters={k:v[-1] for k,v in parse_qs(u.query,max_num_fields=4).items() if k in ('query','topic','style','purpose')}
     with lock:self.out({'matches':[card_public(x) for x in search_catalog(catalog()['sources'],filters)]})
     return
    m=re.fullmatch(r'/preview/([a-z0-9-]+)/([1-9][0-9]?)',self.path)
    if m:
     v,k=m.groups()
     with lock:
      if v=='current':visible_source()
      series=catalog()['previews'].get(v)
      if series and (int(k) not in series.get('pages',[]) or not re.fullmatch(r'[a-z0-9-]+',series.get('prefix',''))):raise ValueError('该参考页未登记')
      f=current_folder() if v=='current' else (within(series['folder']) if series else report(v))
     if not f:raise ValueError('该版本尚未渲染')
     path=f/(f'{series["prefix"]}{int(k)}.png' if series else f'office-{int(k)}.png')
     self.out(path.read_bytes(),'image/png');return
    if self.path=='/export/review':
     with lock:
      now=info()
      pending=[{'page_id':p['id'],'title':p['title'],'feedback':state['comments'][p['id']]} for p in now['pages'] if p['id'] in state['comments']]
      hand=dict(project=mf['title'],revision=state['revs'],direction=state['direction'],brief=state['brief'],references=[card_public(r) for r in catalog()['sources'] if r['id'] in state['references']],pages=now['pages'],pending_review=pending)
     self.out(json.dumps(hand,ensure_ascii=False,indent=2).encode(),attachment='Jee-PPT-review.json');return
    if self.path in ('/export/pptx','/export/html'):
     with lock:
      if not info()['exportAllowed']:raise ValueError('逐页确认当前版本后才能导出')
      f=current_folder()
     ppt=self.path.endswith('pptx'); name='office-final.pptx' if ppt else 'index.html'
     self.out((f/name).read_bytes(),'application/vnd.openxmlformats-officedocument.presentationml.presentation' if ppt else 'text/html; charset=utf-8',attachment=('Jee-PPT.pptx' if ppt else 'Jee-PPT.html'));return
    raise ValueError('页面不存在')
   except (ValueError,KeyError,FileNotFoundError) as exc:self.out({'error':str(exc)},code=404)
  def do_POST(self):
   if not self.allowed() or self.headers.get('Origin')!=origin or not secrets.compare_digest(self.headers.get('X-Studio-Token',''),token):
    self.out({'error':'请从工作台提交'},code=403);return
   try:
    size=int(self.headers.get('Content-Length','0'))
    if self.path!='/api/action' or not 0<size<=20000:raise ValueError('请求格式或长度不对')
    op=json.loads(self.rfile.read(size))
    with lock:
     d=visible_source(); ids={p['id']:p for p in d['pages']}
     key=op.get('action'); pid=op.get('page'); val=op.get('value','')
     if key=='brief':
      if not isinstance(val,str) or not val.strip() or len(val)>2400:raise ValueError('写 1 至 2400 字的需求')
      state['brief']=val.strip();log('已保存项目需求')
     elif key=='reference':
      if val not in {r['id'] for r in catalog()['sources']}:raise ValueError('参考不存在')
      ids0=set(state['references']);ids0.symmetric_difference_update({val});state['references']=sorted(ids0);log('已更新参考选集')
     elif key=='direction':
      if val not in versions or (versions[val].get('reference_only') and val!=state['direction']):raise ValueError('此版本只作对照')
      if val!=state['direction']:state['direction']=val;state['titles']={};state.pop('source_stamp',None);state['needs_render']=False;invalidate();log('已切换生产版本')
     elif key=='title':
      if pid not in ids or not isinstance(val,str) or not val.strip() or len(val)>45:raise ValueError('标题需为 1 至 45 字')
      p=ids[pid]; matches=[o for o in flatten(p) if o.get('text')==p['title']]
      if len(matches)!=1:raise ValueError('该页标题有独立设计，请让 Agent 修改母稿')
      if val==p['title']:state['titles'].pop(pid,None)
      else:state['titles'][pid]=val.strip()
      invalidate();log('已保存大纲标题；需重渲染')
     elif key=='comment':
      if pid not in ids or not isinstance(val,str) or len(val)>1200:raise ValueError('批注最长 1200 字')
      if val.strip():state['comments'][pid]=val.strip()
      else:state['comments'].pop(pid,None)
      state['approval'].pop(pid,None);log('已保存逐页批注')
     elif key=='approve':
      if pid not in ids or not current_folder() or pid in state['comments']:raise ValueError('需要当前实渲，并先处理本页批注')
      if state['approval'].get(pid)==state['revs']:state['approval'].pop(pid)
      else:state['approval'][pid]=state['revs']
      log('已更新逐页确认')
     elif key=='render':
      if job.get('status')=='running':raise ValueError('已有任务在渲染')
      rev=state['revs'];ver=state['direction']
      for pp in d['pages']:
       k=pp['id']
       if k in state['titles']:
        matches=[o for o in flatten(pp) if o.get('text')==pp['title']]
        if len(matches)!=1:raise ValueError('页面标题无法安全改写')
        matches[0]['text']=pp['title']=state['titles'][k]
      name=f'studio-render-{a.port}-{rev}'; folder=within(name); source=within(f'studio-source-{a.port}-{rev}.json')
      dump(source,d);job.clear();job.update(status='running',message='正在导出并逐页实渲',revision=rev,version=ver,folder=name);log('已开始生成与渲染')
      Thread(target=worker,args=(source,folder,rev,ver),daemon=True).start()
     else:raise ValueError('不支持此操作')
     self.out(info())
   except (ValueError,KeyError,TypeError,FileNotFoundError) as exc:self.out({'error':str(exc)},code=400)
 print(origin,flush=True);ThreadingHTTPServer(('127.0.0.1',a.port),Handler).serve_forever()
if __name__=='__main__':main()




