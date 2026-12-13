$ErrorActionPreference = 'Stop'
$game = 'D:\steam\steamapps\common\Barotrauma'
$plugin = Join-Path $PSScriptRoot 'bin\QYZQuickNpc.dll'

[System.Reflection.Assembly]::LoadFrom((Join-Path $game 'XNATypes.dll')) | Out-Null
[System.Reflection.Assembly]::LoadFrom((Join-Path $game 'MonoGame.Framework.Windows.NetStandard.dll')) | Out-Null
[System.Reflection.Assembly]::LoadFrom((Join-Path $game 'BarotraumaCore.dll')) | Out-Null
$baro = [System.Reflection.Assembly]::LoadFrom((Join-Path $game 'Barotrauma.dll'))
$plug = [System.Reflection.Assembly]::LoadFrom($plugin)

$character = $baro.GetType('Barotrauma.Character', $true)
$hull = $baro.GetType('Barotrauma.Hull', $true)
$playerInput = $baro.GetType('Barotrauma.PlayerInput', $true)
$msgBox = $baro.GetType('Barotrauma.GUIMessageBox', $true)
$pluginInterface = $baro.GetType('Barotrauma.Plugins.IBarotraumaPlugin', $true)
$pluginType = $plug.GetType('QYZQuickNpcMod.QuickNpcPlugin', $true)

$checks = [ordered]@{
    ImplementsPlugin = $pluginInterface.IsAssignableFrom($pluginType)
    TeleportTo = [bool]($character.GetMethod('TeleportTo', [type[]]@([Microsoft.Xna.Framework.Vector2])))
    CanInteractWithCharacter = [bool]($character.GetMethods() | Where-Object { $_.Name -eq 'CanInteractWith' -and $_.GetParameters().Count -eq 4 -and $_.GetParameters()[0].ParameterType -eq $character })
    CustomInteractionField = [bool]($character.GetField('onCustomInteract', [System.Reflection.BindingFlags]'Instance,NonPublic'))
    FindHull = [bool]($hull.GetMethods() | Where-Object { $_.Name -eq 'FindHull' })
    PlayerInputKeyHit = [bool]($playerInput.GetMethods() | Where-Object { $_.Name -eq 'KeyHit' -and $_.GetParameters().Count -eq 1 })
    GUIMessageBoxButtonsCtor = [bool]($msgBox.GetConstructors() | Where-Object { $_.GetParameters().Count -ge 3 -and $_.GetParameters()[2].ParameterType.IsArray })
}

$failed = @($checks.GetEnumerator() | Where-Object { -not $_.Value })
$checks.GetEnumerator() | ForEach-Object { "{0}={1}" -f $_.Key, $_.Value }
if ($failed.Count -gt 0) {
    throw "QYZ Quick NPC compatibility verification failed: $($failed.Key -join ', ')"
}

$hash = (Get-FileHash $plugin -Algorithm SHA256).Hash.ToLowerInvariant()
"PASS version=$($baro.GetName().Version) plugin=$($plug.GetName().Version) sha256=$hash"
