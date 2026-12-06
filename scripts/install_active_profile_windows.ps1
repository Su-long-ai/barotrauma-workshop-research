param(
    [Parameter(Mandatory=$true)]
    [ValidateSet(
        "NEUTRAL","BETTER_HEALTH_UI","KUBEK","TACTICAL_SONAR","BAROTRAUMA_3D",
        "REAL_SONAR","NTCS_ISOLATED","EK_REMASTERED","VWO_ISOLATED",
        "BAROVERHAUL_ISOLATED","COL_ISOLATED"
    )]
    [string]$ProfileKey,
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Base = Join-Path $RepoRoot "projects\latest_unrestricted_cn_2026-12-07"
$IndexPathV4 = Join-Path $Base "profiles\ACTIVE_PROFILE_INDEX_V4.json"
$IndexPathV3 = Join-Path $Base "profiles\ACTIVE_PROFILE_INDEX_V3.json"
$IndexPath = if (Test-Path $IndexPathV4) { $IndexPathV4 } else { $IndexPathV3 }
$Index = Get-Content -Raw -Encoding UTF8 $IndexPath | ConvertFrom-Json
$Profile = $Index.profiles | Where-Object { $_.Key -eq $ProfileKey }
if (-not $Profile) { throw "Profile not found in ACTIVE_PROFILE_INDEX_V3: $ProfileKey" }

$Game = (Resolve-Path $BarotraumaDir).Path
$ProfileXml = Join-Path $Base ($Profile.Profile -replace '/', '\')
if (-not (Test-Path $ProfileXml)) { throw "Profile XML missing: $ProfileXml" }

[xml]$Xml = Get-Content -Raw -Encoding UTF8 $ProfileXml
$LocalNames = @($Xml.mods.Local | ForEach-Object { [string]$_.name } | Where-Object { $_ -and $_.Trim() })
$WorkshopIds = @($Xml.mods.Workshop | ForEach-Object { [string]$_.id } | Where-Object { $_ -and $_.Trim() })

# Map package name -> repository local-support directory.
$LocalMap = @{}
Get-ChildItem (Join-Path $Base "local_support") -Directory | ForEach-Object {
    $fl = Join-Path $_.FullName "filelist.xml"
    if (Test-Path $fl) {
        try {
            [xml]$f = Get-Content -Raw -Encoding UTF8 $fl
            $name = [string]$f.contentpackage.name
            if ($name) { $LocalMap[$name] = $_.FullName }
        } catch {}
    }
}

$LocalModsDir = Join-Path $Game "LocalMods"
$ModListsDir = Join-Path $Game "ModLists"
$SteamAppsDir = Split-Path (Split-Path $Game -Parent) -Parent
$WorkshopRoot = Join-Path $SteamAppsDir "workshop\content\602960"
$Stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$BackupRoot = Join-Path $Game "_QYZ_Backup\$Stamp"

$MissingWorkshop = @()
foreach ($id in $WorkshopIds) {
    if (-not (Test-Path (Join-Path $WorkshopRoot $id))) { $MissingWorkshop += $id }
}

Write-Host "QYZ profile: $ProfileKey"
Write-Host "Game: $Game"
Write-Host "Profile XML: $ProfileXml"
Write-Host "Workshop items: $($WorkshopIds.Count); missing locally: $($MissingWorkshop.Count)"
Write-Host "Local packages: $($LocalNames.Count)"
if ($MissingWorkshop.Count) {
    Write-Host "Missing Workshop IDs: $($MissingWorkshop -join ', ')"
}

foreach ($name in $LocalNames) {
    if (-not $LocalMap.ContainsKey($name)) { throw "Local package '$name' is not present in repository local_support" }
}

if ($DryRun) {
    Write-Host "DryRun: no files changed."
    exit 0
}

New-Item -ItemType Directory -Force -Path $LocalModsDir,$ModListsDir | Out-Null
$InstalledLocalDirs = @()

foreach ($name in $LocalNames) {
    $src = $LocalMap[$name]
    $leaf = Split-Path $src -Leaf
    $dst = Join-Path $LocalModsDir $leaf
    if (Test-Path $dst) {
        New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null
        Copy-Item -Recurse -Force $dst (Join-Path $BackupRoot $leaf)
        Remove-Item -Recurse -Force $dst
    }
    Copy-Item -Recurse -Force $src $dst
    $InstalledLocalDirs += $dst
}

$TargetList = Join-Path $ModListsDir (Split-Path $ProfileXml -Leaf)
if (Test-Path $TargetList) {
    New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null
    Copy-Item -Force $TargetList (Join-Path $BackupRoot (Split-Path $TargetList -Leaf))
}
Copy-Item -Force $ProfileXml $TargetList

$Result = [ordered]@{
    InstalledAtUtc = [DateTime]::UtcNow.ToString("o")
    ProfileKey = $ProfileKey
    ProfileSource = $ProfileXml
    ProfileXml = $TargetList
    TargetList = $TargetList
    LocalPackagesInstalled = $LocalNames
    LocalPackageDirs = $InstalledLocalDirs
    WorkshopCount = $WorkshopIds.Count
    MissingWorkshopIds = $MissingWorkshop
    BackupRoot = if (Test-Path $BackupRoot) { $BackupRoot } else { $null }
}
$ResultPath = Join-Path $Game "QYZ_LAST_INSTALL.json"
$Result | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 $ResultPath
$Result | ConvertTo-Json -Depth 5
