$ErrorActionPreference='Stop'
$root=(Get-Location).ProviderPath
$utf8=[Text.UTF8Encoding]::new($false,$true)
function Read-Record([string]$leaf){Get-Content -LiteralPath (Join-Path $root $leaf) -Raw|ConvertFrom-Json -AsHashtable}
function Get-Digest([byte[]]$value){[Convert]::ToHexStringLower([Security.Cryptography.SHA256]::HashData($value))}
function Get-Lock([string]$leaf){
    $path=Join-Path $root $leaf
    $raw=[IO.File]::ReadAllBytes($path)
    [ordered]@{path=$path;bytes=$raw.Length;sha256=Get-Digest $raw}
}
function Write-NewRecord([string]$leaf,$value){
    $raw=$utf8.GetBytes(($value|ConvertTo-Json -Depth 30 -Compress)+[char]10)
    $file=[IO.FileStream]::new((Join-Path $root $leaf),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$file.Write($raw);$file.Flush($true)}finally{$file.Dispose()}
}
function Add-LedgerProperty([string]$leaf,[string]$key,$value){
    $path=Join-Path $root $leaf
    $original=[IO.File]::ReadAllBytes($path)
    $text=$utf8.GetString($original)
    $parsed=$text|ConvertFrom-Json -AsHashtable
    if($parsed.Contains($key)){throw ('Ledger key already exists '+$key)}
    $last=$text.LastIndexOf('}')
    if($last -lt 0 -or $text.Substring($last+1).Trim().Length -ne 0){throw 'Ledger suffix'}
    $insertion=','+[char]10+($key|ConvertTo-Json -Compress)+':'+($value|ConvertTo-Json -Depth 30 -Compress)
    $updated=$text.Insert($last,$insertion)
    if($updated.Remove($last,$insertion.Length) -cne $text){throw 'Prior ledger recovery'}
    $null=$updated|ConvertFrom-Json -AsHashtable
    $before=Get-Digest $original
    $snapshot=$leaf+'.before-v28-'+$before+'.bin'
    if([IO.File]::Exists((Join-Path $root $snapshot))){throw 'Unexpected prior snapshot'}
    $save=[IO.FileStream]::new((Join-Path $root $snapshot),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$save.Write($original);$save.Flush($true)}finally{$save.Dispose()}
    $stage=$path+'.v28-new'
    $f=[IO.FileStream]::new($stage,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$f.Write($utf8.GetBytes($updated));$f.Flush($true)}finally{$f.Dispose()}
    if((Get-Digest ([IO.File]::ReadAllBytes($path))) -cne $before){throw 'Concurrent ledger update'}
    [IO.File]::Move($stage,$path,$true)
    [ordered]@{ledger=$path;beforeSha256=$before;afterSha256=Get-Digest ($utf8.GetBytes($updated));priorExactlyRecoverable=$true;priorSnapshot=(Join-Path $root $snapshot)}
}
$public=Read-Record 'CC02_FORMAL_ORDINARY_PUBLIC_LOADER_ACTUAL_V2.json'
if($public.state -cne 'PASS' -or $public.process.exit -ne 0 -or -not $public.process.stdout_eof -or -not $public.process.stderr_eof -or $public.counter.live_handles -ne 0 -or $public.retained_ownership){throw 'Public qualification incomplete'}
$hostLock=Get-Lock '..\..\auth-lifecycle\scripts\cc02_windows_host.py'
if($hostLock.sha256 -cne 'e13fe5c1212dc1556316080729d53a8fdec05edb59e9dda3510174297ab21f37'){throw 'Current candidate source'}
$key='cc02_formal_ordinary_public_loader_v2_pass_and_v9_source_v1'
$entry=[ordered]@{
 at=[DateTimeOffset]::Now.ToString('o');schedulerStatusObserved='active';currentEngineeringHost=$hostLock;candidateVersion='V9';protectedHostLatest='V7; preserved bytes; V9 not yet published'
 publicQualification='PASS';qualificationScope='Public fixed 21-byte sample, frozen P module and its runtime imports, actual Python314 zero-capability elevation-zero AppContainer, inherited file ID/read/EOF and terminal releases; child remains inside tool Job'
 actualPublicChild=$public.child_before_resume;actualPublicToken=$public.child_token;publicResult=$public.process;physicalRead=$public.report
 counter=$public.counter;counterScope='Host native facade requests only; qualifier source/configuration/output I/O remain separate preparation costs'
 processDescriptorFix='PROCESS_ALL_ACCESS 0x001fffff; file/directory FA retained for file objects; OWNER_RIGHTS RC preserved'
 terminalObservationFix='Same retained object PID and FILETIME, actual terminal signal and exit; image/Job observation joined from verified live original'
 P='UNCHANGED_AND_ACTUALLY_LOADED';S='PRIOR_FOUR_AST_CHANGES_ONLY';R62='UNCHANGED';formalCases=[ordered]@{CASE_A='NOT_RUN';CASE_B='NOT_RUN'}
 formalStarts=0;formalInputBodyReads=0;formalGrantEvents=0;formalAttemptEvents=0;credentialReads=0;nativeJobCreates=0
 formalOrdinaryCreationBridge='INCOMPLETE; admin CreateProcessAsUserW still fails 1314; qualified ordinary creation API demonstrated independently'
 independentManagerObserver='PENDING';jointR1R8='PENDING';jobFreeRuntimeCertificate='PENDING';completeMetadataAndFailureCapacity='PENDING';goalComplete=$false
 nextEngineeringAction='Join trusted management/S to an actual ordinary creation endpoint without requesting new OS token privileges; preserve original P/thread handle ownership and exact inheritance; finish joint accounting before formal Grant'
 oldUnknownResults='PRESERVED_WITH_ORIGINAL_BYTES';syntheticExperiment='ATTEMPT10_V41_PASS_REUSED_NO_RERUN'
}
Write-NewRecord 'CC02_FORMAL_ORDINARY_PUBLIC_LOADER_V2_ACCEPTANCE_V1.json' $entry
$names=@('CC02_FORMAL_HOST_SOURCE_DRAFT_V8.py.bin','CC02_FORMAL_HOST_SOURCE_DRAFT_V9.py.bin','CC02_FORMAL_V8_PUBLIC_INTERFACE_FREEZE_V1.json','CC02_FORMAL_V9_PUBLIC_INTERFACE_FREEZE_V1.json','CC02_FORMAL_ORDINARY_PUBLIC_LOADER_V1.py.txt','CC02_FORMAL_ORDINARY_PUBLIC_LOADER_V2.py.txt','CC02_FORMAL_ORDINARY_PUBLIC_LOADER_ACTUAL_V1.json','CC02_FORMAL_ORDINARY_PUBLIC_LOADER_ACTUAL_V2.json','CC02_FORMAL_ORDINARY_PUBLIC_LOADER_V2_ACCEPTANCE_V1.json')
$files=@($names|ForEach-Object {Get-Lock $_})
$goalChange=Add-LedgerProperty 'GOAL_STATE.json' $key $entry
$sourceChange=Add-LedgerProperty 'SOURCE_LOCK.json' $key ([ordered]@{at=$entry.at;files=$files;currentHost=$hostLock;goalUpdate=$goalChange;priorBytesExactlyRecoverable=$true;formalStarts=0;goalComplete=$false})
Write-NewRecord 'CC02_FORMAL_ORDINARY_PUBLIC_LOADER_V2_REGISTRATION_RECEIPT_V1.json' ([ordered]@{goal=$goalChange;source=$sourceChange;publicState='PASS';formalStarts=0;goalComplete=$false})
[ordered]@{registered=$key;public='PASS';sourceSha256=$hostLock.sha256;formalStarts=0;goalComplete=$false}|ConvertTo-Json -Compress