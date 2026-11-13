"""Build a complete deck, optionally render/reopen in Office and create review UI.

This executes the actual route. Audit and review files never assert aesthetic
acceptance or fabricate user comments. PowerPoint is never quit by this tool.
"""
import argparse,json,subprocess,shutil,hashlib
from pathlib import Path
from build import build
from deck_review import build_review

_OFFICE=r'''param([string]$Source,[string]$Folder)
$ErrorActionPreference='Stop'
$app=New-Object -ComObject PowerPoint.Application
$doc=$null
$result=[ordered]@{status='not_run';office_version=$app.Version;pages=@()}
try {
 $saved=Join-Path $Folder 'office-final.pptx'
 $doc=$app.Presentations.Open($Source,$true,$false,$false)
 $doc.SaveCopyAs($saved);$doc.Close();$doc=$null
 $doc=$app.Presentations.Open($saved,$true,$false,$false)
 foreach($i in 1..$doc.Slides.Count){
  $slide=$doc.Slides.Item($i)
  $slide.Export((Join-Path $Folder ('office-'+$i+'.png')),'PNG',1600,900)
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
 $result | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath (Join-Path $Folder 'office-render.json') -Encoding utf8
} finally {if($null -ne $doc){$doc.Close()}}
'''

def produce(source,out,*,render_office=False,timeout=600):
    source=Path(source).resolve();out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    result={'build':build(source,out,True),'office':{'status':'not_requested'},'review':{'status':'not_run'},'human_visual_acceptance':'not_inferred'}
    if render_office:
        shell=shutil.which('powershell.exe') or shutil.which('pwsh')
        if not shell:raise RuntimeError('PowerPoint rendering requires an available Windows PowerShell')
        script=out/'render-owned-deck.ps1';script.write_text(_OFFICE,encoding='utf-8-sig')
        run=subprocess.run([shell,'-NoProfile','-NonInteractive','-File',str(script),'-Source',str(out/'slide-master-samples.pptx'),'-Folder',str(out)],capture_output=True,text=True,errors='replace',timeout=timeout)
        (out/'office-tool-output.txt').write_text(run.stdout+run.stderr,encoding='utf8')
        if run.returncode:raise RuntimeError('Office render failed; see office-tool-output.txt')
        result['office']=json.loads((out/'office-render.json').read_text(encoding='utf-8-sig'))
        from layer_contract import audit_layers
        final_pptx=out/'office-final.pptx'
        result['final_pptx_sha256']=hashlib.sha256(final_pptx.read_bytes()).hexdigest()
        result['final_layer_audit']=audit_layers(json.loads(source.read_text(encoding='utf-8-sig')),pptx=final_pptx,svg_dir=out)
        (out/'final-layer-audit.json').write_text(json.dumps(result['final_layer_audit'],ensure_ascii=False,indent=2),encoding='utf8')
        result['review']=build_review(source,out,out/'review.html',final_pptx=final_pptx)
    (out/'production.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('--out',required=True);p.add_argument('--render-office',action='store_true');a=p.parse_args()
    r=produce(a.source,a.out,render_office=a.render_office);print(json.dumps({'pages':r['build']['pages'],'office':r['office'].get('status'),'human_visual_acceptance':r['human_visual_acceptance']},ensure_ascii=False))
