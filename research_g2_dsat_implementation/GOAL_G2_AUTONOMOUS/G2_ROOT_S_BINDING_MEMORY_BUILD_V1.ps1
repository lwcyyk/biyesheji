#requires -Version 5.1
[CmdletBinding()]
param([switch]$Execute,[string]$ExpectedSourceSha256,[ValidateRange(1,99)][int]$Iteration=1)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$project='D:\毕业设计\auth-lifecycle'
$research='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$source=Join-Path $research 'G2_ROOT_S_BINDING_MEMORY_FIXTURE_V1.c'
$build=Join-Path $research ('G2_ROOT_S_BINDING_MEMORY_BUILD_V1\compile'+$Iteration.ToString('00'))
$vc='C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207'
$sdk='C:\Program Files (x86)\Windows Kits\10'
$compiler=Join-Path $vc 'bin\Hostx64\x64\cl.exe'
$target=Join-Path $build 'g2_native_outer_entry.exe'
$arguments=@('/nologo','/TC','/std:c11','/O2','/W4','/WX','/MT','/utf-8','/guard:cf','/showIncludes',
 ('/I'+(Join-Path $project 'native')),('/I'+(Join-Path $vc 'include')),('/I'+(Join-Path $sdk 'Include\10.0.26100.0\ucrt')),
 ('/I'+(Join-Path $sdk 'Include\10.0.26100.0\shared')),('/I'+(Join-Path $sdk 'Include\10.0.26100.0\um')),
 ('/Fo'+(Join-Path $build 'g2_native_supervisor.obj')),$source,
 '/link','/NOLOGO','/MACHINE:X64','/INCREMENTAL:NO','/DYNAMICBASE','/HIGHENTROPYVA','/NXCOMPAT','/GUARD:CF','/CETCOMPAT',
 '/SUBSYSTEM:CONSOLE','/STACK:1048576,65536',('/OUT:'+$target),
 ('/LIBPATH:'+(Join-Path $vc 'lib\x64')),('/LIBPATH:'+(Join-Path $sdk 'Lib\10.0.26100.0\um\x64')),
 ('/LIBPATH:'+(Join-Path $sdk 'Lib\10.0.26100.0\ucrt\x64')),'kernel32.lib','advapi32.lib','bcrypt.lib','ntdll.lib')
if(-not $Execute){[pscustomobject]@{State='BUILD_PLAN_ONLY';Compiler=$compiler;Arguments=$arguments;Target=$target};return}
if($ExpectedSourceSha256 -cnotmatch '^[0-9a-f]{64}$'){throw 'EXPECTED_SOURCE_SHA_REQUIRED'}
if([IO.Directory]::Exists($build) -or [IO.File]::Exists($build)){throw 'BUILD_ITERATION_ALREADY_EXISTS'}
$pin=[IO.FileStream]::new($source,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
$includePath=Join-Path $project 'native\g2_native_supervisor_v9.c'
$includePin=[IO.FileStream]::new($includePath,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
$includeHash=[Security.Cryptography.SHA256]::Create()
try {$included=([BitConverter]::ToString($includeHash.ComputeHash($includePin))).Replace('-','').ToLowerInvariant()} finally {$includeHash.Dispose()}
if($included -cne 'a45e2e02389a965275c0df47102ad12b8faec908435b66fdf4d2bfbe9bbb1d40'){throw 'INCLUDED_S8_SOURCE_CHANGED'}
try{
 $sha=[Security.Cryptography.SHA256]::Create()
 try{$actual=([BitConverter]::ToString($sha.ComputeHash($pin))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
 if($actual -cne $ExpectedSourceSha256){throw 'BUILD_SOURCE_CHANGED'}
 $null=[IO.Directory]::CreateDirectory($build)
 [IO.File]::Copy($source,(Join-Path $build 'source.c'),$false)
 Push-Location -LiteralPath $build
 try{
  & $compiler @arguments 1> (Join-Path $build 'compiler.stdout.txt') 2> (Join-Path $build 'compiler.stderr.txt')
  $code=$LASTEXITCODE
  [pscustomobject]@{State=if($code -eq 0){'BUILT_PENDING_QUALIFICATION'}else{'BUILD_FAILED'};Exit=$code;Target=$target;SourceSha256=$actual;Loaded=$false}
  if($code -ne 0){throw ('COMPILER_EXIT_'+$code)}
 }finally{Pop-Location}
}finally{$includePin.Dispose();$pin.Dispose()}
