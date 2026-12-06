param(
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [int]$LookbackMinutes = 180,
    [string]$OutputJson = ""
)

$ErrorActionPreference = "Stop"
$Game = (Resolve-Path $BarotraumaDir).Path
$Since = (Get-Date).ToUniversalTime().AddMinutes(-1 * [Math]::Abs($LookbackMinutes))
$StatePath = Join-Path $Game "QYZ_LAST_INSTALL.json"
$InstallState = $null
if (Test-Path $StatePath) {
    try { $InstallState = Get-Content -Raw -Encoding UTF8 $StatePath | ConvertFrom-Json } catch {}
}

$Roots = @()
if ($env:LOCALAPPDATA) {
    $Roots += (Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma")
    $Roots += (Join-Path $env:LOCALAPPDATA "Barotrauma")
}
$Roots += $Game
$Roots = @($Roots | Where-Object { $_ -and (Test-Path $_) } | Select-Object -Unique)

$CandidateFiles = @()
foreach ($root in $Roots) {
    $CandidateFiles += @(Get-ChildItem -Path $root -Recurse -File -ErrorAction SilentlyContinue |
        Where-Object {
            $_.LastWriteTimeUtc -ge $Since -and
            $_.Length -le 8MB -and
            $_.Extension.ToLowerInvariant() -in @(".log",".txt",".xml")
        })
}
$CandidateFiles = @($CandidateFiles | Sort-Object FullName -Unique)

$MaterialPatterns = @(
    "Unhandled Exception",
    "Fatal Error",
    "failed to load content",
    "could not load content",
    "duplicate identifier",
    "assembly compilation failed",
    "Compilation failed for assembly",
    "Package Error:",
    "error CS",
    "plugin failed",
    "MoonSharp.Interpreter.NetRuntimeException",
    "ScriptStackOverflowException",
    "DirectoryNotFoundException"
)
$InterestingPatterns = @(
    "LuaCs",
    "CSharp",
    "Compiling assembly",
    "Activating IAssemblyPlugin",
    "Server started",
    "Exception",
    "Error",
    "Warning",
    "Kubek",
    "Neurotrauma",
    "Barotraumatic",
    "Enhanced Armaments",
    "Combat Overhaul",
    "Real Sonar",
    "Tactical Sonar",
    "EK "
)

$Evidence = @()
$Material = @()
foreach ($file in $CandidateFiles) {
    $text = ""
    try { $text = Get-Content -Raw -ErrorAction Stop $file.FullName } catch { continue }
    $lines = @($text -split "\r?\n")
    $hits = @()
    foreach ($line in $lines) {
        if (-not $line) { continue }
        if ($InterestingPatterns | Where-Object { $line.IndexOf($_,[System.StringComparison]::OrdinalIgnoreCase) -ge 0 }) {
            $hits += $line
        }
        foreach ($p in $MaterialPatterns) {
            if ($line.IndexOf($p,[System.StringComparison]::OrdinalIgnoreCase) -ge 0) {
                $Material += [ordered]@{ file=$file.FullName; pattern=$p; line=$line }
                break
            }
        }
    }
    if ($hits.Count -gt 0) {
        $Evidence += [ordered]@{
            file = $file.FullName
            lastWriteTimeUtc = $file.LastWriteTimeUtc.ToString("o")
            bytes = [int64]$file.Length
            hits = @($hits | Select-Object -Last 120)
        }
    }
}

$Processes = @(Get-Process -Name "Barotrauma","DedicatedServer" -ErrorAction SilentlyContinue | ForEach-Object {
    [ordered]@{ name=$_.ProcessName; id=$_.Id; startTime=try{$_.StartTime.ToString("o")}catch{""} }
})

$Result = [ordered]@{
    generatedUtc = [DateTime]::UtcNow.ToString("o")
    lookbackMinutes = $LookbackMinutes
    sinceUtc = $Since.ToString("o")
    gameDir = $Game
    profileKey = if ($InstallState) { [string]$InstallState.ProfileKey } else { "" }
    installStatePresent = [bool]$InstallState
    rootsScanned = $Roots
    candidateFileCount = $CandidateFiles.Count
    evidenceFileCount = $Evidence.Count
    materialErrorCount = $Material.Count
    materialErrors = $Material
    evidence = $Evidence
    processes = $Processes
    pass = ($Material.Count -eq 0)
}

if (-not $OutputJson) { $OutputJson = Join-Path $Game "QYZ_POST_SMOKE_AUDIT.json" }
$Result | ConvertTo-Json -Depth 10 | Set-Content -Encoding UTF8 $OutputJson
$Result | ConvertTo-Json -Depth 10
