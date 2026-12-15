#requires -Version 5.1
[CmdletBinding()]
param(
    [switch]$Execute,
    [string]$ExpectedSourceSha256
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$project='D:\毕业设计\auth-lifecycle'
$research='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$source=Join-Path $research 'R56_DIRECT_BOUNDED_DIRECTORY_CANDIDATE_V1\g2_platform_abi.c'
$build=Join-Path $research 'R56_DIRECT_BOUNDED_DIRECTORY_CANDIDATE_V1\build'
$vc='C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207'
$sdk='C:\Program Files (x86)\Windows Kits\10'
$pythonRoot='C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python'
$compiler=Join-Path $vc 'bin\Hostx64\x64\cl.exe'
$target=Join-Path $build 'g2_platform_abi.cp312-win_amd64.pyd'
$arguments=@('/nologo','/LD','/TC','/std:c11','/O2','/W4','/WX','/MD','/showIncludes',
    ('/I'+(Join-Path $vc 'include')),
    ('/I'+(Join-Path $sdk 'Include\10.0.26100.0\ucrt')),
    ('/I'+(Join-Path $sdk 'Include\10.0.26100.0\shared')),
    ('/I'+(Join-Path $sdk 'Include\10.0.26100.0\um')),
    ('/I'+(Join-Path $pythonRoot 'include')),
    ('/Fo'+(Join-Path $build 'g2_platform_abi.obj')),$source,
    '/link','/NOLOGO','/MACHINE:X64','/INCREMENTAL:NO','/DYNAMICBASE','/NXCOMPAT',
    ('/OUT:'+$target),('/IMPLIB:'+(Join-Path $build 'g2_platform_abi.lib')),
    ('/LIBPATH:'+(Join-Path $vc 'lib\x64')),
    ('/LIBPATH:'+(Join-Path $sdk 'Lib\10.0.26100.0\um\x64')),
    ('/LIBPATH:'+(Join-Path $sdk 'Lib\10.0.26100.0\ucrt\x64')),
    ('/LIBPATH:'+(Join-Path $pythonRoot 'libs')),'kernel32.lib','advapi32.lib','ntdll.lib','python312.lib')
if(-not $Execute){
    [pscustomobject]@{State='BUILD_PLAN_ONLY';Compiler=$compiler;Arguments=$arguments;
        BuildRoot=$build;Target=$target;FirstLoad='NOT_AUTHORIZED_BY_THIS_RECIPE'}
    return
}
# This switch executes a source-bound build only. Loading the result and target
# Job/regression execution remain governed by their concrete evidence packages.
if($ExpectedSourceSha256 -cnotmatch '^[0-9a-f]{64}$'){throw 'EXPECTED_SOURCE_SHA_REQUIRED'}
if([IO.Directory]::Exists($build) -or [IO.File]::Exists($build)){throw 'BUILD_ROOT_ALREADY_EXISTS'}
foreach($inputFile in @($compiler,$source,(Join-Path $pythonRoot 'include\Python.h'),
    (Join-Path $pythonRoot 'libs\python312.lib'))){
    if(-not [IO.File]::Exists($inputFile)){throw ('BUILD_INPUT_MISSING: '+$inputFile)}
}
$pin=[IO.FileStream]::new($source,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
try{
    $sha=[Security.Cryptography.SHA256]::Create()
    try{$actual=([BitConverter]::ToString($sha.ComputeHash($pin))).Replace('-','').ToLowerInvariant()}
    finally{$sha.Dispose()}
    if($actual -cne $ExpectedSourceSha256){throw 'BUILD_SOURCE_CHANGED'}
    $null=[IO.Directory]::CreateDirectory($build)
    Push-Location -LiteralPath $build
    try{
        # Local compiler invocation; outputs and failed logs are retained in the
        # unique build namespace. No installation or binary import occurs.
        & $compiler @arguments 1> (Join-Path $build 'compiler.stdout.txt') 2> (Join-Path $build 'compiler.stderr.txt')
        $code=$LASTEXITCODE
        [pscustomobject]@{State=if($code -eq 0){'BUILT_PENDING_QUALIFICATION'}else{'BUILD_FAILED'};
            Exit=$code;Target=$target;SourceSha256=$actual;Loaded=$false}
        if($code -ne 0){throw ('COMPILER_EXIT_'+$code)}
    }finally{Pop-Location}
}finally{$pin.Dispose()}
