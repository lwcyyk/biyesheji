#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$image=[IO.File]::ReadAllBytes((Join-Path $root 'CC02_FOUR_PHASE_ADMIN_OBSERVER_V3.dll'))
$sha=[Security.Cryptography.SHA256]::Create()
try{$hash=([BitConverter]::ToString($sha.ComputeHash($image))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
if($image.Length -ne 25600 -or $hash -cne 'ebe8b9ce78b34c8fec37942bc4deb463b9854dcd3074e52c9e445ff30ca22701'){throw 'Observer source changed'}
$assembly=[Reflection.Assembly]::Load($image)
$kind=$assembly.GetType('CC02FourPhaseAdminObserverV3',$true)
$result=$kind.GetMethod('RunPublicFixture').Invoke($null,@())
$accepted=$result.State -ceq 'TERMINAL_ZERO_COMPLETE_STREAMS' -and $result.OriginalTerminal -and
    $result.Exit -eq 0 -and $result.StdoutEof -and $result.StderrEof -and $result.OriginalsReleased -and
    $result.ReceiptReadback -and $result.CommitWriteReturned -and $result.ReceiptCloseReturned -and -not $result.Retained -and $result.PublicFixture -and
    $result.WorkCalls -le 22 -and $result.TailCalls -le 17
$record=[ordered]@{
    schema='cc02-admin-observer-framework-public-fixture-v1'
    recordedAt=[DateTimeOffset]::Now.ToString('o')
    runtime=[Environment]::Version.ToString()
    powershell=$PSVersionTable.PSVersion.ToString()
    loadedOriginalSha256=$hash
    loadedMvid=$assembly.ManifestModule.ModuleVersionId.ToString('D')
    result=$result
    accepted=$accepted
    productionRunApprovedCalled=$false
    productionMainInvoked=$false
    formalFourPhaseStarts=0
    remainingFormalFourPhaseRuns=1
    credentialReads=0
    protectedWrites=0
    publicChild='CC02_FOUR_PHASE_ADMIN_OBSERVER_PUBLIC_CHILD_V1.exe'
}
$raw=[Text.UTF8Encoding]::new($false,$true).GetBytes(($record|ConvertTo-Json -Depth 8 -Compress)+[char]10)
$file=[IO.FileStream]::new((Join-Path $root 'CC02_FOUR_PHASE_ADMIN_OBSERVER_PUBLIC_ACTUAL_V4.json'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$file.Write($raw,0,$raw.Length);$file.Flush($true)}finally{$file.Dispose()}
$record|ConvertTo-Json -Depth 8 -Compress
if(-not $accepted){exit 2}
