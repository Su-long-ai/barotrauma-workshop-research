param(
    [ValidateSet("Status","Prepare","Activate","Rollback")]
    [string]$Action = "Status",
    [string]$BarotraumaDir = "D:\\steam\\steamapps\\common\\Barotrauma"
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$PlanPath = Join-Path $RepoRoot "docs\preplay\qol\client_acceptance\B0_QOL_CLIENT_OVERLAY_V2.json"
$Plan = Get-Content -Raw -Encoding UTF8 $PlanPath | ConvertFrom-Json

$Game = (Resolve-Path $BarotraumaDir).Path
$ConfigPath = Join-Path $Game "config_player.xml"
$StatePath = Join-Path $Game "QYZ_QOL_B0_CLIENT_OVERLAY_STATE.json"
$LocalModsRoot = Join-Path $Game "LocalMods"
$WorkshopInstalledRoot = Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed"
$SteamApps = Split-Path (Split-Path $Game -Parent) -Parent
$WorkshopSteamRoot = Join-Path $SteamApps "workshop\content\602960"

function Get-RunningGameProcesses {
    return @(Get-Process -Name "Barotrauma","DedicatedServer" -ErrorAction SilentlyContinue)
}

function Assert-Stopped {
    $p = Get-RunningGameProcesses
    if ($p.Count -gt 0) {
        throw "Refusing mutation while Barotrauma/DedicatedServer is running."
    }
}

function Get-ConfigPackagePaths {
    if (-not (Test-Path $ConfigPath)) { return @() }
    [xml]$cfg = Get-Content -Raw -Encoding UTF8 $ConfigPath
    return @($cfg.config.contentpackages.regularpackages.package | ForEach-Object { [string]$_.path })
}

function Get-WorkshopIdFromPath([string]$Path) {
    $m = [regex]::Match($Path, "(?<!\d)(\d{10})(?!\d)")
    if ($m.Success) { return $m.Groups[1].Value }
    return ""
}

function Resolve-WorkshopFileList([string]$Id) {
    $installed = Join-Path (Join-Path $WorkshopInstalledRoot $Id) "filelist.xml"
    if (Test-Path $installed) { return $installed }
    $steam = Join-Path (Join-Path $WorkshopSteamRoot $Id) "filelist.xml"
    if (Test-Path $steam) { return $steam }
    return $null
}

function Read-PackageName([string]$FileList) {
    [xml]$x = Get-Content -Raw -Encoding UTF8 $FileList
    return [string]$x.contentpackage.name
}

function Resolve-ConfigFileListPath([string]$Path) {
    $native = $Path -replace "/","\"
    if ([System.IO.Path]::IsPathRooted($native)) { return $native }
    return (Join-Path $Game $native)
}

function Get-ConfigPackageToken([string]$Path) {
    $id = Get-WorkshopIdFromPath $Path
    if ($id) { return "W:$id" }
    $filelist = Resolve-ConfigFileListPath $Path
    if (-not (Test-Path $filelist)) { throw "Configured Local package filelist missing: $filelist" }
    $name = Read-PackageName $filelist
    if (-not $name) { throw "Configured Local package has no contentpackage name: $filelist" }
    return "L:$name"
}

function Get-ProductCompositionInfo {
    $rel = [string]$Plan.product_composition
    if (-not $rel) { throw "Plan product_composition is missing." }
    $path = Join-Path $RepoRoot ($rel -replace "/","\")
    if (-not (Test-Path $path)) { throw "Product composition missing: $path" }

    [xml]$x = Get-Content -Raw -Encoding UTF8 $path
    $tokens = @()
    foreach ($node in @($x.DocumentElement.ChildNodes)) {
        if ($node.NodeType -ne [System.Xml.XmlNodeType]::Element) { continue }
        if ($node.LocalName -eq "Vanilla") { continue }
        if ($node.LocalName -eq "Workshop") {
            $id = [string]$node.GetAttribute("id")
            if (-not $id) { throw "Product composition Workshop entry missing id." }
            $tokens += "W:$id"
        } elseif ($node.LocalName -eq "Local") {
            $name = [string]$node.GetAttribute("name")
            if (-not $name) { throw "Product composition Local entry missing name." }
            $tokens += "L:$name"
        } else {
            throw "Unsupported product composition entry: $($node.LocalName)"
        }
    }
    return [ordered]@{
        RelativePath = $rel
        Path = $path
        Sha256 = (Get-FileHash -Algorithm SHA256 $path).Hash.ToLowerInvariant()
        Tokens = $tokens
        EnabledPackageCount = $tokens.Count
    }
}


function Get-BaseStatus {
    $paths = Get-ConfigPackagePaths
    $ids = @($paths | ForEach-Object { Get-WorkshopIdFromPath $_ } | Where-Object { $_ })
    $missingPublic = @($Plan.expected_public_active_ids | Where-Object { $_ -notin $ids })
    $forbidden = @($Plan.forbidden_active_ids | Where-Object { $_ -in $ids })

    $overlayIds = @($Plan.additions | Where-Object { $_.kind -eq "workshop" } | ForEach-Object { [string]$_.workshop_id })
    $overlayAlreadyActive = @($overlayIds | Where-Object { $_ -in $ids })

    $missingWorkshopPayloads = @($overlayIds | Where-Object { -not (Resolve-WorkshopFileList $_) })

    $replacementPathProblems = @()
    foreach ($replacement in @($Plan.same_owner_replacements)) {
        $suffix = ([string]$replacement.active_path_suffix -replace "\\","/").ToLowerInvariant()
        $matches = @($paths | Where-Object {
            (($_ -replace "\\","/").ToLowerInvariant()).EndsWith($suffix)
        })
        if ($matches.Count -ne 1) {
            $replacementPathProblems += [ordered]@{
                Name = [string]$replacement.package_name
                ExpectedSuffix = [string]$replacement.active_path_suffix
                MatchCount = $matches.Count
            }
        }
    }

    return [ordered]@{
        RegularPackageCount = $paths.Count
        ExpectedBaseCount = [int]$Plan.base_regular_package_count
        MissingBasePublicIds = $missingPublic
        ForbiddenActiveIds = $forbidden
        OverlayWorkshopIdsAlreadyActive = $overlayAlreadyActive
        MissingOverlayWorkshopPayloads = $missingWorkshopPayloads
        SameOwnerReplacementPathProblems = $replacementPathProblems
        BaseMatched = (
            $paths.Count -eq [int]$Plan.base_regular_package_count -and
            $missingPublic.Count -eq 0 -and
            $forbidden.Count -eq 0 -and
            $overlayAlreadyActive.Count -eq 0 -and
            $replacementPathProblems.Count -eq 0
        )
    }
}

function Get-CanonicalLocalSource($Addition) {
    $source = Join-Path $RepoRoot ([string]$Addition.source -replace "/","\")
    $filelist = Join-Path $source "filelist.xml"
    if (-not (Test-Path $filelist)) { throw "Canonical support missing: $filelist" }
    $actualName = Read-PackageName $filelist
    if ($actualName -ne [string]$Addition.package_name) {
        throw "Canonical support name mismatch: expected '$($Addition.package_name)', got '$actualName'"
    }
    return $source
}

function Restore-SameOwnerReplacements($State) {
    foreach ($item in @($State.InstalledLocalSupports | Where-Object { $_.Mode -eq "same_owner_local_support" })) {
        $dst = [string]$item.Destination
        $prior = [string]$item.PriorBackup
        if ($dst -and (Test-Path $dst)) { Remove-Item -Recurse -Force $dst }
        if (-not $prior -or -not (Test-Path $prior)) {
            throw "Cannot restore same-owner support; backup missing: $prior"
        }
        Copy-Item -Recurse -Force $prior $dst
    }
}

function Apply-SameOwnerReplacements($State) {
    foreach ($item in @($State.InstalledLocalSupports | Where-Object { $_.Mode -eq "same_owner_local_support" })) {
        $dst = [string]$item.Destination
        $staged = [string]$item.StagedSource
        $expected = [string]$item.PriorFileListSha256
        $currentFileList = Join-Path $dst "filelist.xml"
        if (-not (Test-Path $currentFileList)) {
            throw "Active same-owner support filelist disappeared after Prepare: $currentFileList"
        }
        $actual = (Get-FileHash -Algorithm SHA256 $currentFileList).Hash
        if ($actual -ne $expected) {
            throw "Active same-owner support changed after Prepare; refusing replacement."
        }
        if (-not $staged -or -not (Test-Path $staged)) {
            throw "Staged same-owner replacement missing: $staged"
        }
        Remove-Item -Recurse -Force $dst
        Copy-Item -Recurse -Force $staged $dst
    }
}

function Write-Result([hashtable]$Extra = @{}) {
    $base = Get-BaseStatus
    $result = [ordered]@{
        GeneratedUtc = [DateTime]::UtcNow.ToString("o")
        Action = $Action
        GameDir = $Game
        Plan = $PlanPath
        RunningProcesses = @(Get-RunningGameProcesses | ForEach-Object {
            [ordered]@{ Name=$_.ProcessName; Id=$_.Id; MainWindowTitle=$_.MainWindowTitle }
        })
        BaseStatus = $base
        StatePresent = Test-Path $StatePath
        SafeToMutate = ((Get-RunningGameProcesses).Count -eq 0)
    }
    foreach ($k in $Extra.Keys) { $result[$k] = $Extra[$k] }
    $result | ConvertTo-Json -Depth 10
}

if ($Action -eq "Status") {
    Write-Result @{ Mutated=$false }
    exit 0
}

if ($Action -eq "Prepare") {
    Assert-Stopped
    if (Test-Path $StatePath) { throw "Overlay state already exists: $StatePath" }

    $product = Get-ProductCompositionInfo
    if ($product.EnabledPackageCount -ne [int]$Plan.product_composition_enabled_package_count) {
        throw "Product composition package-count drift: $($product.EnabledPackageCount)"
    }

    $base = Get-BaseStatus
    if (-not $base.BaseMatched) {
        Write-Result @{ Mutated=$false; Blocker="BASE_B0_NOT_EXACT" }
        exit 2
    }
    if ($base.MissingOverlayWorkshopPayloads.Count -gt 0) {
        Write-Result @{ Mutated=$false; Blocker="MISSING_OVERLAY_WORKSHOP_PAYLOADS" }
        exit 3
    }

    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $backup = Join-Path $Game "_QYZ_Backup\qol-b0-client-overlay-$stamp"
    New-Item -ItemType Directory -Force -Path $backup,$LocalModsRoot | Out-Null
    Copy-Item -Force $ConfigPath (Join-Path $backup "config_player.xml")

    $installed = @()

    # New support packages are safe to materialize during Prepare because the exact
    # B0 config does not reference them until Activate inserts their package nodes.
    foreach ($addition in @($Plan.additions | Where-Object { $_.kind -eq "local_support" })) {
        $src = Get-CanonicalLocalSource $addition
        $leaf = Split-Path $src -Leaf
        $dst = Join-Path $LocalModsRoot $leaf
        $prior = $null
        if (Test-Path $dst) {
            $prior = Join-Path $backup ("LocalMods_" + $leaf)
            Copy-Item -Recurse -Force $dst $prior
            Remove-Item -Recurse -Force $dst
        }
        Copy-Item -Recurse -Force $src $dst
        $installed += [ordered]@{
            Name=[string]$addition.package_name
            Source=$src
            Destination=$dst
            PriorBackup=$prior
            StagedSource=$null
            PriorFileListSha256=$null
            RelativePath=("LocalMods/" + $leaf + "/filelist.xml")
            Mode="local_support"
        }
    }

    # Same-owner replacements are different: the B0 config already references this
    # LocalMods path. Prepare therefore backs up + stages only; it never changes the
    # active directory. Activate performs the replacement after re-checking drift.
    foreach ($replacement in @($Plan.same_owner_replacements)) {
        $src = Get-CanonicalLocalSource $replacement
        $leaf = Split-Path $src -Leaf
        $dst = Join-Path $LocalModsRoot $leaf
        if (-not (Test-Path $dst)) {
            throw "Active same-owner support directory missing during Prepare: $dst"
        }
        $dstFileList = Join-Path $dst "filelist.xml"
        if (-not (Test-Path $dstFileList)) {
            throw "Active same-owner support filelist missing during Prepare: $dstFileList"
        }
        $prior = Join-Path $backup ("LocalMods_" + $leaf)
        $staged = Join-Path $backup ("Staged_" + $leaf)
        Copy-Item -Recurse -Force $dst $prior
        Copy-Item -Recurse -Force $src $staged
        $installed += [ordered]@{
            Name=[string]$replacement.package_name
            Source=$src
            Destination=$dst
            PriorBackup=$prior
            StagedSource=$staged
            PriorFileListSha256=(Get-FileHash -Algorithm SHA256 $dstFileList).Hash
            RelativePath=("LocalMods/" + $leaf + "/filelist.xml")
            Mode="same_owner_local_support"
        }
    }

    $state = [ordered]@{
        PreparedUtc=[DateTime]::UtcNow.ToString("o")
        Plan=$PlanPath
        BackupRoot=$backup
        ConfigBackup=(Join-Path $backup "config_player.xml")
        InstalledLocalSupports=$installed
        Activated=$false
    }
    $state | ConvertTo-Json -Depth 10 | Set-Content -Encoding UTF8 $StatePath
    Write-Result @{ Mutated=$true; Prepared=$true; BackupRoot=$backup; InstalledLocalSupports=$installed }
    exit 0
}

if ($Action -eq "Activate") {
    Assert-Stopped
    if (-not (Test-Path $StatePath)) { throw "Run -Action Prepare first." }

    $state = Get-Content -Raw -Encoding UTF8 $StatePath | ConvertFrom-Json
    if ($state.Activated) {
        Write-Result @{ Mutated=$false; Activated=$true; AlreadyActivated=$true }
        exit 0
    }

    $base = Get-BaseStatus
    if (-not $base.BaseMatched) {
        Write-Result @{ Mutated=$false; Blocker="BASE_B0_CHANGED_AFTER_PREPARE" }
        exit 2
    }

    $replacementApplied = $false
    try {
        Apply-SameOwnerReplacements $state
        $replacementApplied = $true

    $localPathByName = @{}
    foreach ($item in @($state.InstalledLocalSupports)) {
        $localPathByName[[string]$item.Name] = [string]$item.RelativePath
    }

    [xml]$cfg = Get-Content -Raw -Encoding UTF8 $ConfigPath
    $regular = $cfg.config.contentpackages.regularpackages
    if (-not $regular) { throw "regularpackages missing from config_player.xml" }

    function Find-Anchor([string]$WorkshopId) {
        foreach ($node in @($regular.package)) {
            if ((Get-WorkshopIdFromPath ([string]$node.path)) -eq $WorkshopId) { return $node }
        }
        return $null
    }

    function Insert-PackageBefore($Anchor,[string]$Comment,[string]$Path) {
        $commentNode = $cfg.CreateComment($Comment)
        $pkg = $cfg.CreateElement("package")
        $pkg.SetAttribute("path",$Path)
        $null = $regular.InsertBefore($commentNode,$Anchor)
        $null = $regular.InsertBefore($pkg,$Anchor)
    }

    foreach ($addition in @($Plan.additions)) {
        $anchor = Find-Anchor ([string]$addition.insert_before_workshop_id)
        if (-not $anchor) { throw "Anchor Workshop ID missing: $($addition.insert_before_workshop_id)" }

        if ($addition.kind -eq "local_support") {
            $name = [string]$addition.package_name
            $path = [string]$localPathByName[$name]
            if (-not $path) { throw "Prepared local support missing from state: $name" }
            Insert-PackageBefore $anchor $name $path
        } elseif ($addition.kind -eq "workshop") {
            $id = [string]$addition.workshop_id
            $fl = Resolve-WorkshopFileList $id
            if (-not $fl) { throw "Workshop payload missing: $id" }
            Insert-PackageBefore $anchor ("$($addition.package_name) [$id]") ($fl -replace "\\","/")
        } else {
            throw "Unsupported addition kind: $($addition.kind)"
        }
    }

    $settings = New-Object System.Xml.XmlWriterSettings
    $settings.Indent = $true
    $settings.Encoding = New-Object System.Text.UTF8Encoding($true)
    $writer = [System.Xml.XmlWriter]::Create($ConfigPath,$settings)
    try { $cfg.Save($writer) } finally { $writer.Close() }

    $paths = Get-ConfigPackagePaths
    if ($paths.Count -ne [int]$Plan.expected_overlay_regular_package_count) {
        Copy-Item -Force ([string]$state.ConfigBackup) $ConfigPath
        throw "Overlay verification failed: expected $($Plan.expected_overlay_regular_package_count) packages, got $($paths.Count). Config restored."
    }

    $ids = @($paths | ForEach-Object { Get-WorkshopIdFromPath $_ } | Where-Object { $_ })
    foreach ($addition in @($Plan.additions | Where-Object { $_.kind -eq "workshop" })) {
        if ([string]$addition.workshop_id -notin $ids) {
            Copy-Item -Force ([string]$state.ConfigBackup) $ConfigPath
            throw "Overlay verification failed for Workshop $($addition.workshop_id). Config restored."
        }
    }

    $product = Get-ProductCompositionInfo
    $actualTokens = @($paths | ForEach-Object { Get-ConfigPackageToken $_ })
    if ($actualTokens.Count -ne $product.Tokens.Count) {
        throw "Product composition token count mismatch: actual=$($actualTokens.Count), expected=$($product.Tokens.Count)"
    }
    if (($actualTokens -join "`n") -ne (@($product.Tokens) -join "`n")) {
        $actualText = $actualTokens -join " | "
        $expectedText = @($product.Tokens) -join " | "
        throw "Activated config does not match exact B1 QOL product composition. Actual=[$actualText] Expected=[$expectedText]"
    }

    $state.Activated = $true
    $state | Add-Member -NotePropertyName ActivatedUtc -NotePropertyValue ([DateTime]::UtcNow.ToString("o")) -Force
    $state | Add-Member -NotePropertyName ProductCompositionPath -NotePropertyValue ([string]$product.RelativePath) -Force
    $state | Add-Member -NotePropertyName ProductCompositionSha256 -NotePropertyValue ([string]$product.Sha256) -Force
    $state | Add-Member -NotePropertyName ProductCompositionTokenCount -NotePropertyValue ([int]$product.Tokens.Count) -Force
    $state | Add-Member -NotePropertyName ActivatedConfigSha256 -NotePropertyValue ((Get-FileHash -Algorithm SHA256 $ConfigPath).Hash.ToLowerInvariant()) -Force
    $state | ConvertTo-Json -Depth 10 | Set-Content -Encoding UTF8 $StatePath
    Write-Result @{
        Mutated=$true
        Activated=$true
        OverlayPackageCount=$paths.Count
        ProductCompositionPath=$product.RelativePath
        ProductCompositionSha256=$product.Sha256
        ProductCompositionTokenCount=$product.Tokens.Count
        ActivatedConfigSha256=$state.ActivatedConfigSha256
    }
    exit 0
    } catch {
        if ($state.ConfigBackup -and (Test-Path ([string]$state.ConfigBackup))) {
            Copy-Item -Force ([string]$state.ConfigBackup) $ConfigPath
        }
        if ($replacementApplied) {
            Restore-SameOwnerReplacements $state
        }
        throw
    }
}

if ($Action -eq "Rollback") {
    Assert-Stopped
    if (-not (Test-Path $StatePath)) {
        Write-Result @{ Mutated=$false; RolledBack=$false; Reason="NO_OVERLAY_STATE" }
        exit 0
    }

    $state = Get-Content -Raw -Encoding UTF8 $StatePath | ConvertFrom-Json
    if ($state.ConfigBackup -and (Test-Path ([string]$state.ConfigBackup))) {
        Copy-Item -Force ([string]$state.ConfigBackup) $ConfigPath
    }

    foreach ($item in @($state.InstalledLocalSupports)) {
        $dst = [string]$item.Destination
        if ($dst -and (Test-Path $dst)) { Remove-Item -Recurse -Force $dst }
        $prior = [string]$item.PriorBackup
        if ($prior -and (Test-Path $prior)) {
            Copy-Item -Recurse -Force $prior $dst
        }
    }

    Remove-Item -Force $StatePath
    Write-Result @{ Mutated=$true; RolledBack=$true; RestoredConfig=$true }
    exit 0
}
