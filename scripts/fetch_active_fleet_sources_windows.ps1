param(
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [string]$SteamCmdPath = "D:\baro_mod_sources\steamcmd_fleet\steamcmd.exe",
    [switch]$Execute
)

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$FleetRoot = Join-Path $RepoRoot "projects\latest_unrestricted_cn_2026-12-07\fleet"
$RequirementsPath = Join-Path $FleetRoot "ACTIVE_DEPLOYMENT_REQUIREMENTS_V1.json"
if (-not (Test-Path $RequirementsPath)) { throw "Deployment requirements missing: $RequirementsPath" }
$Game = (Resolve-Path $BarotraumaDir).Path

# Keep fleet downloads isolated from the user's large legacy SteamCMD cache.
# Bootstrap a clean SteamCMD root by copying only the small launcher executable.
if (-not (Test-Path $SteamCmdPath)) {
    $bootstrap = "D:\baro_mod_sources\steamcmd\steamcmd.exe"
    if (-not (Test-Path $bootstrap)) { throw "SteamCMD executable missing: $SteamCmdPath (bootstrap missing: $bootstrap)" }
    New-Item -ItemType Directory -Force -Path (Split-Path $SteamCmdPath -Parent) | Out-Null
    Copy-Item -LiteralPath $bootstrap -Destination $SteamCmdPath -Force
}

$SteamCmdRoot = Split-Path $SteamCmdPath -Parent
$GameWorkshopRoot = Join-Path (Split-Path (Split-Path $Game -Parent) -Parent) "workshop\content\602960"
$InstalledRoot = Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed"
$CacheRoot = Join-Path $SteamCmdRoot "steamapps\workshop\content\602960"

$SearchRoots = New-Object System.Collections.Generic.List[string]
foreach ($root in @($InstalledRoot,$GameWorkshopRoot,$CacheRoot)) {
    if ($root -and (Test-Path $root) -and (-not $SearchRoots.Contains($root))) {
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

function Get-RequiredWorkshopIds {
    $requirements = Get-Content -Raw -Encoding UTF8 $RequirementsPath | ConvertFrom-Json
    $byId = [ordered]@{}
    foreach ($w in @($requirements.enabled_workshops)) {
        $id = [string]$w.id
        if (-not $byId.Contains($id)) { $byId[$id] = New-Object System.Collections.Generic.List[string] }
        $byId[$id].Add(("ACTIVE_WORKSHOP:{0}" -f $w.name))
    }
    foreach ($w in @($requirements.materialization_source_workshops)) {
        $id = [string]$w.id
        if (-not $byId.Contains($id)) { $byId[$id] = New-Object System.Collections.Generic.List[string] }
        $byId[$id].Add(("MATERIALIZATION_SOURCE_ONLY:{0}" -f $w.for_local_package))
    }
    return $byId
}

$ById = Get-RequiredWorkshopIds
$Queue = New-Object 'System.Collections.Generic.Queue[string]'
foreach ($id in $ById.Keys) { $Queue.Enqueue([string]$id) }
$Processed = @{}
$Downloaded = New-Object System.Collections.Generic.List[string]
$Missing = New-Object System.Collections.Generic.List[string]
$DependencyEdges = New-Object System.Collections.Generic.List[object]
$Round = 0

Write-Host "Active fleet Workshop source and dependency closure"
Write-Host "Requirements: $RequirementsPath"
Write-Host "SteamCMD root: $SteamCmdRoot"
Write-Host "SteamCMD cache: $CacheRoot"
Write-Host "Direct required IDs: $($ById.Count)"
Write-Host "Execute: $([bool]$Execute)"

while ($Queue.Count -gt 0) {
    $id = [string]$Queue.Dequeue()
    if ($Processed.ContainsKey($id)) { continue }
    $Processed[$id] = $true

    $fileList = Find-Workshop $id
    if (-not $fileList) {
        if (-not $Execute) {
            $Missing.Add($id)
            continue
        }
        if (Get-Process -Name "steamcmd" -ErrorAction SilentlyContinue) {
            throw "Another steamcmd process is already running."
        }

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
            $fileList = Find-Workshop $id
            if (($LASTEXITCODE -eq 0) -and $fileList) {
                $ok = $true
                break
            }
            Start-Sleep -Seconds (3 * $try)
        }
        if (-not $ok) {
            throw "Failed to download required Workshop source $id. Check $SteamCmdRoot\logs\workshop_log.txt and content_log.txt."
        }
        $Downloaded.Add($id)
        Write-Host "Downloaded and verified Workshop $id"
    }

    # Resolve required non-optional Workshop dependencies transitively.
    try {
        [xml]$package = Get-Content -Raw -Encoding UTF8 $fileList
        foreach ($dep in $package.SelectNodes("//*")) {
            if ($dep.LocalName -ine "dependency") { continue }
            if ([string]$dep.GetAttribute("isoptional") -match '^(?i:true|1)
                $depId = $match.Value
                $DependencyEdges.Add([ordered]@{ From=$id; To=$depId })
                if (-not $Processed.ContainsKey($depId)) { $Queue.Enqueue($depId) }
            }
        }
    } catch {
        Write-Warning ("Could not parse dependency list for {0}: {1}" -f $id,$_.Exception.Message)
    }
    $Round++
}

$FinalMissing = @()
foreach ($id in $Processed.Keys) {
    if (-not (Find-Workshop $id)) { $FinalMissing += $id }
}
$UniqueDownloaded = @($Downloaded | Select-Object -Unique)
$Report = [ordered]@{
    ObservedAtUtc = [DateTime]::UtcNow.ToString("o")
    ActiveSource = [string]((Get-Content -Raw -Encoding UTF8 $RequirementsPath | ConvertFrom-Json).active_source)
    DirectRequiredCount = $ById.Count
    DependencyClosureCount = $Processed.Count
    DownloadedCount = $UniqueDownloaded.Count
    DownloadedIds = $UniqueDownloaded
    MissingCount = $FinalMissing.Count
    MissingIds = @($FinalMissing)
    DependencyEdgeCount = $DependencyEdges.Count
    SearchRoots = @($SearchRoots)
    CacheRoot = $CacheRoot
    Execute = [bool]$Execute
    ConfigWritten = $false
    LocalPackagesWritten = $false
    GameProcessModified = $false
}
Write-Host ($Report | ConvertTo-Json -Depth 8)
if ($Execute -and $FinalMissing.Count -gt 0) {
    throw "Workshop source/dependency closure incomplete: $($FinalMissing -join ', ')"
}
if (-not $Execute) {
    Write-Host "DryRun: no downloads performed and no game files modified."
}
) { continue }
            $rawIds = ([string]$dep.GetAttribute("ids")) + " " + ([string]$dep.GetAttribute("id"))
            foreach ($match in [regex]::Matches($rawIds,'(?<!\d)\d{9,10}(?!\d)')) {
                $depId = $match.Value
                $DependencyEdges.Add([ordered]@{ From=$id; To=$depId })
                if (-not $Processed.ContainsKey($depId)) { $Queue.Enqueue($depId) }
            }
        }
    } catch {
        Write-Warning ("Could not parse dependency list for {0}: {1}" -f $id,$_.Exception.Message)
    }
    $Round++
}

$FinalMissing = @()
foreach ($id in $Processed.Keys) {
    if (-not (Find-Workshop $id)) { $FinalMissing += $id }
}
$UniqueDownloaded = @($Downloaded | Select-Object -Unique)
$Report = [ordered]@{
    ObservedAtUtc = [DateTime]::UtcNow.ToString("o")
    ActiveSource = [string]((Get-Content -Raw -Encoding UTF8 $RequirementsPath | ConvertFrom-Json).active_source)
    DirectRequiredCount = $ById.Count
    DependencyClosureCount = $Processed.Count
    DownloadedCount = $UniqueDownloaded.Count
    DownloadedIds = $UniqueDownloaded
    MissingCount = $FinalMissing.Count
    MissingIds = @($FinalMissing)
    DependencyEdgeCount = $DependencyEdges.Count
    SearchRoots = @($SearchRoots)
    CacheRoot = $CacheRoot
    Execute = [bool]$Execute
    ConfigWritten = $false
    LocalPackagesWritten = $false
    GameProcessModified = $false
}
Write-Host ($Report | ConvertTo-Json -Depth 8)
if ($Execute -and $FinalMissing.Count -gt 0) {
    throw "Workshop source/dependency closure incomplete: $($FinalMissing -join ', ')"
}
if (-not $Execute) {
    Write-Host "DryRun: no downloads performed and no game files modified."
}
