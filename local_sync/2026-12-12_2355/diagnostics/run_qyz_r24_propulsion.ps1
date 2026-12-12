$ErrorActionPreference='Stop'
$root='D:\baro_mod_sources\r20_strong_batch3_server'
$cfg=Join-Path $root 'config_player.xml'
$bak=Join-Path $root ('config_player.xml.qyz-propulsion-bak-'+(Get-Date -Format 'yyyyMMdd-HHmmss'))
Copy-Item -LiteralPath $cfg -Destination $bak -Force
try {
  [xml]$x=Get-Content -LiteralPath $cfg -Raw
  $rp=$x.config.contentpackages.regularpackages
  foreach($path in @('LocalMods/QYZ_OMEGA_R24_RUNTIME/filelist.xml','LocalMods/QYZ_OMEGA_R24_PROPULSION_PROBE/filelist.xml')){
    $found=@($rp.package | Where-Object { $_.path -eq $path }).Count -gt 0
    if(-not $found){
      $n=$x.CreateElement('package')
      $n.SetAttribute('path',$path)
      $n.SetAttribute('enabled','true')
      [void]$rp.AppendChild($n)
    }
  }
  $x.Save($cfg)
  $result=Join-Path $root 'LocalMods\QYZ_OMEGA_R24_PROPULSION_PROBE\RESULT.txt'
  Remove-Item -LiteralPath $result -ErrorAction SilentlyContinue
  $log=Join-Path $root ('qyz_r24_propulsion_run_'+(Get-Date -Format 'yyyyMMdd_HHmmss')+'.txt')
  $psi=[System.Diagnostics.ProcessStartInfo]::new()
  $psi.FileName=(Join-Path $root 'DedicatedServer.exe')
  $psi.WorkingDirectory=$root
  $psi.UseShellExecute=$false
  $psi.RedirectStandardInput=$true
  $psi.RedirectStandardOutput=$true
  $psi.RedirectStandardError=$true
  $p=[System.Diagnostics.Process]::new()
  $p.StartInfo=$psi
  [void]$p.Start()
  $outTask=$p.StandardOutput.ReadToEndAsync()
  $errTask=$p.StandardError.ReadToEndAsync()
  function Send-Line([string]$s,[int]$wait){
    Start-Sleep -Seconds $wait
    $p.StandardInput.WriteLine($s)
    $p.StandardInput.Flush()
  }
  Send-Line 'sub "乾元·极 [R24 RUNTIME]"' 38
  Send-Line 'gamemode campaign' 2
  Send-Line 'y' 1
  Send-Line ('qyz-r24-prop-'+(Get-Date -Format 'HHmmss')) 1
  Start-Sleep -Seconds 62
  if(Test-Path $result){
    'RESULT_READY'
    Get-Content -LiteralPath $result
  } else {
    'RESULT_NOT_READY'
  }
  Send-Line 'endgame' 1
  Send-Line 'exit' 4
  if(-not $p.WaitForExit(20000)){
    $p.Kill($true)
    $p.WaitForExit()
  }
  $txt=$outTask.Result+[Environment]::NewLine+'STDERR'+[Environment]::NewLine+$errTask.Result
  Set-Content -LiteralPath $log -Value $txt -Encoding UTF8
  "RUN_LOG=$log"
  "EXIT_CODE=$($p.ExitCode)"
  if(Test-Path $result){
    'FINAL_RESULT'
    Get-Content -LiteralPath $result
  }
} finally {
  Copy-Item -LiteralPath $bak -Destination $cfg -Force
  "CONFIG_RESTORED=$bak"
}