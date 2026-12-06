param(
    [string]$BarotraumaRoot = "D:\steam\steamapps\common\Barotrauma",
    [string]$WorkshopId = "2861028841",
    [string]$TargetName = "QYZ_CNPack_2861028841",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

$localApp = Join-Path $env:LOCALAPPDATA ("Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed\" + $WorkshopId)

$steamCommon = Split-Path $BarotraumaRoot -Parent
$steamApps = Split-Path $steamCommon -Parent
$steamWorkshop = Join-Path $steamApps ("workshop\content\602960\" + $WorkshopId)

$candidates = @($localApp, $steamWorkshop) | Where-Object { Test-Path $_ }
if (-not $candidates) {
    Write-Host "Workshop source $WorkshopId was not found." -ForegroundColor Yellow
    Write-Host "Exact-download it first, without subscribing to all Required items:"
    Write-Host "  workshop_download_item 602960 $WorkshopId"
    exit 2
}

$source = $candidates[0]
$fileList = Get-ChildItem -Path $source -Filter filelist.xml -Recurse -File | Select-Object -First 1
if (-not $fileList) {
    throw "No filelist.xml found under $source; refusing to mirror an unknown package."
}

$sourceRoot = $fileList.Directory.FullName
$localMods = Join-Path $BarotraumaRoot "LocalMods"
$target = Join-Path $localMods $TargetName
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$backup = "$target.backup-$stamp"
$tmp = "$target.tmp-$stamp"

Write-Host "Source package : $sourceRoot"
Write-Host "Target package : $target"
Write-Host "Filelist       : $($fileList.FullName)"

if ($DryRun) {
    Write-Host "DryRun: no files changed."
    exit 0
}

New-Item -ItemType Directory -Force -Path $localMods | Out-Null
if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
Copy-Item -Path $sourceRoot -Destination $tmp -Recurse -Force

$copiedFileList = Join-Path $tmp "filelist.xml"
if (-not (Test-Path $copiedFileList)) {
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
    throw "Mirror verification failed: copied root has no filelist.xml."
}

if (Test-Path $target) {
    Move-Item -Path $target -Destination $backup
    Write-Host "Backed up old local mirror to $backup"
}

Move-Item -Path $tmp -Destination $target

$marker = @(
    "SourceWorkshopId=$WorkshopId",
    "MirroredAt=$((Get-Date).ToString('o'))",
    "Source=$sourceRoot"
) -join [Environment]::NewLine
Set-Content -Path (Join-Path $target "QYZ_LOCAL_MIRROR.txt") -Value $marker -Encoding UTF8

Write-Host ""
Write-Host "Local mirror prepared successfully." -ForegroundColor Green
Write-Host "Next:"
Write-Host "  1. Keep the Workshop copy of $WorkshopId disabled in the in-game mod list."
Write-Host "  2. Enable the local package from $target."
Write-Host "  3. Put the local translation package at the very bottom of the load order."
Write-Host "  4. In Phase B test EA magazines, ammo loading, fabricators and visible Chinese strings."
Write-Host ""
Write-Host "This script intentionally does NOT edit filelist.xml. If the game does not expose the mirrored package cleanly, inspect the copied filelist before changing identifiers."
