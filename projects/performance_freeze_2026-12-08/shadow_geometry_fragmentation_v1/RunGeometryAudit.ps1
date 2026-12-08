param(
    [Parameter(Mandatory = $true)][string]$GameRoot,
    [string]$WorkshopRoot = (Join-Path $env:LOCALAPPDATA 'Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed')
)
$ErrorActionPreference = 'Stop'
$modRoot = Join-Path $WorkshopRoot '3621263586'
$zipPath = Join-Path $modRoot 'ShadowCulling.zip'
$filelistPath = Join-Path $modRoot 'filelist.xml'
if (-not (Test-Path $zipPath) -or -not (Test-Path $filelistPath)) { throw 'Shadow Culling 3621263586 is not installed at the expected Workshop path.' }
[xml]$manifest = Get-Content -LiteralPath $filelistPath -Raw
if ($manifest.contentpackage.modversion -ne '3.2.3' -or $manifest.contentpackage.gameversion -ne '1.15.34.1') {
    throw "Expected Shadow Culling 3.2.3 for 1.15.34.1; found $($manifest.contentpackage.modversion) / $($manifest.contentpackage.gameversion)"
}
$zipHash = (Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash
if ($zipHash -ne '8790AE492A57DFBA03C9CA69FA31765F9FDB16409C566D69379D7226BC8021DE') {
    throw "ShadowCulling.zip hash drifted: $zipHash"
}
Add-Type -AssemblyName System.IO.Compression.FileSystem
$sourceDir = Join-Path $PSScriptRoot 'source'
Remove-Item -LiteralPath $sourceDir -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path $sourceDir -Force | Out-Null
$names = @(
    'SharedProject/SharedSource/Geometry/Segment.cs',
    'SharedProject/SharedSource/Geometry/Shadow.cs',
    'SharedProject/SharedSource/Geometry/Ray2D.cs',
    'SharedProject/SharedSource/Geometry/RayRange.cs',
    'SharedProject/SharedSource/Geometry/Quadrant.cs'
)
$zip = [IO.Compression.ZipFile]::OpenRead($zipPath)
try {
    foreach ($name in $names) {
        $entry = $zip.Entries | Where-Object FullName -eq $name
        if (-not $entry) { throw "Missing source entry: $name" }
        $dest = Join-Path $sourceDir ([IO.Path]::GetFileName($name))
        [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $dest, $true)
    }
}
finally { $zip.Dispose() }
Push-Location $PSScriptRoot
try {
    $env:DOTNET_ROLL_FORWARD = 'Major'
    dotnet run --project .\GeometryAudit.csproj -c Release "-p:GameRoot=$GameRoot" --verbosity quiet
    if ($LASTEXITCODE -ne 0) { throw "Geometry audit failed with exit code $LASTEXITCODE" }
    Write-Host "Source archive SHA256: $zipHash"
    Write-Host "Results: $(Join-Path $PSScriptRoot 'results\latest.json')"
}
finally { Pop-Location }
