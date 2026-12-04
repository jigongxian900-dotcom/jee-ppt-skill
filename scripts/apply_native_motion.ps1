param(
    [Parameter(Mandatory=$true)][string]$Source,
    [Parameter(Mandatory=$true)][string]$Recipe,
    [Parameter(Mandatory=$true)][string]$Pptx,
    [string]$Playback
)
$ErrorActionPreference='Stop'
$inputPath = (Resolve-Path -LiteralPath $Source).Path
$outputPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Pptx)
$movie = ''
if ($Playback) { $movie = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Playback) }
if ([IO.Path]::GetExtension($inputPath) -ne '.pptx' -or
    [IO.Path]::GetExtension($outputPath) -ne '.pptx' -or
    (Test-Path -LiteralPath $outputPath)) {throw 'Use an existing source PPTX and a new output PPTX path.'}
if ($movie -and ([IO.Path]::GetExtension($movie) -ne '.mp4' -or (Test-Path -LiteralPath $movie))) {
    throw 'Playback output must be a new MP4 path.'
}
$app = New-Object -ComObject PowerPoint.Application
$settings = Get-Content -LiteralPath $Recipe -Raw -Encoding UTF8 | ConvertFrom-Json
$ppt = $null
function Find-Shape($slide, [string]$name) {
    $match = $null
    for ($i=1;$i -le $slide.Shapes.Count;$i++) {
        $candidate = $slide.Shapes.Item($i)
        if ($candidate.Name -ceq $name) {
            if ($null -ne $match) { throw "Ambiguous shape: $name" }
            $match = $candidate
        }
    }
    if ($null -eq $match) {throw "Missing shape: $name"}
    return ,$match
}
function Assert-Seconds($value, [double]$min, [double]$max) {
    if ($null -eq $value -or ($value -isnot [double] -and $value -isnot [decimal] -and $value -isnot [int] -and $value -isnot [long]) -or
        [double]::IsNaN($value) -or [double]::IsInfinity($value) -or $value -lt $min -or $value -gt $max) {
        throw 'Invalid timing.'
    }
}
function Get-RevealTrigger($effect) {
    if ($effect.PSObject.Properties.Match('trigger').Count -eq 0) { return 2 }
    switch -CaseSensitive ($effect.trigger) {
        'click' { return 1 }
        'with' { return 2 }
        default { throw "Use 'click' to open a speaking step or 'with' to accompany it." }
    }
}
try {
    $ppt = $app.Presentations.Open($inputPath,-1,0,0)
    if (!$settings.pages -or $settings.pages -isnot [array]) {throw 'Recipe pages must be a nonempty array.'}
    $indices = @{}
    foreach ($config in $settings.pages) {
        $index=$config.index
        if (($index -isnot [int] -and $index -isnot [long]) -or $index -lt 1 -or $index -gt $ppt.Slides.Count -or $indices.ContainsKey($index)) {
            throw 'Invalid or duplicate page index.'
        }
        $indices[$index]=$true
        if (!$config.transition -and !$config.reveal) {throw 'Each entry must define an animation or transition.'}
        $slide=$ppt.Slides.Item([int]$index)
        if ($config.reveal) {
            $seq=$slide.TimeLine.MainSequence
            if ($seq.Count -gt 0) {throw "Slide $index already has a main sequence."}
            $last=-1
            $names=@{}
            foreach($effect in $config.reveal) {
                $trigger=Get-RevealTrigger $effect
                if ($trigger -eq 1) { $last=-1 }
                Assert-Seconds $effect.delay 0 12
                Assert-Seconds $effect.duration 0.1 3
                if ($effect.delay -lt $last -or $names.ContainsKey($effect.shape)) {
                    throw 'Reveal delays must be ordered with distinct shape targets.'
                }
                $last=$effect.delay
                $names[$effect.shape]=$true
                $shape=Find-Shape $slide $effect.shape
                $fx=$seq.AddEffect($shape,10,0,$trigger)
                $fx.Timing.Duration=[float]$effect.duration
                $fx.Timing.TriggerDelayTime=[float]$effect.delay
            }
        }
        if ($config.transition) {
            Assert-Seconds $config.duration 0.15 3
            $t=$slide.SlideShowTransition
            $id=switch($config.transition){
                'fade' {3849}
                'morph' {
                    if ($index -le 1 -or !$config.anchors) {throw 'Morph requires preceding slide and named anchors.'}
                    foreach ($anchor in $config.anchors) {
                        if (!$anchor.StartsWith('!!')) {throw 'Morph anchors require the documented !! name.'}
                        $a=Find-Shape ($ppt.Slides.Item([int]$index-1)) $anchor
                        $b=Find-Shape $slide $anchor
                        if ($a.Type -ne $b.Type) {throw "Morph anchor shape type differs: $anchor"}
                        if ([Math]::Abs($a.Left-$b.Left)+[Math]::Abs($a.Top-$b.Top)+[Math]::Abs($a.Width-$b.Width)+[Math]::Abs($a.Height-$b.Height) -le .5) {
                            throw "Morph anchor needs different geometry: $anchor"
                        }
                    }
                    3954
                }
                default {throw 'Unsupported transition.'}
            }
            $t.EntryEffect=[int]$id
            $t.Duration=[float]$config.duration
        }
    }
    $ppt.SaveCopyAs($outputPath,24)
    $ppt.Close()
    $ppt=$app.Presentations.Open($outputPath,-1,0,0)
    $results=@()
    foreach ($config in $settings.pages) {
        $slide=$ppt.Slides.Item([int]$config.index)
        $seq=$slide.TimeLine.MainSequence
        $trans=$slide.SlideShowTransition
        $effects=@()
        if ($config.reveal) {
            if ($seq.Count -ne $config.reveal.Count){throw 'Sequence count changed after reopening.'}
            for ($i=0;$i -lt $config.reveal.Count;$i++) {
                $wanted=$config.reveal[$i]
                $seen=$seq.Item($i+1)
                $trigger=Get-RevealTrigger $wanted
                if ($seen.EffectType -ne 10 -or $seen.Shape.Name -cne $wanted.shape -or $seen.Timing.TriggerType -ne $trigger -or
                    [Math]::Abs($seen.Timing.Duration-$wanted.duration) -gt .03 -or [Math]::Abs($seen.Timing.TriggerDelayTime-$wanted.delay) -gt .03) {
                    throw 'Sequence did not round-trip.'
                }
                $effects+=@{shape=$seen.Shape.Name; type=[int]$seen.EffectType; trigger=[int]$seen.Timing.TriggerType; delay=$seen.Timing.TriggerDelayTime; duration=$seen.Timing.Duration}
            }
        }
        if ($config.transition) {
            $expected=if($config.transition -eq 'fade'){3849}else{3954}
            if ($trans.EntryEffect -ne $expected -or [Math]::Abs($trans.Duration-$config.duration) -gt .05) {throw 'Transition did not round-trip.'}
        }
        $results+=@{index=$config.index; effect=[int]$trans.EntryEffect; duration=$trans.Duration; sequence=$effects}
    }
    if ($movie) {
        $ppt.CreateVideo($movie,$true,4,540,30,85)
        $stop=[DateTime]::UtcNow.AddSeconds(140)
        do {
            Start-Sleep -Milliseconds 350
            $status=[int]$ppt.CreateVideoStatus
        } while ($status -ne 3 -and $status -ne 4 -and [DateTime]::UtcNow -lt $stop)
        if($status -ne 3 -or !(Test-Path -LiteralPath $movie)){throw "PowerPoint video export did not finish, status=$status."}
    }
    @{status='office_roundtrip_pass';office=$app.Version;pages=$results;playback=$movie} | ConvertTo-Json -Depth 8
} finally {
    if($null -ne $ppt){try{$ppt.Saved=-1;$ppt.Close()}catch{}}
}
