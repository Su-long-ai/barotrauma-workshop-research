param(
    [ValidateSet("Status","Begin","Finalize")]
    [string]$Action = "Status",
    [string]$BarotraumaDir = "D:\\steam\\steamapps\\common\\Barotrauma",
    [string]$EvidenceDir = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$PlanPath = Join-Path $RepoRoot "docs\preplay\client_acceptance\B0_FINAL8_CLIENT_ACCEPTANCE_V1.json"
$Plan = Get-Content -Raw -Encoding UTF8 $PlanPath | ConvertFrom-Json
if (-not $EvidenceDir) {
    $EvidenceDir = Join-Path $RepoRoot "projects\b0_final8_client_acceptance_2026-12-09"
}
New-Item -ItemType Directory -Force $EvidenceDir | Out-Null
$StatePath = Join-Path $EvidenceDir "STATE.json"
$ObservationPath = Join-Path $EvidenceDir "OBSERVATIONS.json"
$ResultPath = Join-Path $EvidenceDir "RESULT.json"

$Game = (Resolve-Path $BarotraumaDir).Path
$ConfigPath = Join-Path $Game "config_player.xml"
$UserRoot = Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma"
$LogRoots = @($UserRoot, (Join-Path $Game "Logs"))

function Get-Running {
    return @(Get-Process -Name "Barotrauma","DedicatedServer" -ErrorAction SilentlyContinue)
}

function Get-WorkshopId([string]$Path) {
    $m=[regex]::Match($Path,"(?<!\d)(\d{10})(?!\d)")
    if($m.Success){ return $m.Groups[1].Value }
    return ""
}

function Resolve-FileList([string]$Path) {
    $p=$Path -replace "/","\"
    if([IO.Path]::IsPathRooted($p) -and (Test-Path $p)){ return $p }
    $candidate=Join-Path $Game $p
    if(Test-Path $candidate){ return $candidate }
    return $null
}

function Read-PackageName([string]$FileList) {
    if(-not $FileList -or -not (Test-Path $FileList)){ return "" }
    try {
        [xml]$x=Get-Content -Raw -Encoding UTF8 $FileList
        return [string]$x.contentpackage.name
    } catch { return "" }
}

function Get-ExactStatus {
    if(-not (Test-Path $ConfigPath)){ throw "config_player.xml missing: $ConfigPath" }
    [xml]$cfg=Get-Content -Raw -Encoding UTF8 $ConfigPath
    $paths=@($cfg.config.contentpackages.regularpackages.package | ForEach-Object {[string]$_.path})
    $ids=@($paths | ForEach-Object {Get-WorkshopId $_} | Where-Object {$_})
    $localNames=@()
    $unresolved=@()
    $privateHashChecks=@()
    foreach($p in $paths){
        if(Get-WorkshopId $p){ continue }
        $fl=Resolve-FileList $p
        if(-not $fl){ $unresolved += $p; continue }
        $n=Read-PackageName $fl
        if($n){ $localNames += $n } else { $unresolved += $p; continue }

        $expected=$Plan.private_support_exact_files.PSObject.Properties |
            Where-Object {$_.Name -eq $n} | Select-Object -First 1
        if($expected){
            $root=Split-Path -Parent $fl
            foreach($prop in $expected.Value.files.PSObject.Properties){
                $rel=[string]$prop.Name
                $want=([string]$prop.Value).ToUpperInvariant()
                $candidate=Join-Path $root ($rel -replace "/","\")
                $exists=Test-Path $candidate
                $got=if($exists){(Get-FileHash -Algorithm SHA256 $candidate).Hash}else{""}
                $privateHashChecks += [ordered]@{
                    package=$n
                    relative_path=$rel
                    expected_sha256=$want
                    actual_sha256=$got
                    exists=$exists
                    match=($exists -and $got -eq $want)
                }
            }
        }
    }
    $missingPublic=@($Plan.expected_public_active_ids | Where-Object {$_ -notin $ids})
    $extraPublic=@($ids | Where-Object {$_ -notin $Plan.expected_public_active_ids})
    $missingPrivate=@($Plan.expected_private_support_names | Where-Object {$_ -notin $localNames})
    return [ordered]@{
        regular_package_count=$paths.Count
        expected_count=[int]$Plan.regular_package_count
        workshop_ids=$ids
        private_support_names=$localNames
        missing_public=$missingPublic
        extra_public=$extraPublic
        missing_private=$missingPrivate
        unresolved_paths=$unresolved
        private_support_hash_checks=$privateHashChecks
        private_support_hashes_exact=($privateHashChecks.Count -gt 0 -and @($privateHashChecks | Where-Object {-not $_.match}).Count -eq 0)
        exact=($paths.Count -eq [int]$Plan.regular_package_count -and
               $missingPublic.Count -eq 0 -and $extraPublic.Count -eq 0 -and
               $missingPrivate.Count -eq 0 -and $unresolved.Count -eq 0 -and
               $privateHashChecks.Count -gt 0 -and @($privateHashChecks | Where-Object {-not $_.match}).Count -eq 0)
        config_sha256=(Get-FileHash -Algorithm SHA256 $ConfigPath).Hash
    }
}

function Get-Logs {
    $items=@()
    foreach($root in $LogRoots){
        if(-not (Test-Path $root)){ continue }
        $items += Get-ChildItem -Path $root -File -Recurse -ErrorAction SilentlyContinue |
            Where-Object {$_.Name -match "DebugConsoleLog_Client|client.*\.log$|kubek-ai\.log$"} |
            ForEach-Object {
                [ordered]@{
                    path=$_.FullName
                    length=$_.Length
                    mtime_utc=$_.LastWriteTimeUtc.ToString("o")
                    sha256=(Get-FileHash -Algorithm SHA256 $_.FullName).Hash
                }
            }
    }
    return @($items | Sort-Object path -Unique)
}

function Write-Json($Object,[string]$Path) {
    $Object | ConvertTo-Json -Depth 20 | Set-Content -Encoding UTF8 $Path
}

$status=Get-ExactStatus
if($Action -eq "Status"){
    [ordered]@{
        generated_utc=[DateTime]::UtcNow.ToString("o")
        action="Status"
        exact_b0=$status
        running=@(Get-Running | ForEach-Object {[ordered]@{name=$_.ProcessName;id=$_.Id}})
        state_present=(Test-Path $StatePath)
        observation_present=(Test-Path $ObservationPath)
    } | ConvertTo-Json -Depth 20
    exit 0
}

if($Action -eq "Begin"){
    if((Get-Running).Count -gt 0){ throw "Close Barotrauma/DedicatedServer before Begin." }
    if(-not $status.exact){
        Write-Json ([ordered]@{pass=$false;blocker="BASE_B0_NOT_EXACT";exact_b0=$status}) $ResultPath
        exit 2
    }
    $state=[ordered]@{
        schema="qyz.b0-final8-client-state.v1"
        begun_utc=[DateTime]::UtcNow.ToString("o")
        game_dir=$Game
        exact_b0=$status
        logs_before=Get-Logs
    }
    Write-Json $state $StatePath
    if(-not (Test-Path $ObservationPath)){
        $obs=[ordered]@{
            schema="qyz.b0-final8-client-observations.v1"
            instructions="Set each status to PASS/FAIL/NOT_RUN only after the exact graphical observation. Add concise evidence strings (screenshots, visible labels, actions performed)."
            gates=@($Plan.gates | ForEach-Object {
                [ordered]@{
                    registry_id=$_.registry_id
                    title=$_.title
                    status="NOT_RUN"
                    evidence=@()
                    notes=""
                }
            })
        }
        Write-Json $obs $ObservationPath
    }
    [ordered]@{pass=$true;action="Begin";state=$StatePath;observations=$ObservationPath;exact_b0=$status} | ConvertTo-Json -Depth 20
    exit 0
}

if($Action -eq "Finalize"){
    if((Get-Running).Count -gt 0){ throw "Fully exit Barotrauma/DedicatedServer before Finalize." }
    if(-not (Test-Path $StatePath)){ throw "Begin state missing: $StatePath" }
    if(-not (Test-Path $ObservationPath)){ throw "Observation file missing: $ObservationPath" }
    $state=Get-Content -Raw -Encoding UTF8 $StatePath | ConvertFrom-Json
    $obs=Get-Content -Raw -Encoding UTF8 $ObservationPath | ConvertFrom-Json
    $after=Get-Logs
    $beforeByPath=@{}
    foreach($x in @($state.logs_before)){ $beforeByPath[[string]$x.path]=$x }
    $newOrChanged=@($after | Where-Object {
        (-not $beforeByPath.ContainsKey([string]$_.path)) -or
        ([string]$beforeByPath[[string]$_.path].sha256 -ne [string]$_.sha256)
    })
    $logDir=Join-Path $EvidenceDir "logs"
    New-Item -ItemType Directory -Force $logDir | Out-Null
    $material=@()
    $copied=@()
    $rx="(?i)unhandled exception|fatal error|error in content package|failed to compile|compilation failed|ScriptStackOverflowException|MoonSharp.*Exception|crash"
    foreach($m in $newOrChanged){
        $src=[string]$m.path
        if(-not (Test-Path $src)){ continue }
        $leaf=[IO.Path]::GetFileName($src)
        $dst=Join-Path $logDir $leaf
        Copy-Item -Force $src $dst

        $beforeLength=0L
        if($beforeByPath.ContainsKey($src)){
            $beforeLength=[int64]$beforeByPath[$src].length
        }
        $bytes=[IO.File]::ReadAllBytes($src)
        if($beforeLength -gt 0 -and $bytes.LongLength -ge $beforeLength){
            $count=[int]($bytes.LongLength-$beforeLength)
            $delta=New-Object byte[] $count
            if($count -gt 0){ [Array]::Copy($bytes,$beforeLength,$delta,0,$count) }
        } else {
            $delta=$bytes
        }
        $deltaText=[Text.Encoding]::UTF8.GetString($delta)
        $deltaPath=Join-Path $logDir ($leaf + ".delta.txt")
        [IO.File]::WriteAllText($deltaPath,$deltaText,[Text.Encoding]::UTF8)
        $copied += [ordered]@{
            source=$src
            evidence=$dst
            delta_evidence=$deltaPath
            sha256=(Get-FileHash -Algorithm SHA256 $dst).Hash
            before_length=$beforeLength
            after_length=$bytes.LongLength
        }
        foreach($line in ($deltaText -split "\r?\n")){
            if($line -match $rx){ $material += ($leaf + ": " + $line) }
        }
    }
    $gateResults=@()
    foreach($g in @($Plan.gates)){
        $o=@($obs.gates | Where-Object {$_.registry_id -eq $g.registry_id})
        $statusValue=if($o.Count -eq 1){[string]$o[0].status}else{"MISSING"}
        $evidenceCount=if($o.Count -eq 1){@($o[0].evidence).Count}else{0}
        $gateResults += [ordered]@{
            registry_id=$g.registry_id
            title=$g.title
            status=$statusValue
            evidence_count=$evidenceCount
            pass=($statusValue -eq "PASS" -and $evidenceCount -gt 0)
        }
    }
    $finalStatus=Get-ExactStatus
    $result=[ordered]@{
        schema="qyz.b0-final8-client-result.v1"
        generated_utc=[DateTime]::UtcNow.ToString("o")
        game_version=[string]$Plan.game_version
        base_profile_sha256=[string]$Plan.base_profile_sha256
        exact_b0_before=[bool]$state.exact_b0.exact
        exact_b0_after=[bool]$finalStatus.exact
        config_sha_before=[string]$state.exact_b0.config_sha256
        config_sha_after=[string]$finalStatus.config_sha256
        changed_logs=$copied
        material_errors=$material
        gates=$gateResults
        pass=([bool]$state.exact_b0.exact -and [bool]$finalStatus.exact -and
              ([string]$state.exact_b0.config_sha256 -eq [string]$finalStatus.config_sha256) -and
              $copied.Count -gt 0 -and
              $material.Count -eq 0 -and @($gateResults | Where-Object {-not $_.pass}).Count -eq 0)
    }
    Write-Json $result $ResultPath
    $result | ConvertTo-Json -Depth 20
    if($result.pass){ exit 0 } else { exit 2 }
}
