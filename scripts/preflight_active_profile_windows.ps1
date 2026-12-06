param(
    [Parameter(Mandatory=$true)]
    [ValidateSet(
        "NEUTRAL","BETTER_HEALTH_UI","KUBEK","TACTICAL_SONAR","BAROTRAUMA_3D",
        "REAL_SONAR","NTCS_ISOLATED","EK_REMASTERED","VWO_ISOLATED",
        "BAROVERHAUL_ISOLATED","COL_ISOLATED"
    )]
    [string]$ProfileKey,
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [switch]$Install
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Game = (Resolve-Path $BarotraumaDir).Path
$AuditPath = Join-Path $Game "QYZ_PREFLIGHT_AUDIT.json"
$SnapshotPath = Join-Path $Game "QYZ_PREFLIGHT_SNAPSHOT.json"

& (Join-Path $PSScriptRoot "audit_local_barotrauma_windows.ps1") -ProfileKey $ProfileKey -BarotraumaDir $Game -OutputJson $AuditPath | Out-Null
$Audit = Get-Content -Raw -Encoding UTF8 $AuditPath | ConvertFrom-Json

$Blockers = @()
$Warnings = @()

if (-not $Audit.exe) { $Blockers += "BAROTRAUMA_EXE_MISSING" }
if (@($Audit.processes).Count -gt 0) { $Blockers += "GAME_OR_SERVER_RUNNING" }
if (@($Audit.missingWorkshopIds).Count -gt 0) { $Blockers += "MISSING_WORKSHOP_ITEMS" }
if ($Audit.config -and $Audit.config.version -and ([string]$Audit.config.version -ne "1.15.34.1")) {
    $Blockers += "GAME_CONFIG_VERSION_NOT_1.15.34.1"
}
if (-not $Audit.config) { $Warnings += "CONFIG_PLAYER_NOT_FOUND_OR_UNREADABLE" }

$Python = Get-Command python -ErrorAction SilentlyContinue
$SnapshotStatus = "NOT_RUN"
if (-not $Python) {
    $Blockers += "PYTHON_NOT_FOUND_FOR_SNAPSHOT_VERIFY"
} else {
    & $Python.Source (Join-Path $PSScriptRoot "verify_local_active_snapshot.py") --game-dir $Game --profile $ProfileKey --output $SnapshotPath | Out-Null
    if ($LASTEXITCODE -eq 0) {
        $SnapshotStatus = "MATCH"
    } else {
        $SnapshotStatus = "MISSING_OR_CHANGED"
        $Blockers += "WORKSHOP_SNAPSHOT_MISMATCH"
    }
}

$Installed = $false
if ($Install -and $Blockers.Count -eq 0) {
    & (Join-Path $PSScriptRoot "install_active_profile_windows.ps1") -ProfileKey $ProfileKey -BarotraumaDir $Game | Out-Null
    $Installed = $true
} elseif ($Install -and $Blockers.Count -gt 0) {
    $Warnings += "INSTALL_SKIPPED_DUE_TO_BLOCKERS"
}

$Result = [ordered]@{
    generatedUtc = [DateTime]::UtcNow.ToString("o")
    profileKey = $ProfileKey
    gameDir = $Game
    auditPath = $AuditPath
    snapshotPath = if (Test-Path $SnapshotPath) { $SnapshotPath } else { $null }
    snapshotStatus = $SnapshotStatus
    missingWorkshopIds = @($Audit.missingWorkshopIds)
    runningProcesses = @($Audit.processes)
    blockers = $Blockers
    warnings = $Warnings
    ready = ($Blockers.Count -eq 0)
    installRequested = [bool]$Install
    installed = $Installed
}
$Out = Join-Path $Game "QYZ_PREFLIGHT_RESULT.json"
$Result | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 $Out
$Result | ConvertTo-Json -Depth 8
if ($Blockers.Count -gt 0) { exit 2 }
