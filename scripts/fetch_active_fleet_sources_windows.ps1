param(
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [string]$SteamCmdPath = "D:\baro_mod_sources\steamcmd\steamcmd.exe",
    [switch]$Execute
)

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$FleetRoot = Join-Path $RepoRoot "projects\latest_unrestricted_cn_2026-12-07\fleet"
$RequirementsPath = Join-Path $FleetRoot "ACTIVE_DEPLOYMENT_REQUIREMENTS_V1.json"
if (-not (Test-Path $RequirementsPath)) { throw "Deployment requirements missing: $RequirementsPath" }
if (-not (Test-Path $SteamCmdPath)) { throw "steamcmd.exe missing: $SteamCmdPath" }

$Requirements = Get-Content -Raw -Encoding UTF8 $RequirementsPath | ConvertFrom-Json
$Game = (Resolve-Path $BarotraumaDir).Path
$SteamAppsDir = Split-Path (Split-Path $Game -Parent) -Parent
$GameWorkshopRoot = Join-Path $SteamAppsDir "workshop\content\602960"
$InstalledRoot = Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed"
$SteamCmdRoot = Split-Path $SteamCmdPath -Parent
$CacheRoot = Join-Path $SteamCmdRoot "steamapps\workshop\content\602960"

$SearchRoots = New-Object System.Collections.Generic.List[string]
foreach ($root in @($InstalledRoot,$GameWorkshopRoot,$CacheRoot)) {
    if ($root -and (Test-Path $root) -and (-not $SearchRoots.Contains($root))) {
        $WorkshopSearchRoots = $null
        $SearchRoots.Add($root)
    }
}

function Find-Workshop([string]$Id) {
    foreach ($root in $SearchRoots) {
        $fl = Join-Path (Join-Path $root $Id) "filelist.xml"
        if (Test-Path $fl) { return $fl }
    }
    return $null
}

$Required = New-Object System.Collections.Generic.List[object]
foreach ($w in @($Requirements.enabled_workshops)) {
    $Required.Add([ordered]@{
        Id = [string]$w.id
        Purpose = "ACTIVE_WORKSHOP"
        Name = [string]$w.name
    })
}
foreach ($w in @($Requirements.materialization_source_workshops)) {
    $Required.Add([ordered]@{
        Id = [string]$w.id
        Purpose = "MATERIALIZATION_SOURCE_ONLY"
        Name = [string]$w.for_local_package
    })
}

$ById = [ordered]@{}
foreach ($r in $Required) {
    if (-not $ById.Contains([string]$r.Id)) {
        $ById[[string]$r.Id] = New-Object System.Collections.Generic.List[string]
    }
    $ById[[string]$r.Id].Add(("{0}:{1}" -f $r.Purpose,$r.Name))
}

$Resolved = @()
$Missing = @()
foreach ($id in $ById.Keys) {
    $fl = Find-Workshop $id
    $rec = [ordered]@{
        Id = $id
        Purposes = @($ById[$id])
        FileList = $fl
    }
    if ($fl) { $Resolved += $rec } else { $Missing += $rec }
}

Write-Host "Active fleet source requirement check"
Write-Host "Requirements: $RequirementsPath"
Write-Host "SteamCMD cache: $CacheRoot"
Write-Host "Resolved IDs: $($Resolved.Count)"
Write-Host "Missing IDs: $($Missing.Count)"
foreach ($m in $Missing) {
    Write-Host ("  {0}  {1}" -f $m.Id,($m.Purposes -join "; "))
}

if (-not $Execute) {
    Write-Host "DryRun: no downloads performed. Re-run with -Execute to fetch only the missing IDs."
    exit 0
}

if ($Missing.Count -eq 0) {
    Write-Host "All required Workshop sources are already available."
    exit 0
}

if (Get-Process -Name "steamcmd" -ErrorAction SilentlyContinue) {
    throw "Another steamcmd process is already running."
}

foreach ($m in $Missing) {
    $id = [string]$m.Id
    $ok = $false
    for ($try=1; $try -le 3; $try++) {
        Write-Host "Downloading Workshop $id (try $try/3)..."
        $args = @(
            "+force_install_dir", $SteamCmdRoot,
            "+login", "anonymous",
            "+workshop_download_item", "602960", $id, "validate",
            "+quit"
        )
        & $SteamCmdPath @args
        $fl = Join-Path (Join-Path $CacheRoot $id) "filelist.xml"
        if (($LASTEXITCODE -eq 0) -and (Test-Path $fl)) {
            $ok = $true
            break
        }
        Start-Sleep -Seconds (3 * $try)
    }
    if (-not $ok) {
        throw "Failed to download required Workshop source $id"
    }
}

$StillMissing = @()
foreach ($id in $ById.Keys) {
    if (-not (Find-Workshop $id)) { $StillMissing += $id }
}
if ($StillMissing.Count -gt 0) {
    throw "Source fetch verification failed; still missing: $($StillMissing -join ', ')"
}

Write-Host "Source fetch PASS: all active fleet Workshop/materialization sources are available."
Write-Host "No Barotrauma config or LocalMods were modified."
