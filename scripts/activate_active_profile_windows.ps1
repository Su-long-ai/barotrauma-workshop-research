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

if (Get-Process -Name "Barotrauma" -ErrorAction SilentlyContinue) {
    throw "Barotrauma is running. Close the client before activating a profile."
}

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

if ($ProfileKey -eq "BAROTRAUMA_3D") {
    $PatchScript = Join-Path $PSScriptRoot "patch_barotrauma3d_ignores_access_checks_windows.ps1"
    if (-not (Test-Path $PatchScript)) { throw "Required Barotrauma 3D patch script missing: $PatchScript" }
    if ($DryRun) {
        & $PatchScript -BarotraumaDir $BarotraumaDir -DryRun
    } else {
        & $PatchScript -BarotraumaDir $BarotraumaDir
    }
}

if ($ProfileKey -eq "KUBEK") {
    $PatchScript = Join-Path $PSScriptRoot "patch_kubek_352_direct_ui_windows.py"
    if (-not (Test-Path $PatchScript)) { throw "Required Kubek 3.5.2 UI patch script missing: $PatchScript" }
    $PatchArgs = @($PatchScript, "--barotrauma-dir", $BarotraumaDir)
    if ($DryRun) { $PatchArgs += "--dry-run" }
    & python @PatchArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Kubek 3.5.2 direct-UI patch failed with exit code $LASTEXITCODE"
    }
}
$Base = Join-Path $RepoRoot "projects\latest_unrestricted_cn_2026-12-07"
$IndexPathV4 = Join-Path $Base "profiles\ACTIVE_PROFILE_INDEX_V4.json"
$IndexPathV3 = Join-Path $Base "profiles\ACTIVE_PROFILE_INDEX_V3.json"
$IndexPath = if (Test-Path $IndexPathV4) { $IndexPathV4 } else { $IndexPathV3 }
$Index = Get-Content -Raw -Encoding UTF8 $IndexPath | ConvertFrom-Json
$Profile = $Index.profiles | Where-Object { $_.Key -eq $ProfileKey } | Select-Object -First 1
if (-not $Profile) { throw "Profile not found: $ProfileKey" }

$Game = (Resolve-Path $BarotraumaDir).Path
$ConfigPath = Join-Path $Game "config_player.xml"
if (-not (Test-Path $ConfigPath)) { throw "config_player.xml missing: $ConfigPath" }

$ProfilePath = Join-Path $Base (($Profile.Profile -replace '/', '\'))
if (-not (Test-Path $ProfilePath)) { throw "Profile XML missing: $ProfilePath" }
[xml]$ProfileXml = Get-Content -Raw -Encoding UTF8 $ProfilePath

$WorkshopInstalledRoot = Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed"
$LocalModsRoot = Join-Path $Game "LocalMods"

$LocalMap = @{}
if (Test-Path $LocalModsRoot) {
    Get-ChildItem $LocalModsRoot -Directory | ForEach-Object {
        $FileList = Join-Path $_.FullName "filelist.xml"
        if (Test-Path $FileList) {
            try {
                [xml]$LocalXml = Get-Content -Raw -Encoding UTF8 $FileList
                $Name = [string]$LocalXml.contentpackage.name
                if ($Name) {
                    $LocalMap[$Name] = [ordered]@{
                        Dir = $_.FullName
                        FileList = $FileList
                        Relative = ("LocalMods/" + $_.Name + "/filelist.xml")
                    }
                }
            } catch {}
        }
    }
}

$Desired = @()
$Missing = @()
foreach ($Node in $ProfileXml.mods.ChildNodes) {
    if ($Node.NodeType -ne [System.Xml.XmlNodeType]::Element) { continue }
    if ($Node.LocalName -eq "Vanilla") { continue }

    if ($Node.LocalName -eq "Local") {
        $Name = [string]$Node.GetAttribute("name")
        if (-not $LocalMap.ContainsKey($Name)) {
            $Missing += "Local:$Name"
            continue
        }
        $Desired += [ordered]@{
            Kind = "Local"
            Name = $Name
            Id = ""
            Path = [string]$LocalMap[$Name].Relative
        }
        continue
    }

    if ($Node.LocalName -eq "Workshop") {
        $Id = [string]$Node.GetAttribute("id")
        $Name = [string]$Node.GetAttribute("name")
        $FileList = Join-Path (Join-Path $WorkshopInstalledRoot $Id) "filelist.xml"
        if (-not (Test-Path $FileList)) {
            $Missing += "Workshop:$Id"
            continue
        }
        $Desired += [ordered]@{
            Kind = "Workshop"
            Name = $Name
            Id = $Id
            Path = ($FileList -replace '\\','/')
        }
        continue
    }
}

if ($Missing.Count -gt 0) {
    throw "Profile cannot be activated; missing installed packages: $($Missing -join ', ')"
}

[xml]$Config = Get-Content -Raw -Encoding UTF8 $ConfigPath
$Regular = $Config.config.contentpackages.regularpackages
if (-not $Regular) { throw "regularpackages node missing in config_player.xml" }

$CurrentPaths = @($Regular.package | ForEach-Object { [string]$_.path })
Write-Host "QYZ activate profile: $ProfileKey"
Write-Host "Profile: $ProfilePath"
Write-Host "Desired regular packages: $($Desired.Count)"
Write-Host "Current regular packages: $($CurrentPaths.Count)"

if ($DryRun) {
    foreach ($Entry in $Desired) {
        Write-Host ("{0} {1} {2}" -f $Entry.Kind, $Entry.Id, $Entry.Name)
    }
    Write-Host "DryRun: config_player.xml not changed."
    exit 0
}

$Stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$BackupRoot = Join-Path $Game "_QYZ_Backup\activation-$Stamp"
New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null
Copy-Item -Force $ConfigPath (Join-Path $BackupRoot "config_player.xml")

while ($Regular.HasChildNodes) {
    $null = $Regular.RemoveChild($Regular.FirstChild)
}

foreach ($Entry in $Desired) {
    $CommentText = if ($Entry.Kind -eq "Workshop") {
        "$($Entry.Name) [$($Entry.Id)]"
    } else {
        $Entry.Name
    }
    $null = $Regular.AppendChild($Config.CreateComment($CommentText))
    $Package = $Config.CreateElement("package")
    $Package.SetAttribute("path", [string]$Entry.Path)
    $null = $Regular.AppendChild($Package)
}

$Settings = New-Object System.Xml.XmlWriterSettings
$Settings.Indent = $true
$Settings.Encoding = New-Object System.Text.UTF8Encoding($true)
$Writer = [System.Xml.XmlWriter]::Create($ConfigPath, $Settings)
try {
    $Config.Save($Writer)
} finally {
    $Writer.Close()
}

[xml]$Verify = Get-Content -Raw -Encoding UTF8 $ConfigPath
$ActualPaths = @($Verify.config.contentpackages.regularpackages.package | ForEach-Object { [string]$_.path })
if ($ActualPaths.Count -ne $Desired.Count) {
    throw "Activation verification failed: expected $($Desired.Count) regular packages, got $($ActualPaths.Count)"
}
for ($i = 0; $i -lt $Desired.Count; $i++) {
    if ($ActualPaths[$i] -ne [string]$Desired[$i].Path) {
        throw "Activation order verification failed at index $i"
    }
}

$Result = [ordered]@{
    ActivatedAtUtc = [DateTime]::UtcNow.ToString("o")
    ProfileKey = $ProfileKey
    ProfileSource = $ProfilePath
    ConfigPath = $ConfigPath
    BackupRoot = $BackupRoot
    RegularPackageCount = $Desired.Count
    LocalCount = @($Desired | Where-Object { $_.Kind -eq "Local" }).Count
    WorkshopCount = @($Desired | Where-Object { $_.Kind -eq "Workshop" }).Count
    Packages = $Desired
}

$ResultPath = Join-Path $Game "QYZ_LAST_ACTIVATION.json"
$Result | ConvertTo-Json -Depth 7 | Set-Content -Encoding UTF8 $ResultPath
$Result | ConvertTo-Json -Depth 7
