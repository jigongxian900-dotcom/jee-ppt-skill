"""Opt-in native bar/column chart typography adapter. Never overwrites source/output.

Validation uses explicit exceptions (also under python -O). Publication is an
atomic, no-clobber hard link from a validated temporary file in the target folder.
Windows can also publish by a same-directory, non-replacing rename when
hard links are denied. Never apply that fallback on POSIX.
"""
import io,zipfile,hashlib,json,re,os,tempfile
from pathlib import Path
from lxml import etree as E
N={'c':'http://schemas.openxmlformats.org/drawingml/2006/chart','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
class ThemeError(ValueError):pass

def _chart_name(name):return re.fullmatch(r'ppt/charts/chart\d+\.xml',name) is not None

def _parse(raw):return E.fromstring(raw,E.XMLParser(resolve_entities=False,no_network=True))

def _protected(root):
 return [E.tostring(x) for x in root.xpath('//c:numRef|//c:strRef|//c:numLit|//c:strLit|//c:externalData',namespaces=N)]

def _style_chart(raw,font,axis_color):
 root=_parse(raw);before=_protected(root)
 kinds=[E.QName(x).localname for x in root.xpath('//c:plotArea/*',namespaces=N) if E.QName(x).localname.endswith('Chart')]
 if kinds!=['barChart']:raise ThemeError('Only single native bar/column plots are currently supported')
 for pr in root.xpath('//a:defRPr|//a:rPr|//a:endParaRPr',namespaces=N):
  for tag in ['latin','ea','cs']:
   e=pr.find('{'+N['a']+'}'+tag)
   if e is None:e=E.SubElement(pr,'{'+N['a']+'}'+tag)
   e.set('typeface',font)
 for ax in root.xpath('//c:catAx|//c:valAx|//c:dateAx',namespaces=N):
  sp=ax.find('{'+N['c']+'}spPr')
  if sp is None:
   sp=E.Element('{'+N['c']+'}spPr');following=next((n for n in ax if E.QName(n).localname in ('txPr','crossAx','crosses','crossesAt','extLst')),None)
   if following is None:ax.append(sp)
   else:ax.insert(ax.index(following),sp)
  ln=sp.find('{'+N['a']+'}ln')
  if ln is None:ln=E.SubElement(sp,'{'+N['a']+'}ln')
  ln.set('w','6350')
  for node in list(ln):
   if E.QName(node).localname in ('noFill','solidFill','gradFill','pattFill'):ln.remove(node)
  solid=E.Element('{'+N['a']+'}solidFill');color=E.SubElement(solid,'{'+N['a']+'}srgbClr');color.set('val',axis_color);ln.insert(0,solid)
 if before!=_protected(root):raise ThemeError('Chart data/reference changed during styling')
 return E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)

def _verify_package(source_bytes,temp,allowed):
 with zipfile.ZipFile(io.BytesIO(source_bytes)) as a,zipfile.ZipFile(temp) as b:
  an=a.namelist();bn=b.namelist()
  if len(an)!=len(set(an)) or len(bn)!=len(set(bn)):raise ThemeError('Duplicate ZIP members are unsupported')
  if set(an)!=set(bn):raise ThemeError('Package membership changed')
  changed=[]
  for n in an:
   old=a.read(n);new=b.read(n)
   if old!=new:
    changed.append(n)
    if n not in allowed:raise ThemeError('Non-chart part changed: '+n)
   if n in allowed and _protected(_parse(old))!=_protected(_parse(new)):
    raise ThemeError('Chart data/reference changed: '+n)
  if b.testzip() is not None:raise ThemeError('Output ZIP integrity failure')
 return changed

def style_native_charts(source,out,font='Microsoft YaHei',axis_color='CCD1D5'):
 source=Path(source);out=Path(out)
 if not isinstance(font,str) or not font.strip():raise ThemeError('Font must be nonempty')
 if not isinstance(axis_color,str) or not re.fullmatch(r'[0-9A-Fa-f]{6}',axis_color):raise ThemeError('Axis color must be six hex digits')
 if out.exists() or out.is_symlink() or source.resolve()==out.resolve():raise ThemeError('Output must be new; source is never overwritten')
 snapshot=source.read_bytes();source_hash=hashlib.sha256(snapshot).hexdigest();temp=None;published=False;warnings=[]
 try:
  with zipfile.ZipFile(io.BytesIO(snapshot)) as z:
   if len(z.namelist())!=len(set(z.namelist())):raise ThemeError('Duplicate ZIP members are unsupported')
   allowed={n for n in z.namelist() if _chart_name(n)}
   if not allowed:raise ThemeError('No supported native chart parts found')
   fd,name=tempfile.mkstemp(prefix='.native-chart-theme-',suffix='.pptx',dir=out.parent);os.close(fd);temp=Path(name)
   with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED) as w:
    for item in z.infolist():
     raw=z.read(item.filename);w.writestr(item,_style_chart(raw,font,axis_color) if item.filename in allowed else raw)
  changed=_verify_package(snapshot,temp,allowed)
  output_hash=hashlib.sha256(temp.read_bytes()).hexdigest()
  with temp.open('r+b') as f:os.fsync(f.fileno())
  # link is atomic and fails when destination appears concurrently.
  try:os.link(temp,out)
  except PermissionError as exc:
   # Windows rename (without replace) rejects a destination created by a rival.
   if os.name!='nt' or getattr(exc,'winerror',None)!=5:raise
   os.rename(temp,out)
  published=True
 except Exception as exc:
  if temp is not None:
   try:temp.unlink(missing_ok=True)
   except OSError as cleanup:raise ThemeError(f'{exc}; temporary cleanup failed: {temp}: {cleanup}') from exc
  raise
 else:
  try:temp.unlink(missing_ok=True)
  except OSError as exc:warnings.append(f'Output published; temporary cleanup failed: {temp}: {exc}')
 return {'charts':len(allowed),'changed_parts':changed,'nonchart_parts_byte_identical':True,'chart_data_and_workbook_refs_unchanged':True,'source_sha256':source_hash,'output_sha256':output_hash,'published':published,'warnings':warnings}

if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('source');ap.add_argument('out');ap.add_argument('--font',default='Microsoft YaHei');ap.add_argument('--axis-color',default='CCD1D5');a=ap.parse_args()
 print(json.dumps(style_native_charts(a.source,a.out,a.font,a.axis_color),ensure_ascii=False,indent=2))
