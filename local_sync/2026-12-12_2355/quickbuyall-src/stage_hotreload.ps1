param(
    [string]$RuntimeDll = "",
    [switch]$ForceSameVersion
)

$ErrorActionPreference = "Stop"
$workshopId = "3854340017"
$gameRoot = "D:\steam\steamapps\common\Barotrauma"
$devRoot = Join-Path $gameRoot "LocalMods\QuickBuyAll"
$installedRoot = Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed\$workshopId"

if ([string]::IsNullOrWhiteSpace($RuntimeDll)) {
    $RuntimeDll = Join-Path $devRoot "bin_build_v194_runtime\QuickBuyAll_Runtime.dll"
}
$RuntimeDll = [IO.Path]::GetFullPath($RuntimeDll)

$fileList = Join-Path $installedRoot "filelist.xml"
$loaderDll = Join-Path $installedRoot "bin\QuickBuyAll_Loader.dll"
$activeDll = Join-Path $installedRoot "bin\QuickBuyAll_Runtime.dll"
$nextDll = Join-Path $installedRoot "bin\QuickBuyAll_Runtime.next.dll"
$request = Join-Path $installedRoot "hotreload.request"
$status = Join-Path $installedRoot "hotreload_status.txt"

if (!(Test-Path $fileList)) {
    throw "Workshop $workshopId is not installed locally."
}

[xml]$pkg = Get-Content $fileList -Raw
$modVersion = [version]$pkg.ContentPackage.modversion

if ($modVersion -lt [version]"1.9.4" -or !(Test-Path $loaderDll) -or !(Test-Path $activeDll)) {
    Write-Output "BOOTSTRAP_REQUIRED"
    Write-Output "Installed package is $modVersion. A normal game/plugin reload is required once to install the 1.9.4 Loader+Runtime layout."
    exit 2
}

if (!(Test-Path $RuntimeDll)) {
    throw "Runtime build not found: $RuntimeDll"
}

$incoming = [Reflection.AssemblyName]::GetAssemblyName($RuntimeDll)
if ($incoming.Name -ne "QuickBuyAll_Runtime") {
    throw "Staged assembly must be QuickBuyAll_Runtime, got $($incoming.Name)."
}

$current = [Reflection.AssemblyName]::GetAssemblyName($activeDll)
if (!$ForceSameVersion -and $incoming.Version -lt $current.Version) {
    throw "Refusing runtime downgrade $($current.Version) -> $($incoming.Version)."
}

Copy-Item $RuntimeDll $nextDll -Force
$stagedHash = (Get-FileHash $nextDll -Algorithm SHA256).Hash
$sourceHash = (Get-FileHash $RuntimeDll -Algorithm SHA256).Hash
if ($stagedHash -ne $sourceHash) {
    Remove-Item $nextDll -Force -ErrorAction SilentlyContinue
    throw "Staged runtime hash mismatch."
}

Set-Content $request ("runtime=" + $incoming.Version + "; sha256=" + $stagedHash + "; utc=" + [DateTime]::UtcNow.ToString("O"))

Write-Output "HOTRELOAD_STAGED"
Write-Output "Current=$($current.Version)"
Write-Output "Next=$($incoming.Version)"
Write-Output "SHA256=$stagedHash"
Write-Output "Request=$request"

# The Loader consumes the request on its own PreUpdate hook. Do not poll forever:
# one bounded readback is enough for interactive/manual use; automation can read
# hotreload_status.txt separately.
Start-Sleep -Milliseconds 1200
if (Test-Path $status) {
    Write-Output "STATUS:"
    Get-Content $status -Raw
}
