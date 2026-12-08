$ErrorActionPreference = "Stop"
$candidates = @((Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma"),(Join-Path $env:APPDATA "Daedalic Entertainment GmbH\Barotrauma"))
$data = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $data) { throw "Barotrauma user-data folder not found. Launch the game once, then retry." }
$source = "D:\Steam\steamapps\workshop\content\602960\3851090051"
if (-not (Test-Path (Join-Path $source "filelist.xml"))) { throw "DTV-N Workshop content is not downloaded yet. Subscribe first and wait for download." }
$local = Join-Path $data "LocalMods"
$lists = Join-Path $data "ModLists"
New-Item -ItemType Directory -Force -Path $local,$lists | Out-Null
$out = Join-Path $local "QYZ_DTV-N_CN_Local"
$manifest = Join-Path $PSScriptRoot "collection\DTVN_GENERATION_V1.json"
python (Join-Path $PSScriptRoot "tools\fleet_build_dtvn_cn_package.py") --source $source --out $out --manifest $manifest
if ($LASTEXITCODE -ne 0) { throw "DTV-N localization package generation failed." }
Copy-Item (Join-Path $PSScriptRoot "profiles\QYZ_ONE_CLICK_FLEET_8_V1.xml") (Join-Path $lists "QYZ_ONE_CLICK_FLEET_8_V1.xml") -Force
Write-Host "DTV-N localized package generated. Select QYZ_ONE_CLICK_FLEET_8_V1 in the game's Mod menu."
