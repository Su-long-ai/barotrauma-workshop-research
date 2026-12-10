param(
    [ValidateSet("Status","Prepare","Activate","Rollback")]
    [string]$Action = "Status",
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma"
)
$ErrorActionPreference="Stop"
$RepoRoot=(Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Python=Get-Command python -ErrorAction Stop
& $Python.Source (Join-Path $PSScriptRoot "b1_r20_client_overlay.py") $Action.ToLowerInvariant() --game-dir $BarotraumaDir
exit $LASTEXITCODE
