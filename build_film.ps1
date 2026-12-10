<#
.SYNOPSIS
    渲染《化学之美》全部 11 个场景并拼接成完整影片。
.EXAMPLE
    .\build_film.ps1 -Quality preview
.EXAMPLE
    .\build_film.ps1 -Quality final
#>
param(
    [ValidateSet('preview', 'final')][string]$Quality = 'final',
    [string[]]$Only = @(),
    [switch]$SkipRender
)

$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root
$env:Path = "C:\Users\huang\AppData\Local\Programs\TeXLive\bin\windows;" + $env:Path

$scenes = @(
    @{ File = 'act0_prologue.py';     Scene = 'Prologue' },
    @{ File = 'act1_elements.py';     Scene = 'ClassicalElements' },
    @{ File = 'act2_dalton.py';       Scene = 'SolidAtoms' },
    @{ File = 'act3_periodic.py';     Scene = 'PeriodicOrder' },
    @{ File = 'act4_thomson.py';      Scene = 'ThomsonElectron' },
    @{ File = 'act5_rutherford.py';   Scene = 'RutherfordScattering' },
    @{ File = 'act6_bohr.py';         Scene = 'BohrSpectrum' },
    @{ File = 'act7_schrodinger.py';  Scene = 'DeBroglieRadial' },
    @{ File = 'act7_schrodinger.py';  Scene = 'Orbitals3D' },
    @{ File = 'act8_bonds.py';        Scene = 'MorseBond' },
    @{ File = 'act8_bonds.py';        Scene = 'TetrahedralFinale' }
)

$qualityDir = if ($Quality -eq 'final') { '1080p60' } else { '480p15' }
$outDir = Join-Path $root 'output'
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

$clips = @()
foreach ($s in $scenes) {
    $base = [System.IO.Path]::GetFileNameWithoutExtension($s.File)
    $mp4 = Join-Path $root "media\$base\videos\$base\$qualityDir\$($s.Scene).mp4"
    $needRender = $true
    if ($Only.Count -gt 0 -and ($Only -notcontains $s.Scene)) { $needRender = $false }
    if ($SkipRender) { $needRender = $false }
    if ($needRender) {
        & (Join-Path $root 'render.ps1') -File $s.File -Scene $s.Scene -Quality $Quality
        if ($LASTEXITCODE -ne 0) { Write-Output "ABORT: $($s.Scene) 渲染失败"; exit 1 }
    }
    if (-not (Test-Path $mp4)) { Write-Output "ABORT: 缺少分幕产物 $mp4"; exit 1 }
    $clips += $mp4
}

$listFile = Join-Path $outDir 'concat_list.txt'
$lines = foreach ($c in $clips) { "file '" + ((Resolve-Path $c).Path -replace '\\', '/') + "'" }
# 必须写无 BOM 的 UTF-8，否则 ffmpeg concat demuxer 会把 BOM 当成内容解析失败
[System.IO.File]::WriteAllLines($listFile, $lines, (New-Object System.Text.UTF8Encoding($false)))

$suffix = if ($Quality -eq 'final') { '1080p60' } else { '480p15_preview' }
$outFile = Join-Path $outDir "beauty_of_chemistry_$suffix.mp4"
$ffArgs = @('-y', '-hide_banner', '-loglevel', 'warning', '-f', 'concat', '-safe', '0', '-i', $listFile, '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', $outFile)
$ffLog = Join-Path $outDir 'logs\ffmpeg_concat.log'
$proc = Start-Process -FilePath (Join-Path $root '.venv\Scripts\ffmpeg.exe') -ArgumentList $ffArgs -NoNewWindow -Wait -PassThru -RedirectStandardOutput $ffLog -RedirectStandardError "$ffLog.err"
if ($proc.ExitCode -ne 0) {
    Write-Output "ABORT: ffmpeg 拼接失败 (exit=$($proc.ExitCode))"
    Get-Content "$ffLog.err" -Tail 40
    exit 1
}

$item = Get-Item $outFile
Write-Output ("FILM  {0}  ({1:N1} MB)" -f $item.FullName, ($item.Length / 1MB))
exit 0
