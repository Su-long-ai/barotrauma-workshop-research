param(
    [ValidateSet("Status","Sync","Install","Activate","Rollback")]
    [string]$Action = "Status",
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [string]$SteamCmdDir = "D:\baro_mod_sources\steamcmd",
    [ValidateSet("Recommended","Kubek","MissingNo","NoDebug")]
    [string]$Variant = "Recommended",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Base = Join-Path $RepoRoot "projects\latest_unrestricted_cn_2026-12-07"
$ProfileFiles = @{
    Recommended = "QYZ_TEST_QOL_STAGING_RECOMMENDED_V1.xml"
    Kubek = "QYZ_TEST_QOL_STAGING_KUBEK_V1.xml"
    MissingNo = "QYZ_TEST_MISSING_NO_QOL_V1.xml"
    NoDebug = "QYZ_TEST_NO_DEBUG_CONSOLE_QOL_V1.xml"
}
$ProfileFile = [string]$ProfileFiles[$Variant]
$ProfilePath = Join-Path $Base ("qol\profiles\" + $ProfileFile)
if (-not (Test-Path $ProfilePath)) { throw "Staging profile missing: $ProfilePath" }

$Game = (Resolve-Path $BarotraumaDir).Path
$ConfigPath = Join-Path $Game "config_player.xml"
$StateFile = if ($Variant -eq "Recommended") { "QYZ_QOL_STAGING_STATE.json" } else { "QYZ_QOL_STAGING_STATE_$Variant.json" }
$StatePath = Join-Path $Game $StateFile
$LocalModsRoot = Join-Path $Game "LocalMods"
$ModListsRoot = Join-Path $Game "ModLists"
$SteamApps = Split-Path (Split-Path $Game -Parent) -Parent
$SteamRoot = Split-Path $SteamApps -Parent
$WorkshopRoot = Join-Path $SteamApps "workshop\content\602960"
$InstalledRoot = Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed"

[xml]$Profile = Get-Content -Raw -Encoding UTF8 $ProfilePath
$Workshop = @($Profile.mods.Workshop | ForEach-Object {
    [pscustomobject]@{ Id = [string]$_.id; Name = [string]$_.name }
})
$LocalNames = @($Profile.mods.Local | ForEach-Object { [string]$_.name } | Where-Object { $_ })

$LocalMap = @{}
Get-ChildItem (Join-Path $Base "local_support") -Directory -ErrorAction SilentlyContinue | ForEach-Object {
    $fl = Join-Path $_.FullName "filelist.xml"
    if (Test-Path $fl) {
        try {
            [xml]$x = Get-Content -Raw -Encoding UTF8 $fl
            $n = [string]$x.contentpackage.name
            if ($n) { $LocalMap[$n] = $_.FullName }
        } catch {}
    }
}

$Processes = @(Get-Process -Name "Barotrauma","DedicatedServer" -ErrorAction SilentlyContinue)
$MissingLocal = @($LocalNames | Where-Object { -not $LocalMap.ContainsKey($_) })
$WorkshopStatus = @($Workshop | ForEach-Object {
    $steam = Join-Path (Join-Path $WorkshopRoot $_.Id) "filelist.xml"
    $installed = Join-Path (Join-Path $InstalledRoot $_.Id) "filelist.xml"
    [pscustomobject]@{
        Id = $_.Id
        Name = $_.Name
        SteamPresent = Test-Path $steam
        InstalledPresent = Test-Path $installed
        SteamFileList = $steam
        InstalledFileList = $installed
    }
})
$MissingSteam = @($WorkshopStatus | Where-Object { -not $_.SteamPresent } | ForEach-Object { $_.Id })
$MissingInstalled = @($WorkshopStatus | Where-Object { -not $_.InstalledPresent } | ForEach-Object { $_.Id })

function Write-Result([hashtable]$Extra = @{}) {
    $result = [ordered]@{
        GeneratedUtc = [DateTime]::UtcNow.ToString("o")
        Action = $Action
        Variant = $Variant
        DryRun = [bool]$DryRun
        Profile = $ProfilePath
        GameDir = $Game
        RunningProcesses = @($Processes | ForEach-Object {
            [ordered]@{ Name=$_.ProcessName; Id=$_.Id; MainWindowTitle=$_.MainWindowTitle }
        })
        WorkshopCount = $Workshop.Count
        LocalPackageCount = $LocalNames.Count
        MissingSteamWorkshopIds = $MissingSteam
        MissingInstalledWorkshopIds = $MissingInstalled
        MissingLocalPackages = $MissingLocal
        SafeToMutate = ($Processes.Count -eq 0)
    }
    foreach ($k in $Extra.Keys) { $result[$k] = $Extra[$k] }
    $result | ConvertTo-Json -Depth 8
}

function Assert-Stopped {
    if ($Processes.Count -gt 0) {
        Write-Result @{ Blocker = "GAME_OR_SERVER_RUNNING"; Mutated = $false }
        throw "Refusing staging mutation while Barotrauma/DedicatedServer is running."
    }
}

function Resolve-InstalledFileList([string]$Id) {
    $p = Join-Path (Join-Path $InstalledRoot $Id) "filelist.xml"
    if (Test-Path $p) { return $p }
    $steam = Join-Path (Join-Path $WorkshopRoot $Id) "filelist.xml"
    if (Test-Path $steam) { return $steam }
    return $null
}

if ($Action -eq "Status") {
    Write-Result @{ ReadyForInstall = ($MissingSteam.Count -eq 0 -and $MissingLocal.Count -eq 0); Mutated = $false }
    exit 0
}

if ($Action -eq "Sync") {
    Assert-Stopped
    if ($MissingLocal.Count -gt 0) { throw "Repository local support missing: $($MissingLocal -join ', ')" }
    if ($MissingSteam.Count -eq 0) {
        Write-Result @{ Synced = @(); Mutated = $false; ReadyForInstall = $true }
        exit 0
    }
    if ($DryRun) {
        Write-Result @{ WouldSync = $MissingSteam; Mutated = $false }
        exit 0
    }

    New-Item -ItemType Directory -Force -Path $SteamCmdDir | Out-Null
    $SteamCmd = Join-Path $SteamCmdDir "steamcmd.exe"
    if (-not (Test-Path $SteamCmd)) { throw "steamcmd.exe missing: $SteamCmd" }

    $ScriptFile = Join-Path $env:TEMP "qyz-qol-staging-workshop.txt"
    "@ShutdownOnFailedCommand 0" | Set-Content -Encoding ASCII $ScriptFile
    "force_install_dir $SteamRoot" | Add-Content -Encoding ASCII $ScriptFile
    "login anonymous" | Add-Content -Encoding ASCII $ScriptFile
    foreach ($id in $MissingSteam) { "workshop_download_item 602960 $id validate" | Add-Content -Encoding ASCII $ScriptFile }
    "quit" | Add-Content -Encoding ASCII $ScriptFile

    $oldNative = $PSNativeCommandUseErrorActionPreference
    $PSNativeCommandUseErrorActionPreference = $false
    $oldError = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    & $SteamCmd +runscript $ScriptFile
    $steamExit = $LASTEXITCODE
    $ErrorActionPreference = $oldError
    $PSNativeCommandUseErrorActionPreference = $oldNative
    $global:LASTEXITCODE = 0

    $stillMissing = @($Workshop | Where-Object {
        -not (Test-Path (Join-Path (Join-Path $WorkshopRoot $_.Id) "filelist.xml"))
    } | ForEach-Object { $_.Id })

    Write-Result @{
        SteamCmdExit = $steamExit
        Requested = $MissingSteam
        MissingAfter = $stillMissing
        Mutated = $true
        ReadyForInstall = ($stillMissing.Count -eq 0)
    }
    if ($stillMissing.Count -gt 0) { exit 2 }
    exit 0
}

if ($Action -eq "Install") {
    Assert-Stopped
    if ($MissingLocal.Count -gt 0) { throw "Repository local support missing: $($MissingLocal -join ', ')" }
    if ($MissingSteam.Count -gt 0) { throw "Workshop items missing from Steam root: $($MissingSteam -join ', '). Run -Action Sync first." }
    if (Test-Path $StatePath) {
        $existingState = Get-Content -Raw -Encoding UTF8 $StatePath | ConvertFrom-Json
        Write-Result @{
            ExistingState = $StatePath
            ExistingBackupRoot = [string]$existingState.BackupRoot
            AlreadyInstalled = $true
            Mutated = $false
        }
        exit 0
    }
    if ($DryRun) {
        Write-Result @{ WouldInstallLocal = $LocalNames; WouldInstallModList = (Split-Path $ProfilePath -Leaf); Mutated = $false }
        exit 0
    }

    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $backup = Join-Path $Game "_QYZ_Backup\qol-staging-$stamp"
    New-Item -ItemType Directory -Force -Path $backup,$LocalModsRoot,$ModListsRoot | Out-Null

    if (Test-Path $ConfigPath) { Copy-Item -Force $ConfigPath (Join-Path $backup "config_player.xml") }

    $installedLocalDirs = @()
    foreach ($name in $LocalNames) {
        $src = $LocalMap[$name]
        $leaf = Split-Path $src -Leaf
        $dst = Join-Path $LocalModsRoot $leaf
        if (Test-Path $dst) {
            $existingBackup = Join-Path $backup ("LocalMods_" + $leaf)
            Copy-Item -Recurse -Force $dst $existingBackup
            Remove-Item -Recurse -Force $dst
        }
        Copy-Item -Recurse -Force $src $dst
        $installedLocalDirs += $dst
    }

    $modList = Join-Path $ModListsRoot $ProfileFile
    if (Test-Path $modList) { Copy-Item -Force $modList (Join-Path $backup $ProfileFile) }
    Copy-Item -Force $ProfilePath $modList

    $state = [ordered]@{
        InstalledUtc = [DateTime]::UtcNow.ToString("o")
        Profile = $ProfilePath
        BackupRoot = $backup
        ConfigBackup = if (Test-Path (Join-Path $backup "config_player.xml")) { Join-Path $backup "config_player.xml" } else { $null }
        InstalledLocalDirs = $installedLocalDirs
        ModList = $modList
        Activated = $false
    }
    $state | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 $StatePath
    Write-Result @{ BackupRoot=$backup; InstalledLocalDirs=$installedLocalDirs; ModList=$modList; Mutated=$true }
    exit 0
}

if ($Action -eq "Activate") {
    Assert-Stopped
    if (-not (Test-Path $StatePath)) { throw "Run -Action Install before Activate." }
    if (-not (Test-Path $ConfigPath)) { throw "config_player.xml missing: $ConfigPath" }

    $desired = @()
    foreach ($node in $Profile.mods.ChildNodes) {
        if ($node.NodeType -ne [System.Xml.XmlNodeType]::Element -or $node.LocalName -eq "Vanilla") { continue }
        if ($node.LocalName -eq "Local") {
            $name = [string]$node.GetAttribute("name")
            $src = $LocalMap[$name]
            if (-not $src) { throw "Local support missing: $name" }
            $leaf = Split-Path $src -Leaf
            $fl = Join-Path (Join-Path $LocalModsRoot $leaf) "filelist.xml"
            if (-not (Test-Path $fl)) { throw "Installed local package missing: $fl" }
            $desired += [pscustomobject]@{ Kind="Local"; Name=$name; Id=""; Path=("LocalMods/" + $leaf + "/filelist.xml") }
        } elseif ($node.LocalName -eq "Workshop") {
            $id = [string]$node.GetAttribute("id")
            $name = [string]$node.GetAttribute("name")
            $fl = Resolve-InstalledFileList $id
            if (-not $fl) { throw "Workshop package missing: $id" }
            $desired += [pscustomobject]@{ Kind="Workshop"; Name=$name; Id=$id; Path=($fl -replace '\\','/') }
        }
    }

    if ($DryRun) {
        Write-Result @{ DesiredPackageCount=$desired.Count; DesiredPackages=$desired; Mutated=$false }
        exit 0
    }

    $state = Get-Content -Raw -Encoding UTF8 $StatePath | ConvertFrom-Json
    if (-not $state.ConfigBackup -and (Test-Path $ConfigPath)) {
        $cfgBackup = Join-Path ([string]$state.BackupRoot) "config_player.xml"
        Copy-Item -Force $ConfigPath $cfgBackup
        $state.ConfigBackup = $cfgBackup
    }

    [xml]$cfg = Get-Content -Raw -Encoding UTF8 $ConfigPath
    $regular = $cfg.config.contentpackages.regularpackages
    if (-not $regular) { throw "regularpackages missing from config_player.xml" }
    while ($regular.HasChildNodes) { $null = $regular.RemoveChild($regular.FirstChild) }
    foreach ($entry in $desired) {
        $comment = if ($entry.Id) { "$($entry.Name) [$($entry.Id)]" } else { $entry.Name }
        $null = $regular.AppendChild($cfg.CreateComment($comment))
        $pkg = $cfg.CreateElement("package")
        $pkg.SetAttribute("path",[string]$entry.Path)
        $null = $regular.AppendChild($pkg)
    }

    $settings = New-Object System.Xml.XmlWriterSettings
    $settings.Indent = $true
    $settings.Encoding = New-Object System.Text.UTF8Encoding($true)
    $writer = [System.Xml.XmlWriter]::Create($ConfigPath,$settings)
    try { $cfg.Save($writer) } finally { $writer.Close() }

    [xml]$verify = Get-Content -Raw -Encoding UTF8 $ConfigPath
    $actual = @($verify.config.contentpackages.regularpackages.package | ForEach-Object { [string]$_.path })
    if ($actual.Count -ne $desired.Count) { throw "Activation verification count mismatch." }
    for ($i=0; $i -lt $desired.Count; $i++) {
        if ($actual[$i] -ne [string]$desired[$i].Path) { throw "Activation order mismatch at index $i." }
    }

    $state | Add-Member -NotePropertyName Activated -NotePropertyValue $true -Force
    $state | Add-Member -NotePropertyName ActivatedUtc -NotePropertyValue ([DateTime]::UtcNow.ToString("o")) -Force
    $state | Add-Member -NotePropertyName PackageCount -NotePropertyValue $desired.Count -Force
    $state | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 $StatePath
    Write-Result @{ Activated=$true; PackageCount=$desired.Count; Packages=$desired; Mutated=$true }
    exit 0
}

if ($Action -eq "Rollback") {
    Assert-Stopped
    if (-not (Test-Path $StatePath)) {
        Write-Result @{ RolledBack=$false; Reason="NO_STAGING_STATE"; Mutated=$false }
        exit 0
    }
    $state = Get-Content -Raw -Encoding UTF8 $StatePath | ConvertFrom-Json
    if ($DryRun) {
        Write-Result @{ WouldRestoreConfig=$state.ConfigBackup; WouldRemoveLocalDirs=@($state.InstalledLocalDirs); WouldRemoveModList=$state.ModList; Mutated=$false }
        exit 0
    }

    if ($state.ConfigBackup -and (Test-Path ([string]$state.ConfigBackup))) {
        Copy-Item -Force ([string]$state.ConfigBackup) $ConfigPath
    }
    foreach ($dir in @($state.InstalledLocalDirs)) {
        if ($dir -and (Test-Path ([string]$dir))) { Remove-Item -Recurse -Force ([string]$dir) }
    }
    if ($state.ModList -and (Test-Path ([string]$state.ModList))) { Remove-Item -Force ([string]$state.ModList) }

    $backup = [string]$state.BackupRoot
    if ($backup -and (Test-Path $backup)) {
        Get-ChildItem $backup -Directory -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -like "LocalMods_*" } |
            ForEach-Object {
                $leaf = $_.Name.Substring("LocalMods_".Length)
                $dst = Join-Path $LocalModsRoot $leaf
                if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
                Copy-Item -Recurse -Force $_.FullName $dst
            }
        $oldModList = Join-Path $backup $ProfileFile
        if (Test-Path $oldModList) {
            New-Item -ItemType Directory -Force -Path $ModListsRoot | Out-Null
            Copy-Item -Force $oldModList (Join-Path $ModListsRoot $ProfileFile)
        }
    }

    Remove-Item -Force $StatePath
    Write-Result @{ RolledBack=$true; RestoredConfig=[bool]($state.ConfigBackup -and (Test-Path ([string]$state.ConfigBackup))); Mutated=$true }
    exit 0
}
