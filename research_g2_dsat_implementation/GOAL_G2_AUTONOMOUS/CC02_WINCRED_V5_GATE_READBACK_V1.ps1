#requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{32}\z')][string]$EvidenceId,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{64}\z')][string]$ScopeSha256,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{64}\z')][string]$BindingSha256,
    [Parameter(Mandatory)][ValidateRange(1,2147483647)][int]$ConsoleSessionId
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
if([IO.Path]::GetFullPath($PSScriptRoot) -cne $root -or $PWD.Path -cne $root){ throw 'ROOT_SCOPE' }
$target = 'G2/CC02/Descriptor/G2CC02SlotV1'
$sid = 'S-1-5-21-3999791725-3004789629-844009965-1001'
$probe = '0a9793fb51d2c548135be7313abf4ed20ccd75f2ff569378dbc452bd107c4968'
$image = 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe'
$entrySha = 'a1827b11bd12817b8908b8e9128cbea58f6353eb661f58347887df856e0cf558'
$utf = [Text.UTF8Encoding]::new($false,$true)
$credentialScope = 'CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V5.md'
$approvalFile = "CC02_WINCRED_V5_$EvidenceId.approval.json"
$migrationFile = "CC02_WINCRED_V5_$EvidenceId.migration.json"
$releaseFile = "CC02_WINCRED_V5_$EvidenceId.release.json"
$bindingFile = "CC02_DESCRIPTOR_ADMISSION_V2_$EvidenceId.binding.json"

function Read-Limited([string]$Name,[int]$Limit,[IO.FileShare]$Share) {
    $file = Get-Item -LiteralPath (Join-Path $root $Name)
    if($file.PSIsContainer -or ($file.Attributes -band [IO.FileAttributes]::ReparsePoint)){ throw 'GATE_FILE_TYPE' }
    $stream=[IO.File]::Open($file.FullName,[IO.FileMode]::Open,[IO.FileAccess]::Read,$Share)
    try {
        $length=$stream.Length
        if($length -lt 1 -or $length -gt $Limit){throw 'GATE_FILE_SIZE'}
        $raw=[byte[]]::new([int]$length)
        $stream.ReadExactly($raw)
        if($stream.Length -ne $length){throw 'GATE_FILE_CHANGED'}
        $digest=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($raw)).ToLowerInvariant()
        return @{path=$file.FullName;bytes=$length;sha=$digest;raw=$raw;time=$file.LastWriteTimeUtc}
    } finally { $stream.Dispose() }
}

$me=[Security.Principal.WindowsIdentity]::GetCurrent()
try {
    if($me.User.Value -cne $sid -or ([Security.Principal.WindowsPrincipal]::new($me)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){
        throw 'INDEPENDENT_ORDINARY_OWNER'
    }
} finally { $me.Dispose() }

$a=Read-Limited $approvalFile 4096 ([IO.FileShare]::Read)
$approval=$utf.GetString($a.raw)|ConvertFrom-Json -AsHashtable
if($approval.schema -cne 'cc02-wincred-v5-approval-v1' -or
   $approval.field -cne 'CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_RUN_V5' -or $approval.decision -cne 'APPROVE' -or
   $approval.id -cne $EvidenceId -or $approval.scopeSha -cne $ScopeSha256 -or $approval.logonLimit -ne 1 -or $approval.credentialPersistenceWriteLimit -ne 1){
    throw 'APPROVAL_SCOPE'
}
$s=Read-Limited $credentialScope 12288 ([IO.FileShare]::Read)
if($s.sha -cne $ScopeSha256){throw 'SCOPE_SHA'}
$rm=Read-Limited $migrationFile 4096 ([IO.FileShare]::Read)
$m=$utf.GetString($rm.raw)|ConvertFrom-Json -AsHashtable
if($m.schema -cne 'cc02-wincred-v5-local-persistence-v1' -or $m.id -cne $EvidenceId -or
   $m.scopeSha -cne $ScopeSha256 -or $m.target -cne $target -or $m.afterPersistence -ne 2 -or
   -not $m.targetAndUserVerified -or $m.secretBodyRead -or $m.logonCalls -ne 0 -or $null -ne $m.nativeStatus){
    throw 'LOCAL_MIGRATION_SCOPE'
}
$localReady=($m.state -ceq 'ALREADY_LOCAL' -and $m.beforePersistence -eq 2 -and $m.writeCalls -eq 0 -and
             $m.metadataReadCalls -eq 1 -and $m.freeCalls -eq 1 -and -not $m.preserveBlobRequested)
$machined=($m.state -ceq 'LOCAL_PERSISTENCE_VERIFIED' -and $m.beforePersistence -eq 3 -and $m.writeCalls -eq 1 -and
           $m.metadataReadCalls -eq 2 -and $m.freeCalls -eq 2 -and $m.preserveBlobRequested)
if(-not ($localReady -or $machined)){throw 'LOCAL_MIGRATION_UNVERIFIED'}
$binding=Read-Limited $bindingFile 8192 ([IO.FileShare]::ReadWrite)
$age=([DateTime]::UtcNow-$binding.time).TotalSeconds
if($age -lt 0 -or $age -ge 65){throw 'LIVE_WINDOW_EXPIRED'}
if($binding.sha -cne $BindingSha256){throw 'BINDING_SHA'}
$b=$utf.GetString($binding.raw)|ConvertFrom-Json -AsHashtable
if($b.schema -cne 'cc02-entry-binding-v1' -or $b.evidenceId -cne $EvidenceId -or $b.bindOnly -isnot [bool] -or $b.bindOnly -or
   $b.loginLimit -ne 1 -or $b.launchScopeSha -cne $ScopeSha256 -or $b.entrySha -cne $entrySha -or
   $b.probeSha -cne $probe -or $b.credentialMode -cne 'WINCRED_GENERIC' -or $b.credentialTarget -cne $target -or
   $b.credentialPersistencePolicy -cne 'SESSION_OR_LOCAL_MACHINE_SAME_WORKER' -or
   $b.stdoutCap -ne 17200 -or $b.stderrCap -ne 8192){throw 'BOUND_SCOPE'}

$st=@('-Mode','Admission','-EvidenceId',$EvidenceId,'-WorkerPid',[string]$b.worker.pid,
       '-WorkerCreated',$b.worker.createdFiletime,'-WorkerImage',$image)
$rt=@('-DescribeAdmission','-ProbeSha256',$probe,'-ProbeLength','43764','-OrdinaryHostPid',[string]$b.supervisor.pid,
       '-OrdinaryHostCreated',$b.supervisor.createdFiletime,'-OrdinaryHostImage',$image,'-EvidenceId',$EvidenceId,
       '-AdmissionApprovalSha256','<binding-sha256>','-AdmissionCredentialTarget',$target)
if(($b.supervisorArgv -join [char]0) -cne ($st -join [char]0) -or
   ($b.runnerArgv -join [char]0) -cne ($rt -join [char]0)){throw 'BOUND_ARGV'}

# Parse from the already hashed bytes. This validation uses only the existing
# coordinator's kernel identity helper, never any role or credential entry.
$source=Read-Limited 'CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V5.ps1' 49152 ([IO.FileShare]::Read)
if($source.sha -cne $entrySha){throw 'ENTRY_SHA'}
$tokens=$null;$errors=$null
$ast=[Management.Automation.Language.Parser]::ParseInput($utf.GetString($source.raw),[ref]$tokens,[ref]$errors)
if($errors.Count){throw 'ENTRY_AST'}
$native=$ast.Find({param($x) $x -is [Management.Automation.Language.StringConstantExpressionAst] -and $x.Value.StartsWith('using System;')},$true)
if($null -eq $native){throw 'ENTRY_NATIVE_SOURCE'}
Add-Type -TypeDefinition $native.Value
$meter=[CC02EntryV5.Meter]::new(70,8,8192,0)
$seenPids=[Collections.Generic.HashSet[int]]::new()
foreach($role in 'controller','worker','supervisor'){
    $x=$b[$role]
    $elevated=$role -eq 'worker'
    if($x.createdFiletime -isnot [string] -or $x.createdFiletime -notmatch '\A[0-9]{1,20}\z' -or
       -not $seenPids.Add([int]$x.pid) -or $x.sid -cne $sid -or $x.type -ne 1 -or
       $x.elevated -ne $elevated -or $x.admin -ne $elevated -or ($elevated -and -not $x.impersonate)){
        throw "BOUND_ROLE_$role"
    }
    $observed=[CC02EntryV5.Native]::BindPid($meter,[int]$x.pid,$image,$elevated)
    if($observed.Created -cne $x.createdFiletime -or $observed.Image -cne $x.image){
        throw "BOUND_LIVE_ROLE_$role"
    }
}
$age=([DateTime]::UtcNow-$binding.time).TotalSeconds
if($age -lt 0 -or $age -ge 70){throw 'LIVE_WINDOW_EXPIRED'}
$result=[ordered]@{
    schema='cc02-wincred-v5-live-release-gate-v1'
    state='READY_FOR_ONE_PUBLIC_RELEASE'
    id=$EvidenceId
    scopeSha=$ScopeSha256
    approvalReceiptSha=$a.sha
    migrationReceiptSha=$rm.sha
    migrationState=$m.state
    bindingSha=$BindingSha256
    consoleSessionId=$ConsoleSessionId
    ageSec=$age
    nativeWork=$meter.Work
    credentialReads=0
    logonCalls=0
    controllerPid=$b.controller.pid
    workerPid=$b.worker.pid
    supervisorPid=$b.supervisor.pid
    credentialTarget=$target
    credentialPersistencePolicy='SESSION_OR_LOCAL_MACHINE_SAME_WORKER'
}
$wire=$utf.GetBytes(($result|ConvertTo-Json -Depth 4 -Compress)+[char]10)
if($wire.Length -gt 4096){throw 'GATE_RECEIPT_SIZE'}
$receipt=[IO.FileStream]::new((Join-Path $root $releaseFile),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read,1,[IO.FileOptions]::WriteThrough)
try {
    $receipt.Write($wire,0,$wire.Length)
    $receipt.Flush($true)
} finally { $receipt.Dispose() }
if(([DateTime]::UtcNow-$binding.time).TotalSeconds -ge 72){throw 'RELEASE_WINDOW_EXPIRED'}
[Console]::WriteLine($utf.GetString($wire).TrimEnd([char]10))
