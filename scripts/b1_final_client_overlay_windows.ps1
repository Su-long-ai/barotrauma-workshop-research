param(
    [ValidateSet("Status","Prepare","Activate","Rollback")]
    [string]$Action = "Status",
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [string]$WorkshopCacheRoot = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$PlanPath = Join-Path $RepoRoot "docs\preplay\qol\client_acceptance\B1_FINAL_CLIENT_OVERLAY_V1.json"
$Plan = Get-Content -Raw -Encoding UTF8 $PlanPath | ConvertFrom-Json

$Game = (Resolve-Path $BarotraumaDir).Path
$ConfigPath = Join-Path $Game "config_player.xml"
$CandidateConfigPath = Join-Path $Game "QYZ_B1_FINAL_config_player.xml"
$StatePath = Join-Path $Game "QYZ_B1_FINAL_CLIENT_OVERLAY_STATE.json"
$LocalModsRoot = Join-Path $Game "LocalMods"
$WorkshopInstalledRoot = Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed"
$GameParent = Split-Path $Game -Parent
$SteamApps = Split-Path $GameParent -Parent
if (-not $SteamApps) { $SteamApps = $Game }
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

function Get-NormalizedTextSha256([string]$Path) {
    $text = [System.IO.File]::ReadAllText($Path)
    $crlf = ([string][char]13) + ([string][char]10)
    $lf = [string][char]10
    $cr = [string][char]13
    $text = $text.Replace($crlf,$lf).Replace($cr,$lf)
    $bytes = [System.Text.UTF8Encoding]::new($false).GetBytes($text)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace("-","").ToLowerInvariant()
    } finally {
        $sha.Dispose()
    }
}

function Get-WorkshopIdFromPath([string]$Path) {
    $m = [regex]::Match($Path, "(?<!\d)(\d{9,10})(?!\d)")
    if ($m.Success) { return $m.Groups[1].Value }
    return ""
}

function Resolve-ConfigFileListPath([string]$Path) {
    $native = $Path -replace "/","\"
    if ([System.IO.Path]::IsPathRooted($native)) { return $native }
    return Join-Path $Game $native
}

function Read-PackageName([string]$FileList) {
    [xml]$x = Get-Content -Raw -Encoding UTF8 $FileList
    return [string]$x.contentpackage.name
}

function Get-ConfigPackagePaths {
    if (-not (Test-Path $ConfigPath)) { return @() }
    [xml]$cfg = Get-Content -Raw -Encoding UTF8 $ConfigPath
    return @($cfg.config.contentpackages.regularpackages.package | ForEach-Object { [string]$_.path })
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

function Resolve-WorkshopFileList([string]$Id) {
    # Runtime activation must prefer paths Barotrauma's mod discovery owns.
    # External steamcmd/cache paths are useful as payload sources, but if they
    # are written into config_player.xml the client can discard them on launch.
    $installed = Join-Path (Join-Path $WorkshopInstalledRoot $Id) "filelist.xml"
    if (Test-Path $installed) { return $installed }
    $steam = Join-Path (Join-Path $WorkshopSteamRoot $Id) "filelist.xml"
    if (Test-Path $steam) { return $steam }
    if ($WorkshopCacheRoot) {
        $cache = Join-Path (Join-Path $WorkshopCacheRoot $Id) "filelist.xml"
        if (Test-Path $cache) { return $cache }
    }
    return $null
}

function Find-SupportSourceByName([string]$Name) {
    # Prefer owner/private Workshop payloads: release preparation already bound
    # these by recursive filename + per-file SHA256, so copying them into a
    # local staging directory preserves exact support bytes without exposing IDs
    # in the public client plan.
    $roots = @($WorkshopInstalledRoot,$WorkshopSteamRoot)
    if ($WorkshopCacheRoot) { $roots = @($WorkshopCacheRoot) + $roots }
    foreach ($root in $roots) {
        if (-not $root -or -not (Test-Path $root)) { continue }
        foreach ($d in @(Get-ChildItem $root -Directory -ErrorAction SilentlyContinue)) {
            $fl = Join-Path $d.FullName "filelist.xml"
            if (-not (Test-Path $fl)) { continue }
            try {
                if ((Read-PackageName $fl) -eq $Name) { return $d.FullName }
            } catch {}
        }
    }

    # Reuse an already configured local support when it is the only available
    # source. This is still copied into the transaction staging area.
    foreach ($path in @(Get-ConfigPackagePaths)) {
        try {
            $fl = Resolve-ConfigFileListPath $path
            if ((Test-Path $fl) -and (Read-PackageName $fl) -eq $Name) {
                return (Split-Path $fl -Parent)
            }
        } catch {}
    }

    foreach ($d in @(Get-ChildItem $LocalModsRoot -Directory -ErrorAction SilentlyContinue)) {
        $fl = Join-Path $d.FullName "filelist.xml"
        if (-not (Test-Path $fl)) { continue }
        try {
            if ((Read-PackageName $fl) -eq $Name) { return $d.FullName }
        } catch {}
    }
    return $null
}

function Get-CanonicalLocalSource($Entry) {
    $wanted = [string]$Entry.package_name
    $ownerSource = Find-SupportSourceByName $wanted
    if ($ownerSource) { return $ownerSource }

    $sourceProperty = $Entry.PSObject.Properties["source"]
    if ($sourceProperty -and [string]$Entry.source) {
        $src = Join-Path $RepoRoot ([string]$Entry.source -replace "/","\")
        $fl = Join-Path $src "filelist.xml"
        if (Test-Path $fl) {
            $name = Read-PackageName $fl
            if ($name -ne $wanted) {
                throw "Canonical support name mismatch: expected '$wanted', got '$name'"
            }
            return $src
        }
    }
    throw "No verified local/owner support payload available for '$wanted'"
}

function Get-ProductInfo {
    $rel = [string]$Plan.product_composition
    $path = Join-Path $RepoRoot ($rel -replace "/","\")
    if (-not (Test-Path $path)) { throw "Final composition missing: $path" }
    $normalizedSha = Get-NormalizedTextSha256 $path
    if ($normalizedSha -ne [string]$Plan.product_composition_sha256) {
        throw "B1_FINAL normalized SHA256 drift: $normalizedSha"
    }

    [xml]$x = Get-Content -Raw -Encoding UTF8 $path
    $tokens = @()
    foreach ($node in @($x.DocumentElement.ChildNodes)) {
        if ($node.NodeType -ne [System.Xml.XmlNodeType]::Element) { continue }
        if ($node.LocalName -eq "Vanilla") { continue }
        if ($node.LocalName -eq "Workshop") {
            $tokens += "W:$([string]$node.GetAttribute('id'))"
        } elseif ($node.LocalName -eq "Local") {
            $tokens += "L:$([string]$node.GetAttribute('name'))"
        } else {
            throw "Unsupported final composition entry: $($node.LocalName)"
        }
    }
    if ($tokens.Count -ne [int]$Plan.expected_final_regular_package_count) {
        throw "B1_FINAL token count drift: $($tokens.Count)"
    }
    return [ordered]@{ Path=$path; RelativePath=$rel; Sha256=$normalizedSha; Tokens=$tokens }
}

function Get-AdditionTokens {
    $tokens = @()
    foreach ($a in @($Plan.additions)) {
        if ($a.kind -eq "workshop") { $tokens += "W:$([string]$a.workshop_id)" }
        elseif ($a.kind -eq "local_support") { $tokens += "L:$([string]$a.package_name)" }
        else { throw "Unsupported addition kind: $($a.kind)" }
    }
    return $tokens
}

function Get-BaseExpectation {
    $product = Get-ProductInfo
    $addition = @(Get-AdditionTokens)
    $base = @($product.Tokens | Where-Object { $_ -notin $addition })
    if ($base.Count -ne [int]$Plan.expected_base_regular_package_count) {
        throw "Derived exact-base count drift: $($base.Count)"
    }
    return [ordered]@{ Product=$product; AdditionTokens=$addition; BaseTokens=$base }
}

function Get-BaseStatus {
    $expect = Get-BaseExpectation
    $paths = Get-ConfigPackagePaths
    $tokens = @($paths | ForEach-Object { Get-ConfigPackageToken $_ })
    $missingWorkshop = @(
        $Plan.additions |
        Where-Object { $_.kind -eq "workshop" } |
        ForEach-Object { [string]$_.workshop_id } |
        Where-Object { -not (Resolve-WorkshopFileList $_) }
    )
    $allowedTransient=@($Plan.allowed_transient_base_tokens)
    $transient=@($tokens | Where-Object { $_ -in $allowedTransient })
    $productBase=@($tokens | Where-Object { $_ -notin $allowedTransient })
    $actualText=[string]::Join([char]10,@($productBase))
    $expectedText=[string]::Join([char]10,@($expect.BaseTokens))
    $unknownExtra=@($tokens | Where-Object { $_ -notin $expect.BaseTokens -and $_ -notin $allowedTransient })
    $duplicateTransient=@($transient | Group-Object | Where-Object { $_.Count -gt 1 } | ForEach-Object { $_.Name })
    $exact = (
        $productBase.Count -eq $expect.BaseTokens.Count -and
        $actualText -eq $expectedText -and
        $unknownExtra.Count -eq 0 -and
        $duplicateTransient.Count -eq 0
    )
    return [ordered]@{
        RegularPackageCount=$tokens.Count
        ExpectedBaseCount=$expect.BaseTokens.Count
        ExactBaseMatched=$exact
        ActualTokens=$tokens
        ProductBaseTokens=$productBase
        ExpectedBaseTokens=$expect.BaseTokens
        AllowedTransientTokens=$allowedTransient
        ActiveTransientTokens=$transient
        UnknownExtraTokens=$unknownExtra
        DuplicateTransientTokens=$duplicateTransient
        MissingAdditionWorkshopPayloads=$missingWorkshop
        ProductCompositionSha256=$expect.Product.Sha256
    }
}

function Find-LocalConfiguredPathByToken([string]$WantedToken) {
    foreach ($path in @(Get-ConfigPackagePaths)) {
        if ((Get-ConfigPackageToken $path) -eq $WantedToken) {
            return Resolve-ConfigFileListPath $path
        }
    }
    return $null
}

function Restore-Replacements($State) {
    foreach ($r in @($State.Replacements)) {
        $dst = [string]$r.DestinationDir
        $prior = [string]$r.PriorBackup
        if ($dst -and (Test-Path $dst)) { Remove-Item -Recurse -Force $dst }
        if ($prior -and (Test-Path $prior)) { Copy-Item -Recurse -Force $prior $dst }
    }
}

function Remove-TransactionalLocalSupports($State) {
    foreach ($a in @($State.StagedAdditions)) {
        $dst = [string]$a.DestinationDir
        if ($dst -and (Test-Path $dst)) { Remove-Item -Recurse -Force $dst }
    }
    # Backward-compatible cleanup for the superseded nested transaction layout.
    $legacyRoot = [string]$State.InstallRoot
    if ($legacyRoot -and (Test-Path $legacyRoot)) { Remove-Item -Recurse -Force $legacyRoot }
}

function Write-Result([hashtable]$Extra=@{}) {
    $result = [ordered]@{
        GeneratedUtc=[DateTime]::UtcNow.ToString("o")
        Action=$Action
        GameDir=$Game
        RunningProcesses=@(Get-RunningGameProcesses | ForEach-Object {
            [ordered]@{Name=$_.ProcessName;Id=$_.Id;MainWindowTitle=$_.MainWindowTitle}
        })
        SafeToMutate=((Get-RunningGameProcesses).Count -eq 0)
        StatePresent=(Test-Path $StatePath)
        BaseStatus=(Get-BaseStatus)
    }
    foreach ($k in $Extra.Keys) { $result[$k]=$Extra[$k] }
    $result | ConvertTo-Json -Depth 12
}

if ($Action -eq "Status") {
    Write-Result @{Mutated=$false}
    exit 0
}

if ($Action -eq "Prepare") {
    Assert-Stopped
    if (Test-Path $StatePath) { throw "Overlay state already exists: $StatePath" }
    $base = Get-BaseStatus
    if (-not $base.ExactBaseMatched) {
        Write-Result @{Mutated=$false;Blocker="EXACT_BASE_MISMATCH"}
        exit 2
    }
    if ($base.MissingAdditionWorkshopPayloads.Count -gt 0) {
        Write-Result @{Mutated=$false;Blocker="MISSING_QOL_WORKSHOP_PAYLOADS"}
        exit 3
    }

    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $backup = Join-Path $Game "_QYZ_Backup\b1-final-client-$stamp"
    $staged = Join-Path $backup "staged"
    $installPrefix = "_QYZ_B1_FINAL_CLIENT_$stamp"
    New-Item -ItemType Directory -Force $backup,$staged | Out-Null
    Copy-Item -Force $ConfigPath (Join-Path $backup "config_player.xml")

    $stagedAdds = @()
    $i=0
    $product = Get-ProductInfo
    $finalLocalNames = @(
        $product.Tokens |
        Where-Object { $_.StartsWith("L:") } |
        ForEach-Object { $_.Substring(2) }
    )
    if ($finalLocalNames.Count -ne 16) {
        throw "Unexpected final Local support count: $($finalLocalNames.Count)"
    }
    foreach ($name in $finalLocalNames) {
        $i++
        $entry=[pscustomobject]@{ package_name=$name }
        $src = Get-CanonicalLocalSource $entry
        $leaf = "{0:D2}_{1}" -f $i,($name -replace '[^A-Za-z0-9_.-]','_')
        $stageDir = Join-Path $staged $leaf
        Copy-Item -Recurse -Force $src $stageDir
        $destLeaf = "${installPrefix}_${leaf}"
        $stagedAdds += [ordered]@{
            Token="L:$name"
            Name=$name
            StagedSource=$stageDir
            DestinationDir=(Join-Path $LocalModsRoot $destLeaf)
            RelativeFileList=("LocalMods/$destLeaf/filelist.xml")
        }
    }

    $replacements=@()

    $state=[ordered]@{
        Schema="qyz.b1-final-client-overlay-state.v1"
        PreparedUtc=[DateTime]::UtcNow.ToString("o")
        BackupRoot=$backup
        ConfigBackup=(Join-Path $backup "config_player.xml")
        ConfigSha256=(Get-FileHash -Algorithm SHA256 $ConfigPath).Hash.ToLowerInvariant()
        ProductCompositionSha256=$base.ProductCompositionSha256
        InstallRoot=""
        InstallPrefix=$installPrefix
        StagedAdditions=$stagedAdds
        Replacements=$replacements
        Activated=$false
    }
    $state | ConvertTo-Json -Depth 12 | Set-Content -Encoding UTF8 $StatePath
    Write-Result @{Mutated=$true;Prepared=$true;BackupRoot=$backup;StagedLocalSupports=$stagedAdds.Count}
    exit 0
}

if ($Action -eq "Activate") {
    Assert-Stopped
    if (-not (Test-Path $StatePath)) { throw "Run -Action Prepare first." }
    $state=Get-Content -Raw -Encoding UTF8 $StatePath | ConvertFrom-Json
    if ($state.Activated) {
        Write-Result @{Mutated=$false;Activated=$true;AlreadyActivated=$true}
        exit 0
    }
    $currentHash=(Get-FileHash -Algorithm SHA256 $ConfigPath).Hash.ToLowerInvariant()
    if ($currentHash -ne [string]$state.ConfigSha256) { throw "config_player.xml changed after Prepare." }
    $base=Get-BaseStatus
    if (-not $base.ExactBaseMatched) { throw "Exact product base changed after Prepare." }

    $replacementApplied=$false
    try {
        # Never mutate old Local support directories in place. Each final Local
        # support is installed as a direct child of LocalMods so Barotrauma's
        # discovery layer can keep it registered after launch. The old nested
        # transaction layout was syntactically loadable before launch but was
        # discarded by the client when it rebuilt the mod list.
        Remove-TransactionalLocalSupports $state
        foreach ($a in @($state.StagedAdditions)) {
            Copy-Item -Recurse -Force ([string]$a.StagedSource) ([string]$a.DestinationDir)
        }

        $pathByToken=@{}
        foreach ($path in @(Get-ConfigPackagePaths)) {
            $token=Get-ConfigPackageToken $path
            if ($pathByToken.ContainsKey($token)) { throw "Duplicate token in exact base: $token" }
            $pathByToken[$token]=$path
        }
        foreach ($a in @($state.StagedAdditions)) { $pathByToken[[string]$a.Token]=[string]$a.RelativeFileList }
        foreach ($a in @($Plan.additions | Where-Object { $_.kind -eq "workshop" })) {
            $id=[string]$a.workshop_id
            $fl=Resolve-WorkshopFileList $id
            if (-not $fl) { throw "Workshop payload disappeared before Activate: $id" }
            $pathByToken["W:$id"]=$fl.Replace("\","/")
        }

        $product=Get-ProductInfo
        [xml]$cfg=Get-Content -Raw -Encoding UTF8 $ConfigPath
        $regular=$cfg.config.contentpackages.regularpackages
        if (-not $regular) { throw "regularpackages missing from config_player.xml" }
        while ($regular.HasChildNodes) { $null=$regular.RemoveChild($regular.FirstChild) }
        foreach ($token in @($product.Tokens)) {
            $path=[string]$pathByToken[$token]
            if (-not $path) { throw "No package path available for final token: $token" }
            $pkg=$cfg.CreateElement("package")
            $pkg.SetAttribute("path",$path)
            $null=$regular.AppendChild($pkg)
        }

        # Build and validate a complete sidecar config first. Barotrauma ignores
        # this filename; it is a deterministic, inspectable target snapshot beside
        # config_player.xml. Only after the sidecar is exact do we replace the live
        # config in one operation.
        $settings=[System.Xml.XmlWriterSettings]::new()
        $settings.Indent=$true
        $settings.Encoding=[System.Text.UTF8Encoding]::new($true)
        $writer=[System.Xml.XmlWriter]::Create($CandidateConfigPath,$settings)
        try { $cfg.Save($writer) } finally { $writer.Close() }

        [xml]$candidateCfg=Get-Content -Raw -Encoding UTF8 $CandidateConfigPath
        $candidatePaths=@($candidateCfg.config.contentpackages.regularpackages.package | ForEach-Object { [string]$_.path })
        $candidateTokens=@($candidatePaths | ForEach-Object { Get-ConfigPackageToken $_ })
        $candidateText=[string]::Join([char]10,@($candidateTokens))
        $expectedText=[string]::Join([char]10,@($product.Tokens))
        if ($candidateTokens.Count -ne [int]$Plan.expected_final_regular_package_count -or $candidateText -ne $expectedText) {
            throw "Candidate sidecar config is not the exact B1_FINAL token order."
        }

        Copy-Item -Force $CandidateConfigPath $ConfigPath

        $actual=@(Get-ConfigPackagePaths | ForEach-Object { Get-ConfigPackageToken $_ })
        $actualText=[string]::Join([char]10,@($actual))
        if ($actual.Count -ne [int]$Plan.expected_final_regular_package_count -or $actualText -ne $expectedText) {
            throw "Activated config is not the exact B1_FINAL token order."
        }

        $state.Activated=$true
        $state | Add-Member -NotePropertyName ActivatedUtc -NotePropertyValue ([DateTime]::UtcNow.ToString("o")) -Force
        $state | Add-Member -NotePropertyName ActivatedConfigSha256 -NotePropertyValue ((Get-FileHash -Algorithm SHA256 $ConfigPath).Hash.ToLowerInvariant()) -Force
        $state | ConvertTo-Json -Depth 12 | Set-Content -Encoding UTF8 $StatePath
        Write-Result @{Mutated=$true;Activated=$true;FinalPackageCount=$actual.Count;ProductCompositionSha256=$product.Sha256;ActivatedConfigSha256=$state.ActivatedConfigSha256;CandidateConfigPath=$CandidateConfigPath}
        exit 0
    } catch {
        if ($state.ConfigBackup -and (Test-Path ([string]$state.ConfigBackup))) {
            Copy-Item -Force ([string]$state.ConfigBackup) $ConfigPath
        }
        if ($replacementApplied) { Restore-Replacements $state }
        Remove-TransactionalLocalSupports $state
        if (Test-Path $CandidateConfigPath) { Remove-Item -Force $CandidateConfigPath }
        throw
    }
}

if ($Action -eq "Rollback") {
    Assert-Stopped
    if (-not (Test-Path $StatePath)) {
        Write-Result @{Mutated=$false;RolledBack=$false;Reason="NO_OVERLAY_STATE"}
        exit 0
    }
    $state=Get-Content -Raw -Encoding UTF8 $StatePath | ConvertFrom-Json
    if ($state.ConfigBackup -and (Test-Path ([string]$state.ConfigBackup))) {
        Copy-Item -Force ([string]$state.ConfigBackup) $ConfigPath
    }
    Restore-Replacements $state
    Remove-TransactionalLocalSupports $state
    if (Test-Path $CandidateConfigPath) { Remove-Item -Force $CandidateConfigPath }
    Remove-Item -Force $StatePath
    Write-Result @{Mutated=$true;RolledBack=$true;RestoredConfig=$true}
    exit 0
}
