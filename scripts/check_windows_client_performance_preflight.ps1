param(
    [Parameter(Mandatory=$true)][string]$ConfigPath,
    [string]$OutPath = ""
)

$ErrorActionPreference = "Stop"

$result = [ordered]@{
    schema_version = 1
    policy = "windows-client-performance-preflight-v1"
    config_path = $ConfigPath
    config_exists = Test-Path -LiteralPath $ConfigPath
    barotrauma_running = $false
    barotrauma_pids = @()
    package_paths = @()
    workshop_ids = @()
    required = [ordered]@{
        shadow_culling_3621263586 = $false
        enhanced_loading_3623124595 = $false
        rebound_guard_3848036735 = $false
    }
    probe_residue = @()
    pass_for_mutating_ab = $false
    blockers = @()
    warnings = @()
}

$procs = @(Get-Process -Name Barotrauma -ErrorAction SilentlyContinue)
if ($procs.Count -gt 0) {
    $result.barotrauma_running = $true
    $result.barotrauma_pids = @($procs | ForEach-Object { $_.Id })
    $result.blockers += "Barotrauma is running; do not switch content packages or restart for A/B."
}

if (-not $result.config_exists) {
    $result.blockers += "config_player.xml not found."
} else {
    [xml]$xml = Get-Content -LiteralPath $ConfigPath -Raw
    $pkgs = @($xml.config.contentpackages.regularpackages.package | ForEach-Object { [string]$_.path })
    $result.package_paths = $pkgs
    $ids = @()
    foreach ($p in $pkgs) {
        if ($p -match '(?<!\d)(\d{10})(?!\d)') { $ids += $Matches[1] }
        if ($p -match '(?i)(__[^/\\]*PROBE[^/\\]*__|probe[_-]|test[_-]profile|skipgate)') {
            $result.probe_residue += $p
        }
    }
    $result.workshop_ids = @($ids | Sort-Object -Unique)
    $result.required.shadow_culling_3621263586 = $result.workshop_ids -contains "3621263586"
    $result.required.enhanced_loading_3623124595 = $result.workshop_ids -contains "3623124595"
    $result.required.rebound_guard_3848036735 = $result.workshop_ids -contains "3848036735"

    foreach ($kv in $result.required.GetEnumerator()) {
        if (-not $kv.Value) { $result.blockers += "Missing required performance package: $($kv.Key)." }
    }
    if ($result.probe_residue.Count -gt 0) {
        $result.blockers += "Test/probe package residue is enabled."
    }
}

$result.pass_for_mutating_ab = ($result.blockers.Count -eq 0)
$json = $result | ConvertTo-Json -Depth 8
if ($OutPath) {
    $parent = Split-Path -Parent $OutPath
    if ($parent) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
    Set-Content -LiteralPath $OutPath -Value $json -Encoding UTF8
}
$json
