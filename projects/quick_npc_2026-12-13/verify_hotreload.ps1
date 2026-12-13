$ErrorActionPreference='Stop'
$game='D:\steam\steamapps\common\Barotrauma'
[System.Reflection.Assembly]::LoadFrom("$game\XNATypes.dll")|Out-Null
[System.Reflection.Assembly]::LoadFrom("$game\MonoGame.Framework.Windows.NetStandard.dll")|Out-Null
[System.Reflection.Assembly]::LoadFrom("$game\BarotraumaCore.dll")|Out-Null
$baro=[System.Reflection.Assembly]::LoadFrom("$game\Barotrauma.dll")
$loader=[System.Reflection.Assembly]::LoadFrom("$PSScriptRoot\bin_build_loader\QYZQuickNpc_Loader.dll")
$runtime=[System.Reflection.Assembly]::LoadFrom("$PSScriptRoot\bin_build_runtime\QYZQuickNpc_Runtime.dll")
$plugin=$baro.GetType('Barotrauma.Plugins.IBarotraumaPlugin',$true)
$pl=$baro.GetType('Barotrauma.Plugins.PluginLoader',$true)
$bf=[System.Reflection.BindingFlags]'Static,Public,NonPublic'
$checks=[ordered]@{
 LoaderImplementsPlugin=$plugin.IsAssignableFrom($loader.GetType('QYZQuickNpcHotLoaderMod.QuickNpcHotLoaderPlugin',$true))
 RuntimeImplementsPlugin=$plugin.IsAssignableFrom($runtime.GetType('QYZQuickNpcMod.QuickNpcPlugin',$true))
 RuntimeAssemblyName=($runtime.GetName().Name -eq 'QYZQuickNpc_Runtime')
 UnloadPlugin=[bool]$pl.GetMethod('UnloadPlugin',$bf)
 TryLoadPlugin=[bool]$pl.GetMethod('TryLoadPlugin',$bf)
 FinalizePluginLoad=[bool]$pl.GetMethod('FinalizePluginLoad',$bf)
 PurgeCache=[bool]$pl.GetMethod('PurgeCache',$bf)
 TryFindContentPackageForAssembly=[bool]$pl.GetMethod('TryFindContentPackageForAssembly',$bf)
 LoadedPluginsGetter=[bool]$pl.GetMethod('get_LoadedPlugins',$bf)
 UnloadedPluginsGetter=[bool]$pl.GetMethod('get_UnloadedPlugins',$bf)
 CheckUnloadedPlugins=[bool]$pl.GetMethod('CheckUnloadedPlugins',$bf)
}
$checks.GetEnumerator()|%{"$($_.Key)=$($_.Value)"}
$bad=@($checks.GetEnumerator()|?{-not $_.Value})
if($bad.Count){throw "FAIL: $($bad.Key -join ',')"}
"PASS loader=$($loader.GetName().Version) runtime=$($runtime.GetName().Version) game=$($baro.GetName().Version)"
