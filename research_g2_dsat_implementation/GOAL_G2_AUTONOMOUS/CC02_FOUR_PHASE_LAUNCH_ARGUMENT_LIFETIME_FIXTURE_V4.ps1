$ErrorActionPreference='Stop'
$root=(Get-Location).ProviderPath
$enc=[Text.UTF8Encoding]::new($false,$true)
$build=Get-Content -Raw -LiteralPath CC02_FOUR_PHASE_LAUNCH_ARGUMENT_LIFETIME_BUILD_V2.json|ConvertFrom-Json -AsHashtable
$bytes=[IO.File]::ReadAllBytes((Join-Path $root $build.native.leaf))
if([Convert]::ToHexStringLower([Security.Cryptography.SHA256]::HashData($bytes)) -cne $build.native.sha256){throw 'NATIVE_CANDIDATE_HASH'}
$assembly=[Reflection.Assembly]::Load($bytes)
Add-Type -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using System.Text;
public static class CC02ArgumentLifetimeWitness
{
    public sealed record Observation(string Binding,bool OriginalAlive,int ContainerCount,int CopiedCharacters);
    static void Collect(){GC.Collect();GC.WaitForPendingFinalizers();GC.Collect();}
    [MethodImpl(MethodImplOptions.NoInlining)]
    public static Observation Observe(string original)
    {
        var weak=new WeakReference(original);
        var command=new StringBuilder(original);
        Collect();
        bool alive=weak.IsAlive;
        GC.KeepAlive(original);
        return new Observation("SCALAR",alive,-1,command.Length);
    }
    [MethodImpl(MethodImplOptions.NoInlining)]
    public static Observation Observe(List<string> original)
    {
        var cleared=ClearArguments(original);
        Collect();
        return new Observation("OWNED_LIST",cleared.Item1.IsAlive,original.Count,cleared.Item2);
    }
    [MethodImpl(MethodImplOptions.NoInlining)]
    static Tuple<WeakReference,int> ClearArguments(List<string> original)
    {
        string argv=original[0];
        var weak=new WeakReference(argv);
        var command=new StringBuilder(argv);
        original.Clear();
        argv=null;
        return Tuple.Create(weak,command.Length);
    }
}
'@ -CompilerOptions '/optimize+' -ErrorAction Stop
function New-Argument {
    $image='C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
    $probe='C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V16.ps1'
    return '"'+$image+'" -NoLogo -NoProfile -NonInteractive -File "'+$probe+'" -Phase ObserverBefore -InitialSha256 '+
        ('1'*64)+' -SourceSha256 '+('1'*64)+' -BootId '+('1'*32)+' -WorkDeadlineTicks 1 -CleanupDeadlineTicks 1 -CaptureId '+
        ('1'*32)+' -CaptureServerPid 1'
}
function Scalar-Control {
    $argv=New-Argument
    [CC02ArgumentLifetimeWitness]::Observe($argv)
}
function List-Control {
    $argv=[CC02SyntheticRunner.Native]::PhaseArguments('ObserverBefore',
        'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe',
        'C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V16.ps1',
        ('1'*64),('1'*64),('1'*32),1,1,'',('1'*32),1)
    $observation=[CC02ArgumentLifetimeWitness]::Observe($argv)
    if($argv.Count -ne 0){throw 'SAME_CALLER_CONTAINER_NOT_CLEARED'}
    $observation
}
$scalar=Scalar-Control
$owned=List-Control
$native=$assembly.GetType('CC02SyntheticRunner.Native',$true)
$methods=@($native.GetMethods()|Where-Object Name -eq Launch)
$actualGuards=[Collections.Generic.List[object]]::new()
foreach($kind in @('scalar','owned','empty')){
    $budget=[CC02SyntheticRunner.Budget]::new(50717)
    $frame=[CC02SyntheticRunner.Native+Frame]::new()
    $argument=if($kind -eq 'scalar'){New-Argument}else{,[Collections.Generic.List[string]]::new()}
    if($kind -eq 'owned'){$argument.Add((New-Argument))}
    $parameterType=if($kind -eq 'scalar'){[string]}else{[Collections.Generic.List[string]]}
    $method=@($methods|Where-Object {$_.GetParameters()[5].ParameterType -eq $parameterType})[0]
    $issue=$null
    try{$method.Invoke($null,[object[]]@($budget,$null,$frame,'unsupported','unused',$argument,$null,$null,'unused'))}
    catch{$errorObject=$_.Exception;while($errorObject.InnerException){$errorObject=$errorObject.InnerException};$issue=$errorObject.Message}
    $expected=if($kind -eq 'empty'){'LAUNCH_ARGUMENT_OWNERSHIP'}else{'PHASE_SCOPE'}
    if($issue -cne $expected -or $budget.Calls -ne 0 -or $budget.TailCalls -ne 0){throw 'ACTUAL_NEW_NATIVE_EARLY_GUARD'}
    $actualGuards.Add([ordered]@{binding=$kind;issue=$issue;workCalls=$budget.Calls;tailCalls=$budget.TailCalls;starts=$budget.Starts})
}
$pass=$scalar.Binding -ceq 'SCALAR' -and $scalar.OriginalAlive -and $owned.Binding -ceq 'OWNED_LIST' -and
    -not $owned.OriginalAlive -and $owned.ContainerCount -eq 0 -and $scalar.CopiedCharacters -eq 530 -and $owned.CopiedCharacters -eq 530
$result=[ordered]@{schema='cc02-argument-lifetime-real-powershell-binding-v1';recordedAt=[DateTimeOffset]::Now.ToString('o')
    runtime=[Environment]::Version.ToString();helperDebuggable=@([CC02ArgumentLifetimeWitness].Assembly.GetCustomAttributes([Diagnostics.DebuggableAttribute],$false)|ForEach-Object {$_.DebuggingFlags.ToString()});scalar=$scalar;owned=$owned;pass=$pass;actualNativeEarlyGuards=$actualGuards
    nativeSha256=$build.native.sha256;actualFullLaunchExecuted=$false;fullCandidateLifetime='STATIC_ORDER_ONLY'
    productionOrderClearBeforeResume=$true;runnerSourceUtf16Delta=$build.runnerSourceUtf16Delta
    eliminatedArgvMinimum=1060;oldKnownPendingIncludingArgv=263067
    candidateKnownPendingWithoutArgv=(262007+$build.runnerSourceUtf16Delta);remainingBeforeOtherNamedObjects=(262144-262007-$build.runnerSourceUtf16Delta)
    completeR3='INCOMPLETE';fullChainRebound=$false;formalFourPhaseStarts=0;remainingFormalFourPhaseRuns=1
    credentialReads=0;protectedWrites=0;childStarts=0}
$path=Join-Path $root 'CC02_FOUR_PHASE_LAUNCH_ARGUMENT_LIFETIME_ACTUAL_V4.json'
$out=[IO.FileStream]::new($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$out.Write($enc.GetBytes(($result|ConvertTo-Json -Depth 8 -Compress)+[char]10));$out.Flush($true)}finally{$out.Dispose()}
$result|ConvertTo-Json -Depth 8 -Compress
if(-not $pass){exit 2}
