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
function Sample([string]$name,[scriptblock]$readOnlyOperation) {
    $calls=$meter.Calls
    $reads=$meter.Reads
    $fault=$null
    try{$null=& $readOnlyOperation}catch{$fault=ErrorCode $_.Exception}
    $records.Add([ordered]@{
        step=$name;state=$(if($null -eq $fault){'PASS'}else{'FAIL'});issue=$fault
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
Sample 'R4_R5_EXISTING_SUPERVISOR_ROLE' {
    $process=$null
    $token=$null
    try {
        $process=$native.GetMethod('OpenProcess',$flags).Invoke($null,[object[]]@([uint32]0x1040,$false,[int]$supervisor.Pid))
        Check (-not $process.IsInvalid) 'AUDIT_ORIGINAL_SUPERVISOR_OPEN'
        $id=$inspect.Invoke($null,[object[]]@([Activator]::CreateInstance($mt,$true),[int]$supervisor.Pid,[string]$supervisor.Image,[long]$supervisor.Created,[int]1))
        Check ($id.OwnerMatch -and $id.TokenType -eq 1) 'AUDIT_ORIGINAL_SUPERVISOR_ID'
        $token=$native.GetMethod('OpenCheckedProcessPrimary',$flags).Invoke($null,[object[]]@($meter,$process,[uint32]10,'S-1-5-21-3999791725-3004789629-844009965-1001',$true))
        Check ($null -ne $token -and -not $token.IsInvalid) 'AUDIT_SUPERVISOR_PRIMARY'
    } finally {
        if($token){$null=$close.Invoke($null,[object[]]@($meter,$token,$true))}
        if($process){$process.Dispose()}
    }
}
Sample 'R7_IMPERSONATE_PRIVILEGE_QUERY' {
    $who=[Security.Principal.WindowsIdentity]::GetCurrent()
    try{$null=$native.GetMethod('RequireImpersonate').Invoke($null,[object[]]@($meter,$who.Token))}
    finally{$who.Dispose()}
}
Sample 'R8_SECONDARY_LOGON_STATUS' {
    Check ((Get-Service -Name seclogon).Status.ToString() -eq 'Running') 'SECONDARY_LOGON_REQUIRED'
}
$desktop=$plan.currentHostProof[1].actual
Sample 'R9_ORDINARY_DESKTOP' {
    $argv=[object[]]@($meter,[int]$desktop.Pid,[long]$desktop.Created,[string]$desktop.Image,$null)
    $p=$null
    try{$p=$native.GetMethod('BindOrdinaryDesktop').Invoke($null,$argv)}
    finally {foreach($handle in @($argv[4],$p)){if($handle){$null=$close.Invoke($null,[object[]]@($meter,$handle,$true))}}}
}
$runner=[IO.File]::ReadAllText((LocalPath $chain.binding.source),$enc)
$folderPlan=[regex]::Matches($runner,'(?m)^    (volume|parent|root|tool|staging|published|authority|verifier) = @\([^\r\n]*?''([a-f0-9]{48})'',''([a-f0-9]{64})''\)')
Check ($folderPlan.Count -eq 8) 'AUDIT_FOLDER_PLAN_WIDTH'
$slot='C:\ProgramData\G2-CC02-SlotQualification-V1'
$map=@{volume='C:\';parent='C:\ProgramData';root=$slot;tool=$slot+'\tool';staging=$slot+'\staging';published=$slot+'\published';authority=$slot+'\authority';verifier=$slot+'\verifier'}
foreach($row in $folderPlan){
    $name=$row.Groups[1].Value
    Sample ('R10_FOLDER_'+$name) {
        $handle=$null
        try{$handle=$native.GetMethod('PinFolder').Invoke($null,[object[]]@($meter,$map[$name],$row.Groups[2].Value,$row.Groups[3].Value,($name -in 'staging','published','authority')))}
        finally{if($handle){$null=$close.Invoke($null,[object[]]@($meter,$handle,$true))}}
    }
}
$pin=$native.GetMethods($flags)|Where-Object {$_.Name -ceq 'PinFile' -and $_.GetParameters().Count -eq 7}
foreach($item in @(
    @('R11_WINDOWS_POWERSHELL','C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe',495616,'d8f182560210d43baaf767d482ad1dc1207372522e91413b9d5e515a875e552d',$true,'b15eeaec8deaec5e325c2200000001000000000000000000'),
    @('R12_PROTECTED_PROBE',($slot+'\tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V17.ps1'),$chain.binding.probeBytes,$chain.binding.probeSha,$false,$chain.binding.probeFileId)
)){
    Sample $item[0] {
        Check ($item.Count -eq 6) 'AUDIT_FILE_PLAN_WIDTH'
        $h=$null
        $argv=[object[]]@($meter,[string]$item[1],[int]$item[2],[string]$item[3],[bool]$item[4],[string]$item[5],'')
        try{$h=$pin.Invoke($null,$argv)}
        finally{if($h){$null=$close.Invoke($null,[object[]]@($meter,$h,$true))}}
    }
}
foreach($leaf in 'staging\SYN_A.raw','published\SYN_A.raw','authority\SYN_A.claim','authority\SYN_B.claim','verifier\initial.json','verifier\ordinary-before.json','verifier\writer.json','verifier\restart.json'){
    Sample ('R13_ABSENCE_'+$leaf) {
        $null=$native.GetMethod('RequireMissing').Invoke($null,[object[]]@($meter,[IO.Path]::Combine($slot,$leaf)))
    }
}
$result=[ordered]@{
    schema='cc02-attempt3-elevated-prejournal-readonly-diagnostic-v1';at=[DateTimeOffset]::Now.ToString('o')
    host=$self;originalSupervisor=$supervisor;steps=$records
    officialStartupCalls=0;protectedWrites=0;credentialReads=0;originalProcessStops=0
    remainingFormalQuota=0
}
$leaf=LocalPath 'CC02_FOUR_PHASE_ATTEMPT4_OWNER_READONLY_PROBE_ACTUAL_V1.json'
$out=[IO.FileStream]::new($leaf,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$bytes=$enc.GetBytes(($result|ConvertTo-Json -Depth 12 -Compress)+[char]10);$out.Write($bytes,0,$bytes.Length);$out.Flush($true)}finally{$out.Dispose()}
$result|ConvertTo-Json -Depth 12 -Compress
