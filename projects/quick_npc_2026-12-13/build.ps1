$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    dotnet build .\QuickNpcHotLoader.csproj -c Release --nologo
    dotnet build .\QuickNpcRuntime.csproj -c Release --nologo
    Write-Host "Loader:  $PSScriptRoot\bin_build_loader\QYZQuickNpc_Loader.dll"
    Write-Host "Runtime: $PSScriptRoot\bin_build_runtime\QYZQuickNpc_Runtime.dll"
} finally {
    Pop-Location
}
