$ErrorActionPreference='Stop'
$workspace=(Get-Location).ProviderPath
$utf8=[Text.UTF8Encoding]::new($false,$true)
function Check([bool]$condition,[string]$label){if(-not $condition){throw $label}}
function Digest([byte[]]$value){[Convert]::ToHexStringLower([Security.Cryptography.SHA256]::HashData($value))}
function Write-New([string]$leaf,[byte[]]$value){
    $output=[IO.FileStream]::new((Join-Path $workspace $leaf),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$output.Write($value);$output.Flush($true)}finally{$output.Dispose()}
}
$binding=Get-Content -Raw -LiteralPath CC02_FOUR_PHASE_ALIGNED_HOST_SOURCE_BINDING_V1.json|ConvertFrom-Json -AsHashtable
$runnerRaw=[IO.File]::ReadAllBytes((Join-Path $workspace $binding.source))
$nativeRaw=[IO.File]::ReadAllBytes((Join-Path $workspace $binding.native.leaf))
Check ((Digest $runnerRaw) -ceq $binding.sha256 -and (Digest $nativeRaw) -ceq $binding.native.sha256) 'FROZEN_SOURCE'
$assembly=[Reflection.Assembly]::Load($nativeRaw)
Check ($assembly.GetType('CC02SyntheticRunner.Native',$false,$false) -eq ('CC02SyntheticRunner.Native' -as [type])) 'NATIVE_TYPE'
$tokens=$null
$errors=$null
$tree=[Management.Automation.Language.Parser]::ParseInput($utf8.GetString($runnerRaw),[ref]$tokens,[ref]$errors)
Check ($errors.Count -eq 0) 'RUNNER_AST'
$main=@($tree.EndBlock.Statements|Where-Object {$_ -is [Management.Automation.Language.TryStatementAst]})
Check ($main.Count -eq 1 -and $null -ne $main[0].Finally) 'UNIQUE_ORIGINAL_FINALLY'
$finallyText=$main[0].Finally.Extent.Text
$finallyBody=[ScriptBlock]::Create($finallyText.Substring(1,$finallyText.Length-2))
foreach($name in @('JsonBytes','Journal','Require','Small-Issue')){
    $matches=@($tree.EndBlock.Statements|Where-Object {$_ -is [Management.Automation.Language.FunctionDefinitionAst] -and $_.Name -ceq $name})
    Check ($matches.Count -eq 1) ('SOURCE_FUNCTION_'+$name)
    . ([ScriptBlock]::Create($matches[0].Extent.Text))
}
Add-Type -TypeDefinition @'
using System;
using System.IO;
public sealed class CC02R7PartialFile : FileStream
{
    readonly int failWrite,partialBytes;
    readonly bool failFlush;
    bool flushFaulted;
    public bool Armed;
    public int PhysicalWriteCalls,FlushCalls;
    public long Written;
    public CC02R7PartialFile(string path,int failWrite,int partialBytes,bool failFlush)
        : base(path,FileMode.CreateNew,FileAccess.ReadWrite,FileShare.Read,1,FileOptions.WriteThrough)
    { this.failWrite=failWrite;this.partialBytes=partialBytes;this.failFlush=failFlush; }
    public void Seed(int width){base.SetLength(width);base.Position=width;}
    public static bool PrefixIsZero(string path,int width)
    {
        using var input=new FileStream(path,FileMode.Open,FileAccess.Read,FileShare.Read,1);
        var block=new byte[4096];
        for(int remaining=width;remaining>0;){
            int count=Math.Min(remaining,block.Length);
            if(input.Read(block,0,count)!=count||block.AsSpan(0,count).IndexOfAnyExcept((byte)0)>=0)return false;
            remaining-=count;
        }
        return true;
    }
    public override void Write(byte[] bytes,int offset,int count)
    {
        PhysicalWriteCalls++;
        int actual=PhysicalWriteCalls==failWrite?Math.Min(count,partialBytes):count;
        if(actual>0){base.Write(bytes,offset,actual);Written+=actual;}
        if(PhysicalWriteCalls==failWrite)throw new IOException("SYNTHETIC_PARTIAL_WRITE");
    }
    public override void Write(ReadOnlySpan<byte> bytes)
    {
        PhysicalWriteCalls++;
        int actual=PhysicalWriteCalls==failWrite?Math.Min(bytes.Length,partialBytes):bytes.Length;
        if(actual>0){var exact=bytes.Slice(0,actual).ToArray();base.Write(exact,0,exact.Length);Written+=actual;}
        if(PhysicalWriteCalls==failWrite)throw new IOException("SYNTHETIC_PARTIAL_WRITE");
    }
    public override void Flush(bool disk)
    {
        if(Armed)FlushCalls++;
        if(Armed&&failFlush&&!flushFaulted){flushFaulted=true;throw new IOException("SYNTHETIC_FLUSH_UNKNOWN");}
        base.Flush(disk);
    }
}
'@ -ErrorAction Stop
$flags=[Reflection.BindingFlags]'Instance,NonPublic,Public'
function Capture-Frame([bool]$withError,[bool]$terminal){
    $value=[CC02SyntheticRunner.Native+Frame]::new()
    $value.Begin()
    $frameType=$value.GetType()
    $outState=$frameType.GetField('stdout',$flags).GetValue($value)
    $errState=$frameType.GetField('stderr',$flags).GetValue($value)
    $outState.Count=if($withError){8192}else{5479}
    $errState.Count=if($withError){65536}else{0}
    [void]$frameType.GetMethod('Freeze',$flags).Invoke($value,[object[]]@($terminal))
    return $value
}
function Run-Case([string]$kind,[int]$writeFault,[int]$partial,[bool]$flushFault){
    $script:diagStage='CASE_SEED'
    $id=[Guid]::NewGuid().ToString('N')
    $temporaryRoot=[IO.Path]::GetFullPath([IO.Path]::GetTempPath())
    $path=[IO.Path]::GetFullPath([IO.Path]::Combine($temporaryRoot,'cc02-r7-v20-'+$id+'.tmp'))
    Check ($path.StartsWith($temporaryRoot,[StringComparison]::OrdinalIgnoreCase)) 'OWNED_TEMP_ROOT'
    $seed=131072+8192+3*7664
    $journal=[CC02R7PartialFile]::new($path,$writeFault,$partial,$flushFault)
    $journal.Seed($seed)
    $originalStreamHandle=$journal.SafeFileHandle
    $journal.Armed=$true
    $meter=[CC02SyntheticRunner.Budget]::new(50717)
    $meter.StartWork([Diagnostics.Stopwatch]::GetTimestamp())
    $owned=[Collections.Generic.List[IDisposable]]::new()
    $password=$null
    $verdict='UNKNOWN'
    $issue='SYNTHETIC_PARTIAL_WRITE'
    $script:birthFailure=$null
    $script:pending=JsonBytes ([ordered]@{x=('a'*300)}) 320
    $script:journalBytes=[long]$seed
    $locator=$null
    $script:diagStage='CAPTURE_FRAME'
    $frame=Capture-Frame ($kind -ne 'normal') ($kind -ne 'unknown')
    $errorDuringNormal=$null
    if($kind -eq 'normal'){
        $script:diagStage='NORMAL_RENDER'
        $normalCount=$frame.Render($script:pending,$null)
        Check ($normalCount -le 7664) 'NORMAL_WIRE_BOUND'
        try{[CC02SyntheticRunner.Native]::WriteRecordPrefix($meter,$journal,$frame.Wire,$normalCount)}
        catch{$errorDuringNormal=$_.Exception.GetType().FullName;$meter.AbortWork()}
        Check ($null -ne $errorDuringNormal) 'NORMAL_INJECTED_FAILURE_REQUIRED'
    }else{$meter.AbortWork()}
    $before=$journal.Written
    $script:diagStage='ORIGINAL_FINALLY'
    $script:finallyEntered++
    . $finallyBody
    $script:diagStage='VERIFY_AFTER_FINALLY'
    $total=(Get-Item -LiteralPath $path).Length
    Check ([CC02R7PartialFile]::PrefixIsZero($path,$seed)) 'PREFIX_PRESERVED'
    $journalWidth=$total-131072
    $bound=switch($kind){normal{47040};known{130352};unknown{105584}}
    Check ($total -le 262144 -and $journalWidth -le $bound) 'PHYSICAL_JOURNAL_CAPACITY'
    if($kind -eq 'normal'){Check ($journal.PhysicalWriteCalls -eq 2) 'ONE_NORMAL_AND_ONE_SMALL_FINAL'}
    elseif($kind -eq 'known'){Check ($journal.PhysicalWriteCalls -eq 1) 'ONE_LARGE_FINAL_ONLY'}
    else{Check ($journal.PhysicalWriteCalls -le 3) 'ONE_RAW_RECORD_WITH_THREE_SEGMENTS'}
    Check ($verdict -ceq 'UNKNOWN') 'NO_SUCCESS_PROMOTION'
    $row=[ordered]@{case=$id;kind=$kind;faultWrite=$writeFault;partialBeforeError=$partial;flushFault=$flushFault
        finalVerdict=$verdict;finalIssue=$issue;physicalWrites=$journal.PhysicalWriteCalls;flushCalls=$journal.FlushCalls
        normalWrittenBeforeFinally=$before;totalAdded=$journal.Written;physicalLength=$total;actualJournalBytes=$journalWidth
        bound=$bound;prefixPreserved=$true;tailCalls=$meter.TailCalls;tailWriteRequests=$meter.TailWrites
        normalCalls=$meter.Calls;closeConfirmed=$originalStreamHandle.IsClosed;replayObserved=$false;cleanup='PENDING'}
    Check ($row.closeConfirmed) 'FINAL_STREAM_CLOSED'
    Remove-Item -LiteralPath $path -ErrorAction Stop
    Check (-not (Test-Path -LiteralPath $path)) 'OWNED_TEMP_CLEANUP'
    $row.cleanup='REMOVED_OWNED_FILE'
    return $row
}
$cases=[Collections.Generic.List[object]]::new()
$failure=$null
$script:finallyEntered=0
try{
    foreach($n in @(1,2,3)){$cases.Add((Run-Case unknown $n 1 $false))}
    $cases.Add((Run-Case unknown 0 0 $true))
    $cases.Add((Run-Case unknown 0 0 $false))
}catch{$failure=[ordered]@{stage=$script:diagStage;message=$_.ToString();type=$_.Exception.GetType().FullName;stack=$_.ScriptStackTrace}}
$prior=Get-Content -Raw -LiteralPath CC02_FOUR_PHASE_V20_R7_FAULT_ACTUAL_V3.json|ConvertFrom-Json -AsHashtable
Check ($prior.rows.Count -eq 4 -and $prior.originalFinallySha256 -ceq (Digest ($utf8.GetBytes($finallyText)))) 'PRIOR_FOUR_PRODUCTION_BLOCKS'
$priorFour=Get-Content -Raw -LiteralPath CC02_FOUR_PHASE_V20_R7_FAULT_ACTUAL_V4.json|ConvertFrom-Json -AsHashtable
Check ($priorFour.rows.Count -eq 7 -and $priorFour.originalFinallySha256 -ceq $prior.originalFinallySha256) 'PRIOR_SEVEN_PRODUCTION_BLOCKS'
$reused=@($prior.rows)+@($priorFour.rows)
$result=[ordered]@{schema='cc02-v20-r7-source-finally-fault-v1';recordedAt=[DateTimeOffset]::Now.ToString('o')
    runtime=[Environment]::Version.ToString();runnerSha256=$binding.sha256;nativeSha256=$binding.native.sha256
    originalFinallySha256=Digest ($utf8.GetBytes($finallyText));sourceFinallyExecuted=($script:finallyEntered -gt 0);finallyEntered=$script:finallyEntered;sourceMainExecuted=$false
    pass=($null -eq $failure -and $cases.Count -eq 5);completedCases=$cases.Count;reusedCases=$reused;totalAcceptedCases=($reused.Count+$cases.Count);failure=$failure;rows=$cases
    narrowAppendAuthorizationReused='EXISTING_SEPARATE_WITNESS';faultStreamIsOwnedPublicFixture=$true
    formalFourPhaseStarts=0;remainingFormalFourPhaseRuns=1;credentialReads=0;protectedWrites=0;childStarts=0}
Write-New 'CC02_FOUR_PHASE_V20_R7_FAULT_ACTUAL_V5.json' ($utf8.GetBytes(($result|ConvertTo-Json -Depth 10 -Compress)+[char]10))
$result|ConvertTo-Json -Depth 10 -Compress
if(-not $result.pass){exit 2}
