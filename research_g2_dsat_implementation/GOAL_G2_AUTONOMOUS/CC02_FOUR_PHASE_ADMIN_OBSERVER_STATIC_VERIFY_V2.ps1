#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$tokens=$null;$errors=$null
$null=[Management.Automation.Language.Parser]::ParseFile((Join-Path $root 'CC02_FOUR_PHASE_ADMIN_OBSERVER_LOADER_V1.ps1'),[ref]$tokens,[ref]$errors)
if($errors.Count -ne 0){throw 'Observer loader syntax'}
$prior=Get-Content -LiteralPath (Join-Path $root 'CC02_FOUR_PHASE_ADMIN_OBSERVER_PUBLIC_ACTUAL_V3.json') -Raw -Encoding UTF8|ConvertFrom-Json
$raw=[IO.File]::ReadAllBytes($prior.result.Receipt)
if($raw.Length -lt 256+1024+32+40 -or $raw.Length -gt 9544){throw 'Observer receipt width'}
$sha=[Security.Cryptography.SHA256]::Create()
function Hash-Part([byte[]]$body,[int]$at,[int]$count){return ,$sha.ComputeHash($body,$at,$count)}
function Same-Part([byte[]]$body,[int]$at,[byte[]]$wanted){for($i=0;$i -lt $wanted.Length;$i++){if($body[$at+$i] -ne $wanted[$i]){return $false}};return $true}
try{
    if(-not (Same-Part $raw 224 (Hash-Part $raw 0 224))){throw 'Observer arm digest'}
    $metadata=[Text.UTF8Encoding]::new($false,$true).GetString($raw,256,1024).TrimEnd([char]0)|ConvertFrom-Json
    $recordBytes=1024+[int]$metadata.out+[int]$metadata.err+32
    if($raw.Length -ne 256+$recordBytes+40){throw 'Observer trailing evidence'}
    $digest=Hash-Part $raw 256 ($recordBytes-32)
    if(-not (Same-Part $raw (256+$recordBytes-32) $digest)){throw 'Observer final digest'}
    if([Text.Encoding]::ASCII.GetString($raw,256+$recordBytes,8) -cne 'CC02PC01' -or
        -not (Same-Part $raw (256+$recordBytes+8) $digest)){throw 'Observer independent commit marker'}
    if($metadata.beforeSeal.tc+6 -ne $prior.result.TailCalls){throw 'Observer final accounting'}
}finally{$sha.Dispose()}
# Opening with write access verifies that the creator's deny-write sharing has ended.
# This audit performs no content write and uses the public fixture object only.
$released=[IO.FileStream]::new($prior.result.Receipt,[IO.FileMode]::Open,[IO.FileAccess]::Write,[IO.FileShare]::Read,1)
$released.Dispose()
$r=[ordered]@{
    schema='cc02-admin-observer-static-and-public-file-acceptance-v1';recordedAt=[DateTimeOffset]::Now.ToString('o')
    parser=$PSVersionTable.PSVersion.ToString();loaderSyntaxErrors=$errors.Count
    rawFixtureFile=$prior.result.Receipt;rawFileBytes=$raw.Length
    armDigestValid=$true;rawRecordDigestValid=$true;commitAfterReadbackValid=$true;fileDenyWriteOwnerReleased=$true
    finalSixSealCallsReconcile=$true;publicFixtureOnly=$true
    classWorkCap=22;loaderWorkCap=3;parentWorkCap=25;parentTailCap=17
    parentWorkLaneCap=2;parentTailLaneCap=2;classWorkReadCap=200000;classTailReadCap=23000
    parentMaxWorkWrites=256;parentMaxTailWrites=9288;parentMaxFileBytes=9544
    conditionalGlobalWork=(892+2+6+3+25);globalWorkCap=928
    conditionalGlobalTail=(125+2+17);globalTailCap=144
    baseline892FullCertificate='INCOMPLETE';completeGlobalAdmission='INCOMPLETE'
    formalFourPhaseStarts=0;remainingFormalFourPhaseRuns=1;credentialReads=0;protectedWrites=0
}
$f=[IO.FileStream]::new((Join-Path $root 'CC02_FOUR_PHASE_ADMIN_OBSERVER_STATIC_ACCEPTANCE_V1.json'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$b=[Text.UTF8Encoding]::new($false,$true).GetBytes(($r|ConvertTo-Json -Depth 7 -Compress)+[char]10);$f.Write($b,0,$b.Length);$f.Flush($true)}finally{$f.Dispose()}
$r|ConvertTo-Json -Depth 7 -Compress
