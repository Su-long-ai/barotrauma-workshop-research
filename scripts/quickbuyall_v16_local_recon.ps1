param(
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [string]$OutFile = (Join-Path $env:TEMP "QYZ_QuickBuyAll_v16_recon.json")
)

$ErrorActionPreference = "Stop"
$modDir = Join-Path $BarotraumaDir "LocalMods\QuickBuyAll"

function Get-HashOrNull([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $null }
    return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant()
}

if (-not (Test-Path -LiteralPath $modDir -PathType Container)) {
    throw "QuickBuyAll mod directory not found: $modDir"
}

$allFiles = @(Get-ChildItem -LiteralPath $modDir -Recurse -File -Force)
$interesting = @($allFiles | Where-Object {
    $_.Extension -in @(".cs",".csproj",".sln",".dll",".xml",".json",".txt",".config")
})

$commands = @(
    "buyallstation",
    "buyallstore",
    "buystatus",
    "buyprofile",
    "buytarget",
    "buyresetlearning",
    "smart_stock_state.json",
    "QuickBuyAll"
)

$sourceHits = @()
foreach ($file in @($allFiles | Where-Object { $_.Extension -in @(".cs",".txt",".xml",".json",".config") })) {
    $matches = @()
    foreach ($needle in $commands) {
        try {
            if (Select-String -LiteralPath $file.FullName -Pattern $needle -SimpleMatch -Quiet) {
                $matches += $needle
            }
        } catch {}
    }
    if ($matches.Count -gt 0) {
        $sourceHits += [pscustomobject]@{
            path = $file.FullName
            relative_path = [IO.Path]::GetRelativePath($modDir, $file.FullName)
            matches = $matches
            sha256 = Get-HashOrNull $file.FullName
            last_write_utc = $file.LastWriteTimeUtc.ToString("o")
        }
    }
}

$dlls = @($allFiles | Where-Object { $_.Extension -ieq ".dll" } | ForEach-Object {
    [pscustomobject]@{
        path = $_.FullName
        relative_path = [IO.Path]::GetRelativePath($modDir, $_.FullName)
        name = $_.Name
        length = $_.Length
        sha256 = Get-HashOrNull $_.FullName
        last_write_utc = $_.LastWriteTimeUtc.ToString("o")
        looks_v15 = $_.Name -match "(?i)quickbuyall.*v?1?5|quickbuyall_v15"
        looks_v14 = $_.Name -match "(?i)quickbuyall.*v?1?4|quickbuyall_v14"
        looks_v13 = $_.Name -match "(?i)quickbuyall.*v?1?3|quickbuyall_v13"
    }
})

$projectFiles = @($interesting | Where-Object { $_.Extension -in @(".csproj",".sln") } | ForEach-Object {
    [pscustomobject]@{
        path = $_.FullName
        relative_path = [IO.Path]::GetRelativePath($modDir, $_.FullName)
        sha256 = Get-HashOrNull $_.FullName
        last_write_utc = $_.LastWriteTimeUtc.ToString("o")
    }
})

$configFiles = @($interesting | Where-Object {
    $_.Name -in @("filelist.xml","ModConfig.xml","smart_stock_state.json") -or
    $_.Name -match "(?i)quickbuy"
} | ForEach-Object {
    [pscustomobject]@{
        path = $_.FullName
        relative_path = [IO.Path]::GetRelativePath($modDir, $_.FullName)
        sha256 = Get-HashOrNull $_.FullName
        length = $_.Length
        last_write_utc = $_.LastWriteTimeUtc.ToString("o")
    }
})

$assemblyText = @()
foreach ($cfg in @($allFiles | Where-Object { $_.Name -in @("filelist.xml","ModConfig.xml") })) {
    try {
        $text = Get-Content -LiteralPath $cfg.FullName -Raw
        $assemblyText += [pscustomobject]@{
            path = $cfg.FullName
            text = $text
        }
    } catch {}
}

$gameVersionEvidence = $null
$versionFiles = @(
    (Join-Path $BarotraumaDir "Content\ContentPackages\Vanilla.xml"),
    (Join-Path $BarotraumaDir "config_player.xml")
)
foreach ($vf in $versionFiles) {
    if (Test-Path -LiteralPath $vf -PathType Leaf) {
        $gameVersionEvidence = [pscustomobject]@{
            path = $vf
            sha256 = Get-HashOrNull $vf
        }
        break
    }
}

$report = [ordered]@{
    schema = "qyz.quickbuyall.v16.local-recon.v1"
    generated_utc = [DateTime]::UtcNow.ToString("o")
    read_only_inventory = $true
    barotrauma_dir = $BarotraumaDir
    mod_dir = $modDir
    mod_dir_exists = $true
    total_files = $allFiles.Count
    dlls = $dlls
    source_hits = $sourceHits
    project_files = $projectFiles
    config_files = $configFiles
    assembly_config_text = $assemblyText
    game_version_evidence = $gameVersionEvidence
    expected_prior_state = [ordered]@{
        mod_name = "QuickBuyAll"
        expected_current_generation = "v1.5"
        expected_rollback_generations = @("v1.4","v1.3")
        expected_state_file = "smart_stock_state.json"
        expected_commands = @("buyallstation","buyallstore","buystatus","buyprofile","buytarget","buyresetlearning")
        expected_hotkey = "F8"
    }
}

$parent = Split-Path -Parent $OutFile
if ($parent -and -not (Test-Path -LiteralPath $parent)) {
    New-Item -ItemType Directory -Force -Path $parent | Out-Null
}
$report | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $OutFile -Encoding UTF8
$report | ConvertTo-Json -Depth 12
