param(
    [string]$RuntimeDll = "$PSScriptRoot\bin_build_runtime\QYZQuickNpc_Runtime.dll"
)
$ErrorActionPreference = 'Stop'
if (-not (Test-Path $RuntimeDll)) { throw "Runtime DLL not found: $RuntimeDll" }

$candidates = @(
    "C:\Users\33086\AppData\Local\Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed\3855516005",
    "D:\steam\steamapps\common\Barotrauma\LocalMods\QYZ Quick NPC"
)

$targetRoot = $null
foreach ($candidate in $candidates) {
    if ((Test-Path "$candidate\PluginInfo.Runtime.xml") -and (Test-Path "$candidate\bin\QYZQuickNpc_Runtime.dll")) {
        $targetRoot = $candidate
        break
    }
}
if (-not $targetRoot) {
    throw "No bootstrapped QYZ Quick NPC 0.2+ package found. A one-time game/plugin reload is required first."
}

$next = "$targetRoot\bin\QYZQuickNpc_Runtime.next.dll"
Copy-Item -LiteralPath $RuntimeDll -Destination $next -Force
$srcHash = (Get-FileHash -LiteralPath $RuntimeDll -Algorithm SHA256).Hash
$dstHash = (Get-FileHash -LiteralPath $next -Algorithm SHA256).Hash
if ($srcHash -ne $dstHash) { throw "Staged Runtime hash mismatch." }

$request = "$targetRoot\hotreload.request"
Set-Content -LiteralPath $request -Value ("requested " + [DateTime]::UtcNow.ToString("O")) -Encoding UTF8
Write-Host "STAGED=$next"
Write-Host "REQUEST=$request"
Write-Host "SHA256=$($srcHash.ToLowerInvariant())"
Write-Host "The in-game Loader will process the request on its next polling tick."
