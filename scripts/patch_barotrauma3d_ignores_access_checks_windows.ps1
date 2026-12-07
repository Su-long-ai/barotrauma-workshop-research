param(
    [string]$BarotraumaDir = "D:\steam\steamapps\common\Barotrauma",
    [string]$WorkshopId = "3847199015",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

if (Get-Process -Name "Barotrauma" -ErrorAction SilentlyContinue) {
    throw "Barotrauma is running. Close the client before patching the Barotrauma 3D assembly."
}

$ExpectedVersion = "0.1.5"
$ExpectedOriginalSha256 = "14BD63D7B5918A1E51103B8AD4CC42BBDA9E90C94CD39E1D23B78E2CB1039AD4"

$Game = (Resolve-Path $BarotraumaDir).Path
$CecilPath = Join-Path $Game "Mono.Cecil.dll"
$MonoModUtilsPath = Join-Path $Game "MonoMod.Utils.dll"
if (-not (Test-Path $CecilPath)) { throw "Mono.Cecil.dll missing: $CecilPath" }
if (-not (Test-Path $MonoModUtilsPath)) { throw "MonoMod.Utils.dll missing: $MonoModUtilsPath" }

$WorkshopRoot = Join-Path $env:LOCALAPPDATA "Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed\$WorkshopId"
$FileList = Join-Path $WorkshopRoot "filelist.xml"
$TargetDll = Join-Path $WorkshopRoot "bin\Client\Windows\Barotrauma3D.Workshop.dll"
if (-not (Test-Path $FileList)) { throw "Barotrauma 3D filelist missing: $FileList" }
if (-not (Test-Path $TargetDll)) { throw "Barotrauma 3D client DLL missing: $TargetDll" }

[xml]$Package = Get-Content -Raw -Encoding UTF8 $FileList
$ModVersion = [string]$Package.contentpackage.modversion
if ($ModVersion -ne $ExpectedVersion) {
    throw "Unsupported Barotrauma 3D modversion '$ModVersion'; expected '$ExpectedVersion'. Re-audit before patching."
}

$CurrentSha256 = (Get-FileHash $TargetDll -Algorithm SHA256).Hash.ToUpperInvariant()

Add-Type -Path $CecilPath

function Read-AssemblyInMemory([string]$Path) {
    $rp = New-Object Mono.Cecil.ReaderParameters
    $rp.InMemory = $true
    return [Mono.Cecil.AssemblyDefinition]::ReadAssembly($Path, $rp)
}

function Get-PatchState([string]$Path) {
    $asm = Read-AssemblyInMemory $Path
    try {
        $local = $asm.MainModule.GetType(
            "System.Runtime.CompilerServices",
            "IgnoresAccessChecksToAttribute"
        )
        $attrs = @($asm.CustomAttributes | Where-Object {
            $_.AttributeType.FullName -eq "System.Runtime.CompilerServices.IgnoresAccessChecksToAttribute"
        })
        $monoRef = @($asm.MainModule.AssemblyReferences | Where-Object { $_.Name -eq "MonoMod.Utils" })
        $attrScope = if ($attrs.Count -eq 1) { [string]$attrs[0].AttributeType.Scope.Name } else { "" }
        return [ordered]@{
            LocalDuplicateTypePresent = [bool]$local
            AttributeCount = $attrs.Count
            AttributeScope = $attrScope
            MonoModUtilsReferenceCount = $monoRef.Count
        }
    } finally {
        $asm.Dispose()
    }
}

$Before = Get-PatchState $TargetDll
$AlreadyPatched = (
    -not $Before.LocalDuplicateTypePresent -and
    $Before.AttributeCount -eq 1 -and
    $Before.AttributeScope -eq "MonoMod.Utils"
)

if ($AlreadyPatched) {
    Write-Host "Barotrauma 3D assembly is already patched."
    Write-Host "SHA256: $CurrentSha256"
    $Before | ConvertTo-Json -Depth 5
    exit 0
}

if ($CurrentSha256 -ne $ExpectedOriginalSha256) {
    throw "Unexpected Barotrauma 3D DLL SHA256: $CurrentSha256. Expected original $ExpectedOriginalSha256. Re-audit before patching."
}
if (-not $Before.LocalDuplicateTypePresent -or $Before.AttributeCount -ne 1) {
    throw "Unexpected Barotrauma 3D assembly structure before patching."
}

Write-Host "Barotrauma 3D modversion: $ModVersion"
Write-Host "Original SHA256: $CurrentSha256"
Write-Host "Duplicate embedded attribute type: $($Before.LocalDuplicateTypePresent)"
Write-Host "Assembly-level IgnoresAccessChecksToAttribute count: $($Before.AttributeCount)"

if ($DryRun) {
    Write-Host "DryRun: prerequisites and original structure verified; no files changed."
    exit 0
}

$Stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$BackupRoot = Join-Path $Game "_QYZ_Backup\barotrauma3d-assembly-$Stamp"
New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null
$BackupDll = Join-Path $BackupRoot "Barotrauma3D.Workshop.dll"
Copy-Item -Force $TargetDll $BackupDll

$TempDll = Join-Path $BackupRoot "Barotrauma3D.Workshop.patched.dll"

$Asm = Read-AssemblyInMemory $TargetDll
$Utils = Read-AssemblyInMemory $MonoModUtilsPath
try {
    $LocalType = $Asm.MainModule.GetType(
        "System.Runtime.CompilerServices",
        "IgnoresAccessChecksToAttribute"
    )
    if (-not $LocalType) { throw "Embedded duplicate type disappeared during patch preparation." }

    $UtilsType = $Utils.MainModule.GetType(
        "System.Runtime.CompilerServices",
        "IgnoresAccessChecksToAttribute"
    )
    if (-not $UtilsType -or -not $UtilsType.IsPublic) {
        throw "Public MonoMod.Utils IgnoresAccessChecksToAttribute type not available."
    }

    $UtilsCtor = @($UtilsType.Methods | Where-Object {
        $_.Name -eq ".ctor" -and
        $_.IsPublic -and
        $_.Parameters.Count -eq 1 -and
        $_.Parameters[0].ParameterType.FullName -eq "System.String"
    }) | Select-Object -First 1
    if (-not $UtilsCtor) { throw "Public MonoMod.Utils attribute constructor not available." }

    $Attrs = @($Asm.CustomAttributes | Where-Object {
        $_.AttributeType.FullName -eq "System.Runtime.CompilerServices.IgnoresAccessChecksToAttribute"
    })
    if ($Attrs.Count -ne 1) { throw "Expected exactly one assembly-level attribute." }
    if ([string]$Attrs[0].ConstructorArguments[0].Value -ne "Barotrauma") {
        throw "Unexpected IgnoresAccessChecksToAttribute target."
    }

    $Attrs[0].Constructor = $Asm.MainModule.ImportReference($UtilsCtor)
    if (-not $Asm.MainModule.Types.Remove($LocalType)) {
        throw "Failed to remove embedded duplicate attribute type."
    }

    $Asm.Write($TempDll)
} finally {
    $Asm.Dispose()
    $Utils.Dispose()
}

$After = Get-PatchState $TempDll
if ($After.LocalDuplicateTypePresent) { throw "Patched assembly still contains duplicate type." }
if ($After.AttributeCount -ne 1 -or $After.AttributeScope -ne "MonoMod.Utils") {
    throw "Patched assembly attribute was not retargeted to MonoMod.Utils."
}
if ($After.MonoModUtilsReferenceCount -ne 1) {
    throw "Patched assembly must contain exactly one MonoMod.Utils reference."
}

$PatchedSha256 = (Get-FileHash $TempDll -Algorithm SHA256).Hash.ToUpperInvariant()
Copy-Item -Force $TempDll $TargetDll

$InstalledSha256 = (Get-FileHash $TargetDll -Algorithm SHA256).Hash.ToUpperInvariant()
if ($InstalledSha256 -ne $PatchedSha256) {
    throw "Installed patched DLL hash mismatch."
}

$Result = [ordered]@{
    PatchedAtUtc = [DateTime]::UtcNow.ToString("o")
    WorkshopId = $WorkshopId
    ModVersion = $ModVersion
    OriginalSha256 = $CurrentSha256
    PatchedSha256 = $PatchedSha256
    TargetDll = $TargetDll
    BackupDll = $BackupDll
    MonoModUtils = [Reflection.AssemblyName]::GetAssemblyName($MonoModUtilsPath).FullName
    Before = $Before
    After = $After
}
$ResultPath = Join-Path $Game "QYZ_BAROTRAUMA3D_ASSEMBLY_PATCH.json"
$Result | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 $ResultPath

Write-Host "Barotrauma 3D assembly patch applied."
Write-Host "Backup: $BackupDll"
Write-Host "Patched SHA256: $PatchedSha256"
Write-Host "State: $ResultPath"
$Result | ConvertTo-Json -Depth 8
