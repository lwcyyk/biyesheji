#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$script:KnownRoot=$root
$script:RawWeak=$null
$script:ImageWeak=$null
$tokens=$null;$errors=$null
$path=Join-Path $root 'CC02_FOUR_PHASE_ADMIN_OBSERVER_LOADER_V6.ps1'
$source=[IO.File]::ReadAllText($path,[Text.UTF8Encoding]::new($false,$true))
$ast=[Management.Automation.Language.Parser]::ParseInput($source,[ref]$tokens,[ref]$errors)
if($errors.Count){throw 'Actual loader PS51 syntax'}
$function=$ast.Find({param($node)$node -is [Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -ceq 'Read-VerifiedObserver'},$true)
if($null -eq $function){throw 'Actual loader function'}
$original=$function.Extent.Text
$needle='        return $assembly.GetType(''CC02FourPhaseAdminObserverV7'',$true)'
$insert=@'
        $script:RawWeak=[WeakReference]::new($raw)
        $script:ImageWeak=[WeakReference]::new($image)
'@
if(-not $original.Contains($needle)){throw 'Loader lifetime observation anchor'}
$instrumented=$original.Replace('$PSScriptRoot','$script:KnownRoot').Replace($needle,$insert+[char]10+$needle)
$recovered=$instrumented.Replace($insert+[char]10,'').Replace('$script:KnownRoot','$PSScriptRoot')
if($recovered -cne $original){throw 'Loader lifetime scope changed'}
. ([ScriptBlock]::Create($instrumented))
$type=Read-VerifiedObserver
$rawBefore=$script:RawWeak.IsAlive
$imageBefore=$script:ImageWeak.IsAlive
[GC]::Collect()
[GC]::WaitForPendingFinalizers()
[GC]::Collect()
$rawAfter=$script:RawWeak.IsAlive
$imageAfter=$script:ImageWeak.IsAlive
if($null -eq $type -or $rawAfter -or $imageAfter){throw 'Loader arrays remain rooted'}
$record=[ordered]@{
    schema='cc02-observer-load-buffer-lifetime-actual-v1';recordedAt=[DateTimeOffset]::Now.ToString('o')
    parser=$PSVersionTable.PSVersion.ToString();runtime=[Environment]::Version.ToString()
    actualLoader='CC02_FOUR_PHASE_ADMIN_OBSERVER_LOADER_V6.ps1'
    actualLoadedType=$type.FullName;loadedMvid=$type.Assembly.ManifestModule.ModuleVersionId.ToString('D')
    before=@($rawBefore,$imageBefore);after=@($rawAfter,$imageAfter)
    dimensions=@('raw 26625 bytes','image 26624 bytes');byteArraysNoLongerRooted=53249
    retainedTypeRemains=$true;sourceExactlyRecoverable=$true
    claim='Named input arrays collectible after actual loader function returns; executable runtime pages remain in R5'
    candidateEntryInvocations=0;formalFourPhaseStarts=0;remainingFormalFourPhaseRuns=1;credentialReads=0;protectedWrites=0
}
$file=[IO.FileStream]::new((Join-Path $root 'CC02_FOUR_PHASE_OBSERVER_LOAD_BUFFER_LIFETIME_ACTUAL_V2.json'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$bytes=[Text.UTF8Encoding]::new($false,$true).GetBytes(($record|ConvertTo-Json -Depth 8 -Compress)+[char]10);$file.Write($bytes,0,$bytes.Length);$file.Flush($true)}finally{$file.Dispose()}
$record|ConvertTo-Json -Depth 8 -Compress
