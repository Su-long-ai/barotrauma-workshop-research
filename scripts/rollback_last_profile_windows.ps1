param(
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$Game = (Resolve-Path $BarotraumaDir).Path
$StatePath = Join-Path $Game "QYZ_LAST_INSTALL.json"
if (-not (Test-Path $StatePath)) { throw "QYZ_LAST_INSTALL.json not found; no recorded install to roll back." }

$State = Get-Content -Raw -Encoding UTF8 $StatePath | ConvertFrom-Json
$BackupRoot = [string]$State.BackupRoot
$TargetList = [string]($State.TargetList ?? $State.ProfileXml)
$LocalDirs = @($State.LocalPackageDirs | Where-Object { $_ })

Write-Host "Rollback profile: $($State.ProfileKey)"
Write-Host "Target modlist: $TargetList"
Write-Host "Installed local dirs: $($LocalDirs.Count)"
Write-Host "Backup root: $BackupRoot"

if ($BackupRoot) {
    $qyzRoot = Join-Path $Game "_QYZ_Backup"
    $fullBackup = [System.IO.Path]::GetFullPath($BackupRoot)
    $fullQyzRoot = [System.IO.Path]::GetFullPath($qyzRoot)
    if (-not $fullBackup.StartsWith($fullQyzRoot,[System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing rollback: recorded backup is outside _QYZ_Backup."
    }
}

if ($DryRun) {
    Write-Host "DryRun: no files changed."
    exit 0
}

foreach ($dir in $LocalDirs) {
    if ($dir -and (Test-Path $dir)) {
        Remove-Item -Recurse -Force $dir
    }
}

if ($TargetList -and (Test-Path $TargetList)) {
    Remove-Item -Force $TargetList
}

if ($BackupRoot -and (Test-Path $BackupRoot)) {
    $LocalModsDir = Join-Path $Game "LocalMods"
    $ModListsDir = Join-Path $Game "ModLists"
    New-Item -ItemType Directory -Force -Path $LocalModsDir,$ModListsDir | Out-Null

    Get-ChildItem $BackupRoot -Directory -ErrorAction SilentlyContinue | ForEach-Object {
        $dst = Join-Path $LocalModsDir $_.Name
        if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
        Copy-Item -Recurse -Force $_.FullName $dst
    }

    Get-ChildItem $BackupRoot -File -Filter "*.xml" -ErrorAction SilentlyContinue | ForEach-Object {
        Copy-Item -Force $_.FullName (Join-Path $ModListsDir $_.Name)
    }
}

$Result = [ordered]@{
    RolledBackAtUtc = [DateTime]::UtcNow.ToString("o")
    ProfileKey = [string]$State.ProfileKey
    BackupRoot = $BackupRoot
    RestoredBackup = [bool]($BackupRoot -and (Test-Path $BackupRoot))
    RemovedLocalDirs = $LocalDirs
    TargetList = $TargetList
}
$ResultPath = Join-Path $Game "QYZ_LAST_ROLLBACK.json"
$Result | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $ResultPath
Remove-Item $StatePath -Force
$Result | ConvertTo-Json -Depth 6
