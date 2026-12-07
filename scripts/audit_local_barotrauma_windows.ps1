param(
    [ValidateSet(
        "NEUTRAL","BETTER_HEALTH_UI","KUBEK","TACTICAL_SONAR","BAROTRAUMA_3D",
        "REAL_SONAR","NTCS_ISOLATED","EK_REMASTERED","VWO_ISOLATED",
        "BAROVERHAUL_ISOLATED","COL_ISOLATED"
    )]
    [string]$ProfileKey = "NEUTRAL",
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [string]$OutputJson = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Base = Join-Path $RepoRoot "projects\latest_unrestricted_cn_2026-12-07"
$IndexPathV4 = Join-Path $Base "profiles\ACTIVE_PROFILE_INDEX_V4.json"
$IndexPathV3 = Join-Path $Base "profiles\ACTIVE_PROFILE_INDEX_V3.json"
$IndexPath = if (Test-Path $IndexPathV4) { $IndexPathV4 } else { $IndexPathV3 }
$Index = Get-Content -Raw -Encoding UTF8 $IndexPath | ConvertFrom-Json
$Profile = $Index.profiles | Where-Object { $_.Key -eq $ProfileKey }
if (-not $Profile) { throw "Unknown active profile: $ProfileKey" }

$Game = (Resolve-Path $BarotraumaDir).Path
$SteamAppsDir = Split-Path (Split-Path $Game -Parent) -Parent
$WorkshopRoot = Join-Path $SteamAppsDir "workshop\content\602960"
$ProfileXml = Join-Path $Base ($Profile.Profile -replace '/', '\')
[xml]$Xml = Get-Content -Raw -Encoding UTF8 $ProfileXml
$Ids = @($Xml.mods.Workshop | ForEach-Object { [string]$_.id } | Where-Object { $_ -and $_.Trim() })
$LocalNames = @($Xml.mods.Local | ForEach-Object { [string]$_.name } | Where-Object { $_ -and $_.Trim() })

$Missing = @()
$Installed = @()
foreach ($id in $Ids) {
    $p = Join-Path $WorkshopRoot $id
    if (Test-Path $p) {
        $bytes = (Get-ChildItem -Recurse -File -ErrorAction SilentlyContinue $p | Measure-Object -Property Length -Sum).Sum
        $byteValue = if ($null -eq $bytes) { [int64]0 } else { [int64]$bytes }
        $Installed += [ordered]@{ id=$id; path=$p; bytes=$byteValue }
    } else {
        $Missing += $id
    }
}

$Exe = Join-Path $Game "Barotrauma.exe"
$ExeInfo = $null
if (Test-Path $Exe) {
    $v = (Get-Item $Exe).VersionInfo
    $ExeInfo = [ordered]@{
        ProductVersion = $v.ProductVersion
        FileVersion = $v.FileVersion
        LastWriteTimeUtc = (Get-Item $Exe).LastWriteTimeUtc.ToString("o")
    }
}

$Config = Join-Path $Game "config_player.xml"
$ConfigInfo = $null
if (Test-Path $Config) {
    try {
        [xml]$cx = Get-Content -Raw -Encoding UTF8 $Config
        $ConfigInfo = [ordered]@{
            version = [string]$cx.config.version
            language = [string]$cx.config.language
            regularPackages = @($cx.config.contentpackages.regularpackages.package | ForEach-Object { [string]$_.path })
        }
    } catch {
        $ConfigInfo = [ordered]@{ parseError=$_.Exception.Message }
    }
}

$QyzLocals = @()
$LocalModsDir = Join-Path $Game "LocalMods"
if (Test-Path $LocalModsDir) {
    Get-ChildItem $LocalModsDir -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -like "QYZ*" } | ForEach-Object {
        $fl = Join-Path $_.FullName "filelist.xml"
        $name = $_.Name
        $modversion = ""
        $gameversion = ""
        if (Test-Path $fl) {
            try {
                [xml]$fx = Get-Content -Raw -Encoding UTF8 $fl
                $name = [string]$fx.contentpackage.name
                $modversion = [string]$fx.contentpackage.modversion
                $gameversion = [string]$fx.contentpackage.gameversion
            } catch {}
        }
        $QyzLocals += [ordered]@{ directory=$_.Name; packageName=$name; modversion=$modversion; gameversion=$gameversion }
    }
}

$ModLists = @()
$ModListsDir = Join-Path $Game "ModLists"
if (Test-Path $ModListsDir) {
    $ModLists = @(Get-ChildItem $ModListsDir -File -Filter "*.xml" -ErrorAction SilentlyContinue | ForEach-Object {
        [ordered]@{ name=$_.Name; bytes=$_.Length; lastWriteTimeUtc=$_.LastWriteTimeUtc.ToString("o") }
    })
}

$DriveRoot = [System.IO.Path]::GetPathRoot($Game)
$Drive = Get-PSDrive -Name ($DriveRoot.TrimEnd('\').TrimEnd(':')) -ErrorAction SilentlyContinue
$Processes = @(Get-Process -Name "Barotrauma","DedicatedServer" -ErrorAction SilentlyContinue | ForEach-Object {
    [ordered]@{ name=$_.ProcessName; id=$_.Id; startTime=try{$_.StartTime.ToString("o")}catch{""} }
})

$Result = [ordered]@{
    generatedUtc = [DateTime]::UtcNow.ToString("o")
    profileKey = $ProfileKey
    gameDir = $Game
    exe = $ExeInfo
    config = $ConfigInfo
    processes = $Processes
    drive = if ($Drive) { [ordered]@{ root=$Drive.Root; freeBytes=[int64]$Drive.Free; usedBytes=[int64]$Drive.Used } } else { $null }
    workshopRoot = $WorkshopRoot
    profileWorkshopCount = $Ids.Count
    installedWorkshopCount = $Installed.Count
    missingWorkshopIds = $Missing
    requiredLocalPackageNames = $LocalNames
    installedQyzLocalPackages = $QyzLocals
    modLists = $ModLists
}

$json = $Result | ConvertTo-Json -Depth 8
if ($OutputJson) { $json | Set-Content -Encoding UTF8 $OutputJson }
$json
