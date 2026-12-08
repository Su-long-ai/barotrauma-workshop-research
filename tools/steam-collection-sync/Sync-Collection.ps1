param(
    [switch]$Apply,
    [switch]$PushReport,
    [string]$CollectionId = "3852311895"
)

$ErrorActionPreference = "Stop"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$gameDir = $env:BAROTRAUMA_GAME_DIR
if (-not $gameDir) { $gameDir = "D:\steam\steamapps\common\Barotrauma" }

$project = Join-Path $PSScriptRoot "SteamCollectionSync.csproj"
$manifest = Join-Path $repo "release\steam-ready-v1\collection\WORKSHOP_IDS_V2.txt"
$report = Join-Path $repo "release\steam-ready-v1\collection\STEAM_COLLECTION_SYNC_STATUS_V1.json"

if (-not (Test-Path $manifest)) { throw "Workshop manifest not found: $manifest" }
if (-not (Test-Path (Join-Path $gameDir "Facepunch.Steamworks.Win64.dll"))) {
    throw "Set BAROTRAUMA_GAME_DIR to the Barotrauma installation containing Facepunch.Steamworks.Win64.dll."
}

Write-Host "Building local Steamworks helper..."
dotnet build $project --configuration Release --nologo "-p:BarotraumaGameDir=$gameDir"
if ($LASTEXITCODE -ne 0) { throw "Steam collection helper build failed." }

$assembly = Join-Path $PSScriptRoot "bin\Release\net10.0\SteamCollectionSync.dll"
$helperArgs = @("--collection", $CollectionId, "--manifest", $manifest, "--report", $report, "--game-dir", $gameDir)
if ($Apply) { $helperArgs += "--apply" }

Write-Host "Running Steam collection check (additive only; no removals or privacy changes)..."
dotnet $assembly @helperArgs
if ($LASTEXITCODE -ne 0) { throw "Steam collection sync did not reach a fully synced state. See the report." }

python (Join-Path $PSScriptRoot "validate_collection_sync.py") --manifest $manifest --report $report
if ($LASTEXITCODE -ne 0) { throw "Local report validation failed." }

if ($PushReport) {
    $branch = (git -C $repo branch --show-current).Trim()
    git -C $repo add -- $report
    git -C $repo diff --cached --quiet -- $report
    $diffExit = $LASTEXITCODE
    if ($diffExit -eq 1) {
        git -C $repo commit -m "Record private Steam collection sync verification"
        if ($LASTEXITCODE -ne 0) { throw "Git commit failed." }
        git -C $repo push origin $branch
        if ($LASTEXITCODE -ne 0) { throw "Git push failed." }
    }
    elseif ($diffExit -eq 0) {
        Write-Host "Cloud report is already current; no commit needed."
    }
    else {
        throw "Unable to inspect staged report changes."
    }
}

Write-Host "Done. Report: $report"
