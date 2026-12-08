$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$candidates = @((Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma"),(Join-Path $env:APPDATA "Daedalic Entertainment GmbH\Barotrauma"))
$data = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $data) { throw "Barotrauma user-data folder not found. Launch the game once, then retry." }
$local = Join-Path $data "LocalMods"
$lists = Join-Path $data "ModLists"
New-Item -ItemType Directory -Force -Path $local,$lists | Out-Null
Get-ChildItem (Join-Path $root "workshop_packages") -Directory | ForEach-Object {
  $dest = Join-Path $local $_.Name
  if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
  Copy-Item $_.FullName $dest -Recurse -Force
}
Copy-Item (Join-Path $root "profiles\QYZ_ONE_CLICK_MAIN_V1.xml") (Join-Path $lists "QYZ_ONE_CLICK_MAIN_V1.xml") -Force
Write-Host "Local support packages and default profile installed. Select QYZ_ONE_CLICK_MAIN_V1 in the game's Mod menu."
