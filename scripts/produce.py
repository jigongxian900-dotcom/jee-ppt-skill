"""Build a complete deck, optionally render/reopen in Office and create review UI.

This executes the actual route. Audit and review files never assert aesthetic
acceptance or fabricate user comments. PowerPoint is never quit by this tool.
"""
import argparse,json,subprocess,shutil,hashlib,uuid
from pathlib import Path
from tempfile import TemporaryDirectory
from build import build
from deck_review import build_review

_OFFICE=r'''param([string]$Source,[string]$Folder,[string]$Destination,[string]$PreviousHash)
$ErrorActionPreference='Stop'
function Read-PresentationHash([string]$FilePath) {
    $digest = [System.Security.Cryptography.SHA256]::Create()
    $file = [System.IO.File]::OpenRead($FilePath)
    try { return [BitConverter]::ToString($digest.ComputeHash($file)).Replace('-', '') }
    finally { $file.Dispose(); $digest.Dispose() }
}
$app=New-Object -ComObject PowerPoint.Application
$doc=$null
$result=[ordered]@{status='not_run';office_version=$app.Version;pages=@()}
try {
 $saved=Join-Path $Folder 'office-final.pptx'
 $doc=$app.Presentations.Open($Source,$true,$false,$false)
 $doc.SaveCopyAs($saved);$doc.Close();$doc=$null
 $doc=$app.Presentations.Open($saved,$true,$false,$false)
 $size=$doc.PageSetup
 $previewScale=1600/[Math]::Max($size.SlideWidth,$size.SlideHeight)
 $previewWidth=[int][Math]::Max(1,[Math]::Round($size.SlideWidth*$previewScale))
 $previewHeight=[int][Math]::Max(1,[Math]::Round($size.SlideHeight*$previewScale))
 foreach($i in 1..$doc.Slides.Count){
  $slide=$doc.Slides.Item($i)
  $slide.Export((Join-Path $Folder ('office-'+$i+'.png')),'PNG',$previewWidth,$previewHeight)
  $overflow=@()
  foreach($shape in $slide.Shapes){
   if($shape.HasTextFrame -eq -1 -and $shape.TextFrame.HasText -eq -1){
    $range=$shape.TextFrame2.TextRange
    if($range.BoundWidth -gt $shape.Width+2 -or $range.BoundHeight -gt $shape.Height+2){$overflow+=@{shape=$shape.Name;text=$shape.TextFrame.TextRange.Text;box=@($shape.Width,$shape.Height);actual=@($range.BoundWidth,$range.BoundHeight)}}
   }
  }
  $result.pages+=@{index=$i;page_id=$slide.Name;top_level_overflow=$overflow}
 }
 $result.status='rendered_saved_reopened';$result.page_count=$doc.Slides.Count
 $doc.Close();$doc=$null
 if ($PreviousHash -eq 'absent') {
    [System.IO.File]::Move($saved, $Destination)
 } else {
    if ((Read-PresentationHash $Destination) -ne $PreviousHash) {
        throw 'The delivered PPTX changed while rendering. Continue from that file or use another output folder.'
    }
    $previous = Join-Path (Split-Path $Destination) ('office-prior-' + [guid]::NewGuid().ToString('N') + '.pptx')
    [System.IO.File]::Replace($saved, $Destination, $previous)
    if ((Read-PresentationHash $previous) -ne $PreviousHash) {
        # A concurrent save replaced the file between the check and the atomic swap.
        # Keep both versions, with the edited file back at the original path.
        $alternate = Join-Path (Split-Path $Destination) ('office-alternate-' + [guid]::NewGuid().ToString('N') + '.pptx')
        [System.IO.File]::Replace($previous, $Destination, $alternate)
        throw "Concurrent save detected. The previous file was retained. Alternate: $alternate"
    }
    [System.IO.File]::Delete($previous)
 }
 $result | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath (Join-Path $Folder 'office-render.json') -Encoding utf8
} finally {if($null -ne $doc){$doc.Close()}}
'''

def previous_office_hash(out):
    """Identify an earlier managed delivery before touching its production records."""
    final = out / 'office-final.pptx'
    if not final.exists():
        return 'absent'
    hashes = set()
    for record_name, field in (('office-render.json', 'pptx_sha256'), ('production.json', 'final_pptx_sha256')):
        try:
            record = json.loads((out / record_name).read_text(encoding='utf-8-sig'))
        except (OSError, ValueError):
            continue
        digest = record.get(field) if isinstance(record, dict) else None
        if isinstance(digest, str) and digest:
            hashes.add(digest)
    actual = hashlib.sha256(final.read_bytes()).hexdigest()
    if hashes != {actual}:
        raise FileExistsError(
            f'保留当前 PowerPoint 文件 {final}。其内容与上次导出记录不符或缺少记录。'
            '请以上述文件为原稿继续修改，或使用新的 --out 目录另出一版。'
        )
    return actual

def produce(source,out,*,render_office=False,timeout=600,composition_reference=None,art_direction=None,workflow_manifest=None,engineering_only=False):
    if composition_reference and not render_office:
        raise ValueError('Composition reference requires actual Office rendering')
    if art_direction and not render_office:
        raise ValueError('Art-direction verification requires actual Office rendering')
    source=Path(source).resolve()
    out=Path(out).resolve()
    previous_hash = previous_office_hash(out) if render_office else None
    source_bytes=source.read_bytes()
    source_record=json.loads(source_bytes.decode('utf-8-sig'))
    input_source_sha=hashlib.sha256(source_bytes).hexdigest()
    workflow_before=None
    from image_first_gate import requires_formal_route
    if engineering_only and workflow_manifest:
        raise ValueError("The engineering preview is not a formal project export.")
    if requires_formal_route(source_record) and not workflow_manifest and not engineering_only:
        raise ValueError("Whole-slide production requires a registered manifest.")
    if workflow_manifest:
        from whole_slide_gate import validate_production_source
        workflow_before=hashlib.sha256(Path(workflow_manifest).read_bytes()).hexdigest()
        validate_production_source(source,workflow_manifest)
    out.mkdir(parents=True,exist_ok=True)
    if art_direction:
        from art_direction import read_plan, audit_plan
        page_ids=[page['id'] for page in json.loads(source.read_text(encoding='utf-8-sig'))['pages']]
        plan=read_plan(art_direction,page_ids)
    (out/'visual-delivery.json').write_text(json.dumps({'status':'draft_building','aesthetic_acceptance':'not_inferred'}),encoding='utf8')
    (out/'production.json').write_text(json.dumps({'status':'building','office':{'status':'not_run'}}),encoding='utf8')
    result={'generation_id':uuid.uuid4().hex,'source_sha256':input_source_sha,'build':build(source,out,True,workflow_manifest=workflow_manifest,engineering_only=engineering_only),'engineering_only':engineering_only,'office':{'status':'not_requested'},'review':{'status':'not_run'},'human_visual_acceptance':'not_inferred'}
    if render_office:
        shell=shutil.which('powershell.exe') or shutil.which('pwsh')
        if not shell:raise RuntimeError('PowerPoint rendering requires an available Windows PowerShell')
        script=out/'render-owned-deck.ps1';script.write_text(_OFFICE,encoding='utf-8-sig')
        with TemporaryDirectory(dir=out, prefix='.office-render-') as staging:
            cmd = [shell,'-NoProfile','-NonInteractive','-File',str(script),
                   '-Source',str(out/'slide-master-samples.pptx'),'-Folder',staging,
                   '-Destination',str(out/'office-final.pptx'),'-PreviousHash',previous_hash]
            run=subprocess.run(cmd,capture_output=True,text=True,errors='replace',timeout=timeout)
            (out/'office-tool-output.txt').write_text(run.stdout+run.stderr,encoding='utf8')
            if run.returncode:raise RuntimeError('Office render failed; see office-tool-output.txt')
            for artifact in Path(staging).iterdir():
                artifact.replace(out/artifact.name)
        result['office']=json.loads((out/'office-render.json').read_text(encoding='utf-8-sig'))
        from layer_contract import audit_layers
        final_pptx=out/'office-final.pptx'
        result['final_pptx_sha256']=hashlib.sha256(final_pptx.read_bytes()).hexdigest()
        result['office'].update(generation_id=result['generation_id'],source_sha256=result['source_sha256'],pptx_sha256=result['final_pptx_sha256'],render_hashes={str(i):hashlib.sha256((out/f'office-{i}.png').read_bytes()).hexdigest() for i in range(1,result['office']['page_count']+1)})
        (out/'office-render.json').write_text(json.dumps(result['office'],ensure_ascii=False,indent=2),encoding='utf8')
        if composition_reference:
            from composition_guard import audit as audit_composition, write as write_composition
            manifest={'pptx_sha256':result['final_pptx_sha256'],'renderer':'PowerPoint COM',
                      'pages':[{'file':f'office-{i}.png','sha256':hashlib.sha256((out/f'office-{i}.png').read_bytes()).hexdigest()}
                               for i in range(1,result['office']['page_count']+1)]}
            write_composition(out/'render-manifest.json',manifest)
            result['composition_audit']=audit_composition(composition_reference,final_pptx,out,out/'composition-audit')
        built_deck = json.loads((out / 'source.json').read_text(encoding='utf-8'))
        result['final_layer_audit'] = audit_layers(built_deck, pptx=final_pptx, svg_dir=out)
        (out/'final-layer-audit.json').write_text(json.dumps(result['final_layer_audit'],ensure_ascii=False,indent=2),encoding='utf8')
        if art_direction:
            review=audit_plan(plan,final_pptx,result['office'])
            review['plan_sha256']=hashlib.sha256(Path(art_direction).read_bytes()).hexdigest()
            review['pptx_sha256']=result['final_pptx_sha256']
            (out/'art-direction-review.json').write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf8')
            result['art_direction']=review
        result['review']=build_review(source,out,out/'review.html',final_pptx=final_pptx)
    if workflow_before is not None:
        result['workflow_manifest_sha256']=workflow_before
    if (hashlib.sha256(source.read_bytes()).hexdigest()!=input_source_sha or
            (workflow_before is not None and hashlib.sha256(Path(workflow_manifest).read_bytes()).hexdigest()!=workflow_before)):
        result['stale_inputs']=True
        (out/'production.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
        raise RuntimeError('制作期间原始输入或流程清单已更新，输出只能留档，不可交付。')
    from visual_delivery import inspect as inspect_visual_delivery
    result['visual_delivery']=inspect_visual_delivery(out)
    (out/'visual-delivery.json').write_text(json.dumps(result['visual_delivery'],ensure_ascii=False,indent=2),encoding='utf8')
    (out/'production.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('--out',required=True);p.add_argument('--render-office',action='store_true');p.add_argument('--composition-reference');p.add_argument('--art-direction');p.add_argument('--workflow-manifest');a=p.parse_args()
    try:
        r=produce(a.source,a.out,render_office=a.render_office,composition_reference=a.composition_reference,art_direction=a.art_direction,workflow_manifest=a.workflow_manifest)
    except FileExistsError as exc:
        p.exit(2, str(exc)+'\n')
    print(json.dumps({'pages':r['build']['pages'],'office':r['office'].get('status'),'composition_audit':r.get('composition_audit',{}).get('status','not_requested'),'art_direction':r.get('art_direction',{}).get('status','not_requested'),'human_visual_acceptance':r['human_visual_acceptance'],'visual_delivery':r['visual_delivery']['status']},ensure_ascii=False))
    if any(r.get(key,{}).get('status')=='fail' for key in ('composition_audit','art_direction')):raise SystemExit(1)
