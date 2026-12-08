param(
  [Parameter(Mandatory=$true)][string]$ServerRoot,
  [Parameter(Mandatory=$true)][string]$WorkRoot,
  [Parameter(Mandatory=$true)][string]$EvidenceOut
)

$ErrorActionPreference="Stop"
$SourceRepo="https://github.com/NotAlwaysTrue/Vanilla-Components-Expanded.git"
$SourceCommit="cb4a0fa1fbbb2f5f05ca02627489ca11bd3b030a"
$TargetGame="1.15.34.1"

if(-not(Test-Path "$ServerRoot/DedicatedServer.dll")){throw "DedicatedServer.dll missing"}
if(-not(Test-Path "$ServerRoot/BarotraumaCore.dll")){throw "BarotraumaCore.dll missing"}
New-Item -ItemType Directory -Force $WorkRoot,(Split-Path -Parent $EvidenceOut)|Out-Null
$VceRoot=Join-Path $WorkRoot "vce"
$Refs=Join-Path $WorkRoot "real11534refs"
$Publicizer=Join-Path $WorkRoot "publicizer"
if(Test-Path $VceRoot){Remove-Item -Recurse -Force $VceRoot}
if(Test-Path $Refs){Remove-Item -Recurse -Force $Refs}
if(Test-Path $Publicizer){Remove-Item -Recurse -Force $Publicizer}

git clone --quiet $SourceRepo $VceRoot
if($LASTEXITCODE -ne 0){throw "VCE clone failed"}
Push-Location $VceRoot
git checkout --quiet $SourceCommit
if($LASTEXITCODE -ne 0){throw "VCE pinned checkout failed"}
$actual=(git rev-parse HEAD).Trim()
Pop-Location
if($actual -ne $SourceCommit){throw "VCE source drift: $actual"}

New-Item -ItemType Directory -Force $Publicizer,$Refs|Out-Null
Push-Location $Publicizer
dotnet new console --framework net8.0 --force | Out-Null
dotnet add package Mono.Cecil --version 0.11.6 | Out-Null
@'
using System.Text.Json;
using Mono.Cecil;

static IEnumerable<TypeDefinition> Types(TypeDefinition t)
{
    yield return t;
    foreach (var n in t.NestedTypes)
        foreach (var x in Types(n)) yield return x;
}
static void Publicize(string source, string dest, IAssemblyResolver resolver)
{
    var asm=AssemblyDefinition.ReadAssembly(source,new ReaderParameters{ReadWrite=false,ReadSymbols=false,AssemblyResolver=resolver});
    foreach(var type in asm.MainModule.Types.SelectMany(Types))
    {
        if(type.IsNested) type.Attributes=(type.Attributes & ~TypeAttributes.VisibilityMask)|TypeAttributes.NestedPublic;
        else type.Attributes=(type.Attributes & ~TypeAttributes.VisibilityMask)|TypeAttributes.Public;
        foreach(var field in type.Fields)
            field.Attributes=(field.Attributes & ~FieldAttributes.FieldAccessMask)|FieldAttributes.Public;
        foreach(var method in type.Methods)
            method.Attributes=(method.Attributes & ~MethodAttributes.MemberAccessMask)|MethodAttributes.Public;
    }
    asm.Write(dest);
}

var server=Environment.GetEnvironmentVariable("QYZ_VCE_SERVER")!;
var outDir=Environment.GetEnvironmentVariable("QYZ_VCE_REFS")!;
Directory.CreateDirectory(outDir);
var resolver=new DefaultAssemblyResolver();
resolver.AddSearchDirectory(server);
resolver.AddSearchDirectory(Path.Combine(server,"Content"));
var game=new[]{"DedicatedServer.dll","BarotraumaCore.dll"};
var identities=new Dictionary<string,string>();
foreach(var n in game)
{
    var src=Path.Combine(server,n);
    var dst=Path.Combine(outDir,n);
    Publicize(src,dst,resolver);
    identities[n]=AssemblyDefinition.ReadAssembly(src).Name.FullName;
}
var deps=new List<object>();
foreach(var p in Directory.EnumerateFiles(server,"*.dll",SearchOption.TopDirectoryOnly))
{
    var n=Path.GetFileName(p);
    if(game.Contains(n,StringComparer.OrdinalIgnoreCase)) continue;
    try
    {
        using var a=AssemblyDefinition.ReadAssembly(p);
        var an=a.Name.Name;
        if(an.StartsWith("System.",StringComparison.Ordinal) || an=="System" || an=="netstandard" ||
           an=="mscorlib" || an=="Microsoft.CSharp") continue;
        deps.Add(new{path=p,name=an,identity=a.Name.FullName});
    }
    catch {}
}
File.WriteAllText(Path.Combine(outDir,"REFERENCE_IDENTITY.json"),
    JsonSerializer.Serialize(new{server,gameIdentities=identities,managedDependencyRefs=deps},
    new JsonSerializerOptions{WriteIndented=true}));
'@ | Set-Content -Encoding UTF8 Program.cs
$env:QYZ_VCE_SERVER=$ServerRoot
$env:QYZ_VCE_REFS=$Refs
dotnet run -c Release
if($LASTEXITCODE -ne 0){throw "publicizer failed"}
Pop-Location

$refIdentity=Get-Content (Join-Path $Refs "REFERENCE_IDENTITY.json") -Raw | ConvertFrom-Json
$referenceItems=@()
$referenceItems += [pscustomobject]@{Name="BarotraumaCore";Path=(Join-Path $Refs "BarotraumaCore.dll")}
$referenceItems += [pscustomobject]@{Name="DedicatedServer";Path=(Join-Path $Refs "DedicatedServer.dll")}
foreach($d in $refIdentity.managedDependencyRefs){
  $referenceItems += [pscustomobject]@{Name=[string]$d.name;Path=[string]$d.path}
}
$seen=@{}
$xmlRefs=New-Object System.Collections.Generic.List[string]
foreach($i in $referenceItems){
  $key=$i.Name.ToLowerInvariant()
  if($seen.ContainsKey($key)){continue}
  $seen[$key]=$true
  $p=([string]$i.Path).Replace("\","/")
  $xmlRefs.Add("    <Reference Include=`"$($i.Name)`">")
  $xmlRefs.Add("      <HintPath>$p</HintPath>")
  $xmlRefs.Add("      <Private>false</Private>")
  $xmlRefs.Add("    </Reference>")
}
$Shared=Join-Path $VceRoot "CsProjectSource/SharedProject/SharedItems.props"
$sharedText=@"
<Project>
  <ItemGroup>
$($xmlRefs -join "`n")
    <PackageReference Include="HarmonyX" Version="2.16.0" />
  </ItemGroup>
  <Import Project="..\References.props" />
  <PropertyGroup>
    <GameVersion>$TargetGame</GameVersion>
  </PropertyGroup>
  <ItemGroup Label="BarotraumaMetadata">
    <AssemblyAttribute Include="System.Reflection.AssemblyMetadataAttribute">
      <_Parameter1>RepositoryUrl</_Parameter1>
      <_Parameter2>$SourceRepo</_Parameter2>
    </AssemblyAttribute>
    <AssemblyAttribute Include="System.Reflection.AssemblyMetadataAttribute">
      <_Parameter1>GameVersion</_Parameter1>
      <_Parameter2>$TargetGame</_Parameter2>
    </AssemblyAttribute>
  </ItemGroup>
</Project>
"@
Set-Content -Encoding UTF8 $Shared $sharedText
$RefsProps=Join-Path $VceRoot "CsProjectSource/References.props"
$rp=Get-Content $RefsProps -Raw
if($rp -notmatch 'System.Collections.Immutable" Version="9\.0\.0"'){
  throw "VCE immutable 9.0.0 anchor missing"
}
$rp=$rp.Replace('System.Collections.Immutable" Version="9.0.0"','System.Collections.Immutable" Version="8.0.0"')
Set-Content -Encoding UTF8 $RefsProps $rp

Push-Location $VceRoot
dotnet restore CsProjectSource/ServerProject/LinuxServer.csproj --force --no-cache
if($LASTEXITCODE -ne 0){throw "VCE restore failed"}
dotnet build CsProjectSource/ServerProject/LinuxServer.csproj -c Release --no-restore
if($LASTEXITCODE -ne 0){throw "VCE build failed"}
Pop-Location

$Built=Join-Path $VceRoot "bin/Linux/Server/VanillaComponentsExpandedServer.dll"
if(-not(Test-Path $Built)){throw "rebuilt VCE DLL missing"}
$ev=[ordered]@{
  pass=$true
  source_repo=$SourceRepo
  source_commit=$SourceCommit
  target_game=$TargetGame
  server_executable_sha256=(Get-FileHash "$ServerRoot/DedicatedServer" -Algorithm SHA256).Hash.ToLowerInvariant()
  rebuilt_dll=$Built
  rebuilt_dll_sha256=(Get-FileHash $Built -Algorithm SHA256).Hash.ToLowerInvariant()
  reference_identity=(Get-Content (Join-Path $Refs "REFERENCE_IDENTITY.json") -Raw | ConvertFrom-Json)
  immutable_rewire="9.0.0->8.0.0"
}
$ev | ConvertTo-Json -Depth 10 | Set-Content -Encoding UTF8 $EvidenceOut
$ev | ConvertTo-Json -Depth 10
