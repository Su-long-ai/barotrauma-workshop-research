param(
    [Parameter(Mandatory=$true)]
    [ValidateSet(
        "NEUTRAL","BETTER_HEALTH_UI","KUBEK","TACTICAL_SONAR","BAROTRAUMA_3D",
        "REAL_SONAR","NTCS_ISOLATED","EK_REMASTERED","VWO_ISOLATED",
        "BAROVERHAUL_ISOLATED","COL_ISOLATED"
    )]
    [string]$ProfileKey,
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [string]$SteamCmdDir = "",
    [switch]$DryRun
)

$ErrorActionPreference="Stop"
$RepoRoot=(Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Base=Join-Path $RepoRoot "projects\latest_unrestricted_cn_2026-12-07"
$IndexPathV4=Join-Path $Base "profiles\ACTIVE_PROFILE_INDEX_V4.json"
$IndexPathV3=Join-Path $Base "profiles\ACTIVE_PROFILE_INDEX_V3.json"
$IndexPath=if(Test-Path $IndexPathV4){$IndexPathV4}else{$IndexPathV3}
$Index=Get-Content -Raw -Encoding UTF8 $IndexPath | ConvertFrom-Json
$Profile=$Index.profiles | Where-Object { $_.Key -eq $ProfileKey }
if(-not $Profile){throw "Profile not found: $ProfileKey"}

$Game=(Resolve-Path $BarotraumaDir).Path
$Running=@(Get-Process -Name "Barotrauma","DedicatedServer" -ErrorAction SilentlyContinue)
if($Running.Count -gt 0){throw "Refusing Workshop sync while Barotrauma/DedicatedServer is running."}

$SteamApps=Split-Path (Split-Path $Game -Parent) -Parent
$SteamRoot=Split-Path $SteamApps -Parent
$WorkshopRoot=Join-Path $SteamApps "workshop\content\602960"
$ProfileXml=Join-Path $Base ($Profile.Profile -replace '/', '\')
[xml]$Xml=Get-Content -Raw -Encoding UTF8 $ProfileXml
$Ids=@($Xml.mods.Workshop | ForEach-Object {[string]$_.id} | Where-Object {$_})
$Missing=@($Ids | Where-Object {-not(Test-Path (Join-Path $WorkshopRoot $_))})

$Result=[ordered]@{
    generatedUtc=[DateTime]::UtcNow.ToString("o")
    profileKey=$ProfileKey
    workshopCount=$Ids.Count
    alreadyPresent=$Ids.Count-$Missing.Count
    missingBefore=$Missing
    downloaded=@()
    missingAfter=@()
    dryRun=[bool]$DryRun
}

if($DryRun -or $Missing.Count -eq 0){
    $Result.missingAfter=$Missing
    $Result | ConvertTo-Json -Depth 6
    exit 0
}

if(-not $SteamCmdDir){
    $SteamCmdDir=Join-Path $env:TEMP "qyz-steamcmd"
}
New-Item -ItemType Directory -Force -Path $SteamCmdDir | Out-Null
$SteamCmd=Join-Path $SteamCmdDir "steamcmd.exe"
if(-not(Test-Path $SteamCmd)){
    $Zip=Join-Path $SteamCmdDir "steamcmd.zip"
    Invoke-WebRequest -Uri "https://steamcdn-a.akamaihd.net/client/installer/steamcmd.zip" -OutFile $Zip
    Expand-Archive -Path $Zip -DestinationPath $SteamCmdDir -Force
}
if(-not(Test-Path $SteamCmd)){throw "steamcmd.exe unavailable after bootstrap"}

$Script=Join-Path $env:TEMP "qyz-workshop-$ProfileKey.txt"
"@ShutdownOnFailedCommand 0" | Set-Content $Script
"force_install_dir $SteamRoot" | Add-Content $Script
"login anonymous" | Add-Content $Script
foreach($id in $Missing){"workshop_download_item 602960 $id validate" | Add-Content $Script}
"quit" | Add-Content $Script

$oldNative=$PSNativeCommandUseErrorActionPreference
$PSNativeCommandUseErrorActionPreference=$false
$ErrorActionPreference="Continue"
& $SteamCmd +runscript $Script
$steamExit=$LASTEXITCODE
$ErrorActionPreference="Stop"
$PSNativeCommandUseErrorActionPreference=$oldNative
$global:LASTEXITCODE=0

$MissingAfter=@($Ids | Where-Object {-not(Test-Path (Join-Path $WorkshopRoot $_))})
$Downloaded=@($Missing | Where-Object {$MissingAfter -notcontains $_})
$Result.downloaded=$Downloaded
$Result.missingAfter=$MissingAfter
$Result["steamCmdExit"]=$steamExit
$Out=Join-Path $Game "QYZ_LAST_WORKSHOP_SYNC.json"
$Result | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $Out
$Result | ConvertTo-Json -Depth 6
if($MissingAfter.Count -gt 0){exit 2}
