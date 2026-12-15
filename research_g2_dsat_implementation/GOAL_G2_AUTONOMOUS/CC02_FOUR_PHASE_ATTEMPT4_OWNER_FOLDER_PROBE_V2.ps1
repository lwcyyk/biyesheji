#requires -Version 7.6
[CmdletBinding()]
param()
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$enc = [Text.UTF8Encoding]::new($false,$true)
function LocalPath([string]$leaf) { [IO.Path]::Combine($root,$leaf) }
function Json([string]$leaf) { [IO.File]::ReadAllText((LocalPath $leaf),$enc)|ConvertFrom-Json -AsHashtable }
function Check([bool]$yes,[string]$code) { if(-not $yes){throw [InvalidOperationException]::new($code)} }
function Image([string]$leaf,[string]$digest) {
    $raw=[IO.File]::ReadAllBytes((LocalPath $leaf))
    $actual=[Convert]::ToHexStringLower([Security.Cryptography.SHA256]::HashData($raw))
    Check ($actual -ceq $digest) 'AUDIT_INPUT_DIGEST'
    [Reflection.Assembly]::Load($raw)
}
function ErrorCode([Exception]$errorValue) {
    $e=$errorValue.GetBaseException()
    if($e -is [ComponentModel.Win32Exception] -and $e.NativeErrorCode -ge 0 -and $e.NativeErrorCode -le 65535){return 'WIN32_'+$e.NativeErrorCode}
    if($e -is [InvalidOperationException] -and $e.Message -cmatch '\A[A-Z][A-Z0-9_]{0,78}\z'){return $e.Message}
    if($e -is [UnauthorizedAccessException]){return 'ACCESS_DENIED'}
    if($e -is [Security.SecurityException]){return 'SECURITY'}
    if($e -is [TimeoutException]){return 'TIMEOUT'}
    if($e -is [IO.IOException]){return 'IO'}
    return 'UNKNOWN'
}
$records=[Collections.Generic.List[object]]::new()
function Sample([string]$stepId,[scriptblock]$readOnlyOperation,[object[]]$values) {
    $calls=$meter.Calls
    $reads=$meter.Reads
    $fault=$null
    try{$null=& $readOnlyOperation @values}catch{$fault=ErrorCode $_.Exception}
    $records.Add([ordered]@{
        step=$stepId;state=$(if($null -eq $fault){'PASS'}else{'FAIL'});issue=$fault
        auditWorkCalls=$meter.Calls-$calls;auditReadBytes=$meter.Reads-$reads
    })
}
$chain=Json 'CC02_FOUR_PHASE_ATTEMPT3_CHAIN_BUILD_ACTUAL_V1.json'
$prior=Json 'CC02_FOUR_PHASE_ATTEMPT3_ACTUAL_UNKNOWN_ACCEPTANCE_V1.json'
$plan=Json 'CC02_FOUR_PHASE_V34_ATTEMPT3_AUTHORIZED_READINESS_V1.json'
$runtime=Json 'CC02_FOUR_PHASE_RUNTIME_REBOOT_REBASE_ACTUAL_V2.json'
Check ([Environment]::ProcessPath -ieq $runtime.processImage) 'AUDIT_PINNED_RUNTIME'
Check ([Management.Automation.PowerShell].Assembly.ManifestModule.ModuleVersionId.ToString('D') -ceq $runtime.smaMvid) 'AUDIT_ENGINE_MVID'
$flags=[Reflection.BindingFlags]'Static,NonPublic,Public'
$physical=(Image $chain.outer.build $chain.outer.sha256).GetType('CC02OuterPhysicalPredispatchV1',$true)
$mt=$physical.GetNestedType('Meter',[Reflection.BindingFlags]'NonPublic')
$inspect=$physical.GetMethod('InspectPerson',$flags)
$self=$inspect.Invoke($null,[object[]]@([Activator]::CreateInstance($mt,$true),[int][Environment]::ProcessId,[string][Environment]::ProcessPath,[long]0,[int]1))
Check (-not $self.InJob -and $self.Elevation -eq 1 -and $self.OwnerMatch -and $self.TokenType -eq 1) 'AUDIT_REAL_ADMIN_HOST_REQUIRED'
$supervisor=$prior.distinctOriginalsStillLive[1].identity
$nativeAssembly=Image $chain.binding.native.leaf $chain.binding.native.sha256
$native=$nativeAssembly.GetType('CC02SyntheticRunner.Native',$true)
$budget=$nativeAssembly.GetType('CC02SyntheticRunner.Budget',$true)
$meter=[Activator]::CreateInstance($budget,[object[]]@([int]$chain.binding.probeBytes,$false))
$meter.Deadline=[Diagnostics.Stopwatch]::GetTimestamp()+20*[Diagnostics.Stopwatch]::Frequency
$meter.TailDeadline=$meter.Deadline+5*[Diagnostics.Stopwatch]::Frequency
$close=$native.GetMethod('Close')
$runner=[IO.File]::ReadAllText((LocalPath $chain.binding.source),$enc)
$folderPlan=[regex]::Matches($runner,'(?m)^    (volume|parent|root|tool|staging|published|authority|verifier) = @\([^\r\n]*?''([a-f0-9]{48})'',''([a-f0-9]{64})''\)')
Check ($folderPlan.Count -eq 8) 'AUDIT_FOLDER_PLAN_WIDTH'
$slot='C:\ProgramData\G2-CC02-SlotQualification-V1'
$folderMap=@{volume='C:\';parent='C:\ProgramData';root=$slot;tool=$slot+'\tool';staging=$slot+'\staging';published=$slot+'\published';authority=$slot+'\authority';verifier=$slot+'\verifier'}
$openedInputs=@()
foreach($folder in $folderPlan){
    $folderKey=$folder.Groups[1].Value
    $fullPath=[string]$folderMap[$folderKey]
    Check ([IO.Path]::IsPathFullyQualified($fullPath)) 'AUDIT_ABSOLUTE_FOLDER_PATH_REQUIRED'
    $maySync=$folderKey -in 'staging','published','authority'
    $arguments=@($fullPath,$folder.Groups[2].Value,$folder.Groups[3].Value,$maySync)
    $openedInputs+=,[ordered]@{step='R10_FOLDER_'+$folderKey;path=$fullPath;requestsSyncAccess=$maySync}
    Sample ('R10_FOLDER_'+$folderKey) {
        param([string]$directory,[string]$id,[string]$acl,[bool]$canSync)
        Check ([IO.Path]::IsPathFullyQualified($directory)) 'AUDIT_BOUND_DIRECTORY_INVALID'
        $handle=$null
        try{$handle=$native.GetMethod('PinFolder').Invoke($null,[object[]]@($meter,$directory,$id,$acl,$canSync))}
        finally{if($handle){$null=$close.Invoke($null,[object[]]@($meter,$handle,$true))}}
    } $arguments
}
$result=[ordered]@{
    schema='cc02-attempt3-elevated-folder-only-readonly-diagnostic-v2';at=[DateTimeOffset]::Now.ToString('o')
    host=$self;openedInputs=$openedInputs;steps=$records
    originalNonFolderChecks=LocalPath 'CC02_FOUR_PHASE_ATTEMPT4_OWNER_READONLY_PROBE_ACTUAL_V1.json'
    officialStartupCalls=0;protectedWrites=0;credentialReads=0;originalProcessStops=0;remainingFormalQuota=0
}
$out=[IO.FileStream]::new((LocalPath 'CC02_FOUR_PHASE_ATTEMPT4_OWNER_FOLDER_PROBE_ACTUAL_V2.json'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$bytes=$enc.GetBytes(($result|ConvertTo-Json -Depth 12 -Compress)+[char]10);$out.Write($bytes,0,$bytes.Length);$out.Flush($true)}finally{$out.Dispose()}
$result|ConvertTo-Json -Depth 12 -Compress