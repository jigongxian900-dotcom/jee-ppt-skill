param([Parameter(Mandatory=$true)][string]$Directory)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath $Directory).Path
$original=Join-Path $root 'slide-master-samples.pptx'
$copy=Join-Path $root 'office-edit-check.pptx'
$report=Join-Path $root 'office-check.json'
$app=$null; $pres=$null
$result=[ordered]@{source_sha256=(Get-FileHash -LiteralPath $original -Algorithm SHA256).Hash.ToLower();passed=$false;slides=@();edits=@();errors=@()}
try {
  $app=New-Object -ComObject PowerPoint.Application
  $result.version=$app.Version
  $pres=$app.Presentations.Open($original,0,0,0)
  for($i=1;$i -le $pres.Slides.Count;$i++) {
    $slide=$pres.Slides.Item($i)
    $slide.Export((Join-Path $root "office-$i.png"),'PNG',1600,900)
    $overflow=@(); $texts=0
    foreach($shape in $slide.Shapes) {
      if($shape.HasTextFrame -eq -1 -and $shape.TextFrame.HasText -eq -1) {
        $texts++
        $range=$shape.TextFrame2.TextRange
        if($range.BoundWidth -gt $shape.Width+2 -or $range.BoundHeight -gt $shape.Height+2) {
          $overflow+=@{name=$shape.Name;text=$shape.TextFrame.TextRange.Text;boundWidth=$range.BoundWidth;width=$shape.Width;boundHeight=$range.BoundHeight;height=$shape.Height}
        }
      }
    }
    $result.slides+=@{slide=$i;shapes=$slide.Shapes.Count;texts=$texts;overflow=$overflow}
  }
  $pres.SaveCopyAs($copy)
  $pres.Close();$pres=$null
  $pres=$app.Presentations.Open($copy,0,0,0)
  for($i=1;$i -le $pres.Slides.Count;$i++) {
    $slide=$pres.Slides.Item($i)
    $textShape=$null; $shapeCandidate=$null
    foreach($shape in $slide.Shapes) {
      if($null -eq $textShape -and $shape.HasTextFrame -eq -1 -and $shape.TextFrame.HasText -eq -1) {$textShape=$shape}
      if($null -eq $shapeCandidate -and $shape.Type -in @(1,5) -and $shape.Width -gt 30 -and $shape.Width -lt 500 -and $shape.Height -gt 3 -and $shape.Height -lt 250 -and ($shape.HasTextFrame -ne -1 -or $shape.TextFrame.HasText -ne -1)) {$shapeCandidate=$shape}
    }
    if($null -eq $textShape -or $null -eq $shapeCandidate){throw "No editable test object on page $i"}
    $oldText=$textShape.TextFrame.TextRange.Text
    $textShape.TextFrame.TextRange.Text='EDIT VERIFIED'
    $oldWidth=[double]$shapeCandidate.Width
    $shapeCandidate.Width=$oldWidth+3
    $result.edits+=@{slide=$i;textName=$textShape.Name;oldText=$oldText;newText='EDIT VERIFIED';shapeName=$shapeCandidate.Name;oldWidth=$oldWidth;newWidth=$oldWidth+3}
  }
  $pres.Save();$pres.Close();$pres=$null
  $pres=$app.Presentations.Open($copy,0,0,0)
  foreach($edit in $result.edits) {
    $slide=$pres.Slides.Item($edit.slide)
    $edit.textPersisted=($slide.Shapes.Item($edit.textName).TextFrame.TextRange.Text -eq $edit.newText)
    $edit.shapePersisted=([math]::Abs($slide.Shapes.Item($edit.shapeName).Width-$edit.newWidth) -lt .1)
    $slide.Export((Join-Path $root "office-edit-$($edit.slide).png"),'PNG',1600,900)
  }
  $pres.Close();$pres=$null
  $result.copy_sha256=(Get-FileHash -LiteralPath $copy -Algorithm SHA256).Hash.ToLower()
  $result.passed=(@($result.slides | Where-Object {$_.overflow.Count -gt 0}).Count -eq 0 -and @($result.edits | Where-Object {-not $_.textPersisted -or -not $_.shapePersisted}).Count -eq 0)
} catch { $result.errors+= $_.Exception.Message }
finally {if($null -ne $pres){$pres.Close()}; if($null -ne $app){[void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($app)}}
$result | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $report -Encoding utf8
$result | ConvertTo-Json -Depth 10
if(-not $result.passed){exit 1}
