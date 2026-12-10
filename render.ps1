<#
.SYNOPSIS
    渲染《化学之美》单幕（自动注入 TeX Live 路径与画质档位，日志写入 output\logs）。
.EXAMPLE
    .\render.ps1 -File act1_elements.py -Scene ClassicalElements -Quality preview
.EXAMPLE
    .\render.ps1 -File act1_elements.py -Scene ClassicalElements -Quality final
#>
param(
    [Parameter(Mandatory = $true)][string]$File,
    [Parameter(Mandatory = $true)][string]$Scene,
    [ValidateSet('preview', 'final')][string]$Quality = 'preview',
    [switch]$LastFrame,
    [switch]$Open,
    [switch]$ShowLog,
    [switch]$ForceFinalProfile
)

$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

# TeX Live 2026（latex / dvisvgm）不在非交互进程的 PATH 里，这里显式注入
$env:Path = "C:\Users\huang\AppData\Local\Programs\TeXLive\bin\windows;" + $env:Path

if ($Quality -eq 'final') {
    $env:CHEM_QUALITY = 'final'
    $manimArgs = @('-qh', '--fps', '60')
    $qualityDir = '1080p60'
} else {
    $env:CHEM_QUALITY = 'preview'
    $manimArgs = @('-ql')
    $qualityDir = '480p15'
}

# -ForceFinalProfile：分辨率仍按 -Quality，但点数/密度按终版档（低成本验证终版代码路径）
if ($ForceFinalProfile) { $env:CHEM_QUALITY = 'final' }

$base = [System.IO.Path]::GetFileNameWithoutExtension($File)
$mediaDir = "media\$base"
$manimArgs += @('--media_dir', $mediaDir, '--disable_caching')
if ($LastFrame) { $manimArgs += '-s' }
if ($Open) { $manimArgs += '-p' }
$manimArgs += @($File, $Scene)

$logDir = Join-Path $root 'output\logs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$logOut = Join-Path $logDir ("{0}_{1}_{2}.out.log" -f $base, $Scene, $Quality)
$logErr = Join-Path $logDir ("{0}_{1}_{2}.err.log" -f $base, $Scene, $Quality)

$proc = Start-Process -FilePath (Join-Path $root '.venv\Scripts\manim.exe') -ArgumentList $manimArgs -NoNewWindow -Wait -PassThru -RedirectStandardOutput $logOut -RedirectStandardError $logErr
$code = $proc.ExitCode

if ($code -ne 0) {
    Write-Output "FAILED  $File $Scene  (exit=$code)"
    Write-Output "--- stdout tail ---"
    if (Test-Path $logOut) { Get-Content $logOut -Tail 40 }
    Write-Output "--- stderr tail ---"
    if (Test-Path $logErr) { Get-Content $logErr -Tail 60 }
    exit 1
}

if ($LastFrame) {
    $out = Join-Path $mediaDir "images\$base\$Scene.png"
} else {
    $out = Join-Path $mediaDir "videos\$base\$qualityDir\$Scene.mp4"
}
if (-not (Test-Path $out)) {
    Write-Output "FAILED  未找到渲染产物：$out"
    if (Test-Path $logErr) { Get-Content $logErr -Tail 60 }
    exit 1
}

$item = Get-Item $out
Write-Output ("OK  {0}  ({1:N2} MB)" -f $item.FullName, ($item.Length / 1MB))
if ($ShowLog) {
    Write-Output "--- stdout ---"
    Get-Content $logOut
    Write-Output "--- stderr ---"
    Get-Content $logErr
}
exit 0
