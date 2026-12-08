param(
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

if ((-not $DryRun) -and (Get-Process -Name "Barotrauma" -ErrorAction SilentlyContinue)) {
    throw "Barotrauma is running. Close the client before applying the active fleet profile. -DryRun remains safe while the client is running."
}

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Base = Join-Path $RepoRoot "projects\latest_unrestricted_cn_2026-12-07"
$FleetRoot = Join-Path $Base "fleet"
$ActiveIndexPath = Join-Path $FleetRoot "ACTIVE_FLEET_INDEX_V1.json"
$GeneratedRegistryPath = Join-Path $FleetRoot "GENERATED_LOCAL_PACKAGES_V1.json"

if (-not (Test-Path $ActiveIndexPath)) { throw "Active fleet index missing: $ActiveIndexPath" }
if (-not (Test-Path $GeneratedRegistryPath)) { throw "Generated fleet package registry missing: $GeneratedRegistryPath" }

$Active = Get-Content -Raw -Encoding UTF8 $ActiveIndexPath | ConvertFrom-Json
if ([string]$Active.status -ne "ACCEPTED") { throw "Active fleet index is not ACCEPTED." }
if ([int]$Active.deployable_ship_count -ne 8) { throw "Active fleet is not the expected eight-vessel accepted roster." }

$ProfileRel = [string]$Active.profile
$ProfilePath = Join-Path $RepoRoot ($ProfileRel.Replace('/','\'))
if (-not (Test-Path $ProfilePath)) { throw "Active fleet profile missing: $ProfilePath" }
[xml]$ProfileXml = Get-Content -Raw -Encoding UTF8 $ProfilePath

$GeneratedRegistry = Get-Content -Raw -Encoding UTF8 $GeneratedRegistryPath | ConvertFrom-Json
$GeneratedMap = @{}
foreach ($p in $GeneratedRegistry.packages.PSObject.Properties) {
    $GeneratedMap[$p.Name] = $p.Value
}

$Game = (Resolve-Path $BarotraumaDir).Path
$ConfigPath = Join-Path $Game "config_player.xml"
if (-not (Test-Path $ConfigPath)) { throw "config_player.xml missing: $ConfigPath" }

$LocalModsRoot = Join-Path $Game "LocalMods"
$ModListsRoot = Join-Path $Game "ModLists"
$SteamAppsDir = Split-Path (Split-Path $Game -Parent) -Parent
$WorkshopRoot = Join-Path $SteamAppsDir "workshop\content\602960"
$WorkshopInstalledRoot = Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed"

# Discover additional Workshop roots already referenced by the user's current config.
# This reuses existing SteamCMD/cache trees without making them active automatically.
$WorkshopSearchRoots = New-Object System.Collections.Generic.List[string]
foreach ($root in @($WorkshopInstalledRoot,$WorkshopRoot)) {
    if ($root -and (Test-Path $root) -and (-not $WorkshopSearchRoots.Contains($root))) {
        $WorkshopSearchRoots.Add($root)
    }
}
try {
    [xml]$ExistingConfigForRoots = Get-Content -Raw -Encoding UTF8 $ConfigPath
    foreach ($pkg in @($ExistingConfigForRoots.config.contentpackages.regularpackages.package)) {
        $raw = [string]$pkg.path
        if (-not $raw) { continue }
        $normalized = $raw.Replace('/','\')
        if ($normalized -match '^(.*\\(?:workshop\\content\\602960|WorkshopMods\\Installed))\\\d+\\filelist\.xmlif (-not (Test-Path $Materializer)) { throw "Fleet materializer missing: $Materializer" }

# Repository-owned static local-support packages.
$RepoLocalMap = @{}
$LocalSupportRoot = Join-Path $Base "local_support"
if (Test-Path $LocalSupportRoot) {
    Get-ChildItem $LocalSupportRoot -Directory | ForEach-Object {
        $fl = Join-Path $_.FullName "filelist.xml"
        if (Test-Path $fl) {
            try {
                [xml]$x = Get-Content -Raw -Encoding UTF8 $fl
                $n = [string]$x.contentpackage.name
                if ($n) { $RepoLocalMap[$n] = $_.FullName }
            } catch {}
        }
    }
}

function Resolve-WorkshopFileList([string]$Id) {
    foreach ($root in $WorkshopSearchRoots) {
        $fl = Join-Path (Join-Path $root $Id) "filelist.xml"
        if (Test-Path $fl) { return $fl }
    }
    return $null
}

function Resolve-GeneratedSourceRoot([string]$SourceId) {
    foreach ($root in $WorkshopSearchRoots) {
        $candidate = Join-Path $root $SourceId
        if (Test-Path (Join-Path $candidate "filelist.xml")) { return $root }
    }
    return $null
}

$Plan = @()
$Missing = @()
foreach ($Node in $ProfileXml.mods.ChildNodes) {
    if ($Node.NodeType -ne [System.Xml.XmlNodeType]::Element) { continue }
    if ($Node.LocalName -eq "Vanilla") { continue }

    if ($Node.LocalName -eq "Workshop") {
        $Id = [string]$Node.GetAttribute("id")
        $Name = [string]$Node.GetAttribute("name")
        $fl = Resolve-WorkshopFileList $Id
        if (-not $fl) {
            $Missing += "Workshop:$Id"
            continue
        }
        $Plan += [ordered]@{
            Kind = "Workshop"
            Name = $Name
            Id = $Id
            FileList = $fl
            RelativePath = ([string]$fl).Replace('\','/')
            Action = "UseInstalled"
        }
        continue
    }

    if ($Node.LocalName -eq "Local") {
        $Name = [string]$Node.GetAttribute("name")
        if ($RepoLocalMap.ContainsKey($Name)) {
            $src = [string]$RepoLocalMap[$Name]
            $leaf = Split-Path $src -Leaf
            $dst = Join-Path $LocalModsRoot $leaf
            $Plan += [ordered]@{
                Kind = "Local"
                Name = $Name
                Id = ""
                Source = $src
                Destination = $dst
                FileList = (Join-Path $dst "filelist.xml")
                RelativePath = ("LocalMods/" + $leaf + "/filelist.xml")
                Action = "CopyRepoLocal"
            }
            continue
        }

        if ($GeneratedMap.ContainsKey($Name)) {
            $rec = $GeneratedMap[$Name]
            $sourceId = [string]$rec.source_workshop_id
            $root = Resolve-GeneratedSourceRoot $sourceId
            if (-not $root) {
                $Missing += "GeneratedSource:${Name}:$sourceId"
                continue
            }
            $folder = [string]$rec.install_folder
            if (-not $folder) { $folder = ($Name -replace '[^A-Za-z0-9._-]','_') }
            $dst = Join-Path $LocalModsRoot $folder
            $Plan += [ordered]@{
                Kind = "Local"
                Name = $Name
                Id = $sourceId
                WorkshopContentRoot = $root
                Destination = $dst
                FileList = (Join-Path $dst "filelist.xml")
                RelativePath = ("LocalMods/" + $folder + "/filelist.xml")
                Action = "GenerateFleetLocal"
            }
            continue
        }

        $Missing += "Local:$Name"
    }
}

if ($Missing.Count -gt 0) {
    throw "Active fleet cannot be materialized; missing sources: $($Missing -join ', ')"
}

Write-Host "QYZ active fleet source: $($Active.source)"
Write-Host "Profile: $ProfilePath"
Write-Host "Deployable ships: $($Active.deployable_ship_count)"
Write-Host "Workshop search roots:"
foreach ($root in $WorkshopSearchRoots) { Write-Host "  $root" }
Write-Host "Regular packages: $($Plan.Count)"
foreach ($e in $Plan) {
    Write-Host ("{0,-18} {1,-22} {2}" -f $e.Action,$e.Id,$e.Name)
}

if ($DryRun) {
    Write-Host "DryRun: all required sources resolved; no files changed."
    exit 0
}

$Stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$BackupRoot = Join-Path $Game "_QYZ_Backup\fleet-$Stamp"
$TempRoot = Join-Path $env:TEMP ("QYZ-Fleet-" + $Stamp)
New-Item -ItemType Directory -Force -Path $BackupRoot,$TempRoot,$LocalModsRoot,$ModListsRoot | Out-Null
Copy-Item -Force $ConfigPath (Join-Path $BackupRoot "config_player.xml")

$InstalledLocals = @()
foreach ($e in $Plan) {
    if ($e.Kind -ne "Local") { continue }
    $dst = [string]$e.Destination
    if (Test-Path $dst) {
        $backupLeaf = Split-Path $dst -Leaf
        Copy-Item -Recurse -Force $dst (Join-Path $BackupRoot $backupLeaf)
        Remove-Item -Recurse -Force $dst
    }

    if ($e.Action -eq "CopyRepoLocal") {
        Copy-Item -Recurse -Force ([string]$e.Source) $dst
    } elseif ($e.Action -eq "GenerateFleetLocal") {
        $tmpOut = Join-Path $TempRoot (Split-Path $dst -Leaf)
        $tmpManifest = Join-Path $TempRoot ((Split-Path $dst -Leaf) + "_BUILD_MANIFEST.json")
        $args = @(
            $Materializer,
            "--name", [string]$e.Name,
            "--workshop-content-root", [string]$e.WorkshopContentRoot,
            "--out", $tmpOut,
            "--manifest", $tmpManifest
        )
        & python @args
        if ($LASTEXITCODE -ne 0) {
            throw "Generated fleet package failed: $($e.Name) (exit $LASTEXITCODE)"
        }
        if (-not (Test-Path (Join-Path $tmpOut "filelist.xml"))) {
            throw "Generated fleet package missing filelist.xml: $($e.Name)"
        }
        Copy-Item -Recurse -Force $tmpOut $dst
    }
    if (-not (Test-Path ([string]$e.FileList))) {
        throw "Installed Local package missing filelist.xml: $($e.Name)"
    }
    [xml]$localXml = Get-Content -Raw -Encoding UTF8 ([string]$e.FileList)
    if ([string]$localXml.contentpackage.name -ne [string]$e.Name) {
        throw "Installed Local package name mismatch for $($e.Name)"
    }
    $InstalledLocals += [string]$e.Name
}

[xml]$Config = Get-Content -Raw -Encoding UTF8 $ConfigPath
$Regular = $Config.config.contentpackages.regularpackages
if (-not $Regular) { throw "regularpackages node missing in config_player.xml" }
while ($Regular.HasChildNodes) { $null = $Regular.RemoveChild($Regular.FirstChild) }

foreach ($e in $Plan) {
    $comment = if ($e.Kind -eq "Workshop") { "$($e.Name) [$($e.Id)]" } else { [string]$e.Name }
    $null = $Regular.AppendChild($Config.CreateComment($comment))
    $pkg = $Config.CreateElement("package")
    $pathValue = if ($e.Kind -eq "Workshop") { ([string]$e.FileList).Replace('\','/') } else { [string]$e.RelativePath }
    $pkg.SetAttribute("path",$pathValue)
    $null = $Regular.AppendChild($pkg)
}

$Settings = New-Object System.Xml.XmlWriterSettings
$Settings.Indent = $true
$Settings.Encoding = New-Object System.Text.UTF8Encoding($true)
$Writer = [System.Xml.XmlWriter]::Create($ConfigPath,$Settings)
try { $Config.Save($Writer) } finally { $Writer.Close() }

[xml]$Verify = Get-Content -Raw -Encoding UTF8 $ConfigPath
$Actual = @($Verify.config.contentpackages.regularpackages.package | ForEach-Object { [string]$_.path })
if ($Actual.Count -ne $Plan.Count) {
    throw "Fleet activation verification failed: expected $($Plan.Count), got $($Actual.Count)"
}
for ($i=0; $i -lt $Plan.Count; $i++) {
    $expect = if ($Plan[$i].Kind -eq "Workshop") { ([string]$Plan[$i].FileList -replace '\','/') } else { [string]$Plan[$i].RelativePath }
    if ($Actual[$i] -ne $expect) { throw "Fleet activation order mismatch at index $i" }
}

$ListTarget = Join-Path $ModListsRoot (Split-Path $ProfilePath -Leaf)
Copy-Item -Force $ProfilePath $ListTarget

$Result = [ordered]@{
    AppliedAtUtc = [DateTime]::UtcNow.ToString("o")
    ActiveFleetSource = [string]$Active.source
    ActiveIndex = $ActiveIndexPath
    ProfileSource = $ProfilePath
    ProfileCopy = $ListTarget
    ConfigPath = $ConfigPath
    BackupRoot = $BackupRoot
    PackageCount = $Plan.Count
    GeneratedOrCopiedLocalPackages = $InstalledLocals
    DeployableShipCount = [int]$Active.deployable_ship_count
    RuntimeEvidence = [string]$Active.runtime_evidence
    Packages = $Plan
}
$ResultPath = Join-Path $Game "QYZ_LAST_FLEET_ACTIVATION.json"
$Result | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 $ResultPath
$Result | ConvertTo-Json -Depth 8
) {
            $candidate = $Matches[1]
            if ((Test-Path $candidate) -and (-not $WorkshopSearchRoots.Contains($candidate))) {
                $WorkshopSearchRoots.Add($candidate)
            }
        }
    }
} catch {}

$Materializer = Join-Path $RepoRoot "scripts\fleet_materialize_local_package.py"
if (-not (Test-Path $Materializer)) { throw "Fleet materializer missing: $Materializer" }

# Repository-owned static local-support packages.
$RepoLocalMap = @{}
$LocalSupportRoot = Join-Path $Base "local_support"
if (Test-Path $LocalSupportRoot) {
    Get-ChildItem $LocalSupportRoot -Directory | ForEach-Object {
        $fl = Join-Path $_.FullName "filelist.xml"
        if (Test-Path $fl) {
            try {
                [xml]$x = Get-Content -Raw -Encoding UTF8 $fl
                $n = [string]$x.contentpackage.name
                if ($n) { $RepoLocalMap[$n] = $_.FullName }
            } catch {}
        }
    }
}

function Resolve-WorkshopFileList([string]$Id) {
    $installed = Join-Path (Join-Path $WorkshopInstalledRoot $Id) "filelist.xml"
    if (Test-Path $installed) { return $installed }
    $steam = Join-Path (Join-Path $WorkshopRoot $Id) "filelist.xml"
    if (Test-Path $steam) { return $steam }
    return $null
}

function Resolve-GeneratedSourceRoot([string]$SourceId) {
    $steam = Join-Path $WorkshopRoot $SourceId
    if (Test-Path (Join-Path $steam "filelist.xml")) { return $WorkshopRoot }
    $installed = Join-Path $WorkshopInstalledRoot $SourceId
    if (Test-Path (Join-Path $installed "filelist.xml")) { return $WorkshopInstalledRoot }
    return $null
}

$Plan = @()
$Missing = @()
foreach ($Node in $ProfileXml.mods.ChildNodes) {
    if ($Node.NodeType -ne [System.Xml.XmlNodeType]::Element) { continue }
    if ($Node.LocalName -eq "Vanilla") { continue }

    if ($Node.LocalName -eq "Workshop") {
        $Id = [string]$Node.GetAttribute("id")
        $Name = [string]$Node.GetAttribute("name")
        $fl = Resolve-WorkshopFileList $Id
        if (-not $fl) {
            $Missing += "Workshop:$Id"
            continue
        }
        $Plan += [ordered]@{
            Kind = "Workshop"
            Name = $Name
            Id = $Id
            FileList = $fl
            RelativePath = ([string]$fl).Replace('\','/')
            Action = "UseInstalled"
        }
        continue
    }

    if ($Node.LocalName -eq "Local") {
        $Name = [string]$Node.GetAttribute("name")
        if ($RepoLocalMap.ContainsKey($Name)) {
            $src = [string]$RepoLocalMap[$Name]
            $leaf = Split-Path $src -Leaf
            $dst = Join-Path $LocalModsRoot $leaf
            $Plan += [ordered]@{
                Kind = "Local"
                Name = $Name
                Id = ""
                Source = $src
                Destination = $dst
                FileList = (Join-Path $dst "filelist.xml")
                RelativePath = ("LocalMods/" + $leaf + "/filelist.xml")
                Action = "CopyRepoLocal"
            }
            continue
        }

        if ($GeneratedMap.ContainsKey($Name)) {
            $rec = $GeneratedMap[$Name]
            $sourceId = [string]$rec.source_workshop_id
            $root = Resolve-GeneratedSourceRoot $sourceId
            if (-not $root) {
                $Missing += "GeneratedSource:${Name}:$sourceId"
                continue
            }
            $folder = [string]$rec.install_folder
            if (-not $folder) { $folder = ($Name -replace '[^A-Za-z0-9._-]','_') }
            $dst = Join-Path $LocalModsRoot $folder
            $Plan += [ordered]@{
                Kind = "Local"
                Name = $Name
                Id = $sourceId
                WorkshopContentRoot = $root
                Destination = $dst
                FileList = (Join-Path $dst "filelist.xml")
                RelativePath = ("LocalMods/" + $folder + "/filelist.xml")
                Action = "GenerateFleetLocal"
            }
            continue
        }

        $Missing += "Local:$Name"
    }
}

if ($Missing.Count -gt 0) {
    throw "Active fleet cannot be materialized; missing sources: $($Missing -join ', ')"
}

Write-Host "QYZ active fleet source: $($Active.source)"
Write-Host "Profile: $ProfilePath"
Write-Host "Deployable ships: $($Active.deployable_ship_count)"
Write-Host "Regular packages: $($Plan.Count)"
foreach ($e in $Plan) {
    Write-Host ("{0,-18} {1,-22} {2}" -f $e.Action,$e.Id,$e.Name)
}

if ($DryRun) {
    Write-Host "DryRun: all required sources resolved; no files changed."
    exit 0
}

$Stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$BackupRoot = Join-Path $Game "_QYZ_Backup\fleet-$Stamp"
$TempRoot = Join-Path $env:TEMP ("QYZ-Fleet-" + $Stamp)
New-Item -ItemType Directory -Force -Path $BackupRoot,$TempRoot,$LocalModsRoot,$ModListsRoot | Out-Null
Copy-Item -Force $ConfigPath (Join-Path $BackupRoot "config_player.xml")

$InstalledLocals = @()
foreach ($e in $Plan) {
    if ($e.Kind -ne "Local") { continue }
    $dst = [string]$e.Destination
    if (Test-Path $dst) {
        $backupLeaf = Split-Path $dst -Leaf
        Copy-Item -Recurse -Force $dst (Join-Path $BackupRoot $backupLeaf)
        Remove-Item -Recurse -Force $dst
    }

    if ($e.Action -eq "CopyRepoLocal") {
        Copy-Item -Recurse -Force ([string]$e.Source) $dst
    } elseif ($e.Action -eq "GenerateFleetLocal") {
        $tmpOut = Join-Path $TempRoot (Split-Path $dst -Leaf)
        $tmpManifest = Join-Path $TempRoot ((Split-Path $dst -Leaf) + "_BUILD_MANIFEST.json")
        $args = @(
            $Materializer,
            "--name", [string]$e.Name,
            "--workshop-content-root", [string]$e.WorkshopContentRoot,
            "--out", $tmpOut,
            "--manifest", $tmpManifest
        )
        & python @args
        if ($LASTEXITCODE -ne 0) {
            throw "Generated fleet package failed: $($e.Name) (exit $LASTEXITCODE)"
        }
        if (-not (Test-Path (Join-Path $tmpOut "filelist.xml"))) {
            throw "Generated fleet package missing filelist.xml: $($e.Name)"
        }
        Copy-Item -Recurse -Force $tmpOut $dst
    }
    if (-not (Test-Path ([string]$e.FileList))) {
        throw "Installed Local package missing filelist.xml: $($e.Name)"
    }
    [xml]$localXml = Get-Content -Raw -Encoding UTF8 ([string]$e.FileList)
    if ([string]$localXml.contentpackage.name -ne [string]$e.Name) {
        throw "Installed Local package name mismatch for $($e.Name)"
    }
    $InstalledLocals += [string]$e.Name
}

[xml]$Config = Get-Content -Raw -Encoding UTF8 $ConfigPath
$Regular = $Config.config.contentpackages.regularpackages
if (-not $Regular) { throw "regularpackages node missing in config_player.xml" }
while ($Regular.HasChildNodes) { $null = $Regular.RemoveChild($Regular.FirstChild) }

foreach ($e in $Plan) {
    $comment = if ($e.Kind -eq "Workshop") { "$($e.Name) [$($e.Id)]" } else { [string]$e.Name }
    $null = $Regular.AppendChild($Config.CreateComment($comment))
    $pkg = $Config.CreateElement("package")
    $pathValue = if ($e.Kind -eq "Workshop") { ([string]$e.FileList).Replace('\','/') } else { [string]$e.RelativePath }
    $pkg.SetAttribute("path",$pathValue)
    $null = $Regular.AppendChild($pkg)
}

$Settings = New-Object System.Xml.XmlWriterSettings
$Settings.Indent = $true
$Settings.Encoding = New-Object System.Text.UTF8Encoding($true)
$Writer = [System.Xml.XmlWriter]::Create($ConfigPath,$Settings)
try { $Config.Save($Writer) } finally { $Writer.Close() }

[xml]$Verify = Get-Content -Raw -Encoding UTF8 $ConfigPath
$Actual = @($Verify.config.contentpackages.regularpackages.package | ForEach-Object { [string]$_.path })
if ($Actual.Count -ne $Plan.Count) {
    throw "Fleet activation verification failed: expected $($Plan.Count), got $($Actual.Count)"
}
for ($i=0; $i -lt $Plan.Count; $i++) {
    $expect = if ($Plan[$i].Kind -eq "Workshop") { ([string]$Plan[$i].FileList -replace '\','/') } else { [string]$Plan[$i].RelativePath }
    if ($Actual[$i] -ne $expect) { throw "Fleet activation order mismatch at index $i" }
}

$ListTarget = Join-Path $ModListsRoot (Split-Path $ProfilePath -Leaf)
Copy-Item -Force $ProfilePath $ListTarget

$Result = [ordered]@{
    AppliedAtUtc = [DateTime]::UtcNow.ToString("o")
    ActiveFleetSource = [string]$Active.source
    ActiveIndex = $ActiveIndexPath
    ProfileSource = $ProfilePath
    ProfileCopy = $ListTarget
    ConfigPath = $ConfigPath
    BackupRoot = $BackupRoot
    PackageCount = $Plan.Count
    GeneratedOrCopiedLocalPackages = $InstalledLocals
    DeployableShipCount = [int]$Active.deployable_ship_count
    RuntimeEvidence = [string]$Active.runtime_evidence
    Packages = $Plan
}
$ResultPath = Join-Path $Game "QYZ_LAST_FLEET_ACTIVATION.json"
$Result | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 $ResultPath
$Result | ConvertTo-Json -Depth 8
