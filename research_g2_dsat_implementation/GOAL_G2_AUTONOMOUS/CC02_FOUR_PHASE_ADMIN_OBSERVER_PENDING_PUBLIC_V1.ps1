#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$image=[IO.File]::ReadAllBytes((Join-Path $root 'CC02_FOUR_PHASE_ADMIN_OBSERVER_V3.dll'))
$sha=[Security.Cryptography.SHA256]::Create()
try{$hash=([BitConverter]::ToString($sha.ComputeHash($image))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
if($hash -cne 'ebe8b9ce78b34c8fec37942bc4deb463b9854dcd3074e52c9e445ff30ca22701'){throw 'Current observer hash'}
$assembly=[Reflection.Assembly]::Load($image)
$kind=$assembly.GetType('CC02FourPhaseAdminObserverV3',$true)
$static=[Reflection.BindingFlags]'Static,NonPublic,Public'
$instance=[Reflection.BindingFlags]'Instance,NonPublic,Public'
function Field($target,[string]$name){$target.GetType().GetField($name,$instance).GetValue($target)}
$result=$kind.GetMethod('RunPublicPendingFixture').Invoke($null,@())
$initial=$result|ConvertTo-Json -Depth 6 -Compress
$owner=$kind.GetField('retained',$static).GetValue($null)
if($null -eq $owner -or $result.State -cne 'UNKNOWN' -or -not $result.Retained -or -not $result.LaunchIssued){throw 'Pending original not retained'}
$original=Field $owner 'Original'
$meter=Field $owner 'Meter'
$collection=Field $owner 'Collection'
$waiting=Field $owner 'Waiting'
$summary=$meter.GetType().GetMethod('Summary',$instance)
$before=[string]$summary.Invoke($meter,@())
$beforeOriginalLive=-not $original.IsClosed
$collectionInitiallyPending=-not $collection.IsCompleted
$waitInitiallyPending=-not $waiting.IsCompleted
[Threading.Thread]::Sleep(6000)
$after=[string]$summary.Invoke($meter,@())
if($before -cne $after){throw 'New counted operation after frozen pending observation'}
if(-not $collection.IsCompleted -or -not $waiting.IsCompleted -or $original.IsClosed){throw 'Late original custody incomplete'}
$wait=$kind.GetMethod('WaitForSingleObject',$static).Invoke($null,[object[]]@($original,[uint32]0))
$timeArgs=[object[]]@($original.DangerousGetHandle(),[long]0,[long]0,[long]0,[long]0)
$times=$kind.GetMethod('GetProcessTimes',$static).Invoke($null,$timeArgs)
$exitArgs=[object[]]@($original,[uint32]0)
$exited=$kind.GetMethod('GetExitCodeProcess',$static).Invoke($null,$exitArgs)
if($wait -ne 0 -or -not $times -or -not $exited -or [string]$timeArgs[1] -cne $result.ChildCreated -or
    [long]$timeArgs[2] -le [long]$timeArgs[1] -or $exitArgs[1] -ne 0){throw 'Independent late terminal'}
$child=Field $owner 'Child'
$outEof=$child.StandardOutput.BaseStream.ReadByte() -eq -1
$errEof=$child.StandardError.BaseStream.ReadByte() -eq -1
if(-not $outEof -or -not $errEof){throw 'Independent late physical EOF'}
$child.StandardOutput.BaseStream.Dispose()
$child.StandardError.BaseStream.Dispose()
$child.Dispose()
$preserved=$kind.GetProperty('LastResult').GetValue($null,$null)
if($preserved.State -cne 'UNKNOWN' -or $preserved.OriginalsReleased -or -not $original.IsClosed){throw 'Original UNKNOWN was promoted'}
$record=[ordered]@{
    schema='cc02-admin-observer-real-pending-custody-public-v1'
    recordedAt=[DateTimeOffset]::Now.ToString('o')
    candidateSha256=$hash
    actualRuntime=[Environment]::Version.ToString()
    injectedPublicClockSeconds=@(1,3)
    formalClockUnchangedSeconds=@(120,150)
    childSleepMilliseconds=4500
    originalObservation=($initial|ConvertFrom-Json)
    originalHandleRetained=$beforeOriginalLive
    streamsInitiallyPending=$collectionInitiallyPending
    originalWaitInitiallyPending=$waitInitiallyPending
    countedPrefixBefore=$before
    countedPrefixAfterSixSeconds=$after
    postFreezeNewOperations=0
    actualLateExit=0
    actualLateExited=[string]$timeArgs[2]
    latePhysicalStdoutEof=$outEof
    latePhysicalStderrEof=$errEof
    lateSuccessDidNotPromoteUnknown=$true
    publicFixtureCleanupAfterOriginalTerminal=$true
    separateFixtureAcceptanceCalls=8
    formalMainInvocations=0
    formalFourPhaseStarts=0
    remainingFormalFourPhaseRuns=1
    credentialReads=0
    protectedWrites=0
}
$file=[IO.FileStream]::new((Join-Path $root 'CC02_FOUR_PHASE_ADMIN_OBSERVER_PENDING_PUBLIC_ACTUAL_V1.json'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$bytes=[Text.UTF8Encoding]::new($false,$true).GetBytes(($record|ConvertTo-Json -Depth 9 -Compress)+[char]10);$file.Write($bytes,0,$bytes.Length);$file.Flush($true)}finally{$file.Dispose()}
$record|ConvertTo-Json -Depth 9 -Compress
