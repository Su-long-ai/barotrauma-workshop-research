param(
  [Parameter(Mandatory=$true)][string]$Profile,
  [Parameter(Mandatory=$true)][string]$Candidate
)
$ErrorActionPreference = "Stop"
$env:PREPLAY_PROFILE = $Profile
$out = Join-Path $env:RUNNER_TEMP ("world-g7-evidence-" + $Candidate)
$run = Join-Path $env:RUNNER_TEMP ("world-g7-" + $Candidate)
$sc = Join-Path $run "sc"
$server = Join-Path $run "server"
$lib = Join-Path $run "library"
New-Item -ItemType Directory -Path $out,$sc,$server,$lib -Force | Out-Null

python scripts/preplay_exact_server.py plan --artifacts $out
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Invoke-WebRequest -Uri "https://steamcdn-a.akamaihd.net/client/installer/steamcmd.zip" -OutFile "$sc\steamcmd.zip" -TimeoutSec 75
Expand-Archive "$sc\steamcmd.zip" "$sc" -Force
$exe = Join-Path $sc "steamcmd.exe"
$required = @(Get-Content (Join-Path $out "workshop_ids.txt"))
$download = Join-Path $out "steamcmd-download.log"

$PSNativeCommandUseErrorActionPreference = $false
$oldErr = $ErrorActionPreference
$ErrorActionPreference = "Continue"
Push-Location $sc
try {
  $serverInstalled = $false
  for ($i=1; $i -le 3; $i++) {
    & $exe +force_install_dir $server +login anonymous +app_update 1026340 validate +quit 2>&1 |
      Out-String -Stream | Tee-Object -FilePath $download -Append
    if ($LASTEXITCODE -eq 0 -and (Test-Path "$server\DedicatedServer.exe")) {
      $serverInstalled = $true
      break
    }
    Start-Sleep -Seconds (3 * $i)
  }
  if (-not $serverInstalled) { throw "Dedicated Server install failed" }

  $missing = $required
  for ($i=1; $i -le 3 -and $missing.Count -gt 0; $i++) {
    $commands = Join-Path $run "download.txt"
    @("@ShutdownOnFailedCommand 0", ('force_install_dir "' + $lib + '"'), "login anonymous") +
      @($missing | ForEach-Object { "workshop_download_item 602960 $_ validate" }) + @("quit") |
      Set-Content -Encoding ascii $commands
    & $exe +runscript $commands 2>&1 | Out-String -Stream | Tee-Object -FilePath $download -Append
    $missing = @($required | Where-Object {
      -not ((Test-Path "$lib\steamapps\workshop\content\602960\$_\filelist.xml") -or
            (Test-Path "$sc\steamapps\workshop\content\602960\$_\filelist.xml"))
    })
    if ($missing.Count -ne 0) { Start-Sleep -Seconds (4 * $i) }
  }
  if ($missing.Count -ne 0) { throw ("Missing Workshop filelists: " + ($missing -join ",")) }
} finally {
  Pop-Location
  $ErrorActionPreference = $oldErr
}

python scripts/preplay_exact_server.py server --server $server --library $lib --steamcmd $sc --artifacts $out --endurance-rounds 3 --round-seconds 85
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
