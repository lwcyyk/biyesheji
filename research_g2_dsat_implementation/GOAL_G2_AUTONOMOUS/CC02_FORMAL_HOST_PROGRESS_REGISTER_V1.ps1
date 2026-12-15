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
$rootFacts=Read-Record 'CC02_FORMAL_ROOT_AND_HOST_READONLY_ACTUAL_V2.json'
$public=Read-Record 'CC02_FORMAL_PUBLIC_RUNTIME_ADMIN_ACTUAL_V6.json'
$prepared=Read-Record 'CC02_FORMAL_PREPARE_ADMIN_ACTUAL_V9.json'
$binding=$prepared.stdout|ConvertFrom-Json -AsHashtable
if($prepared.state -cne 'PREPARED' -or $prepared.exit -ne 0 -or $rootFacts.existing_console.state -cne 'PASS'){throw 'Actual preparation or host binding'}
$source=@(
 Get-Lock '..\..\auth-lifecycle\scripts\cc02_windows_host.py'
 Get-Lock '..\..\auth-lifecycle\scripts\run_cc02_pre_writer_recovery.py'
 Get-Lock '..\..\auth-lifecycle\tests\test_cc02_pre_writer_recovery_driver.py'
 Get-Lock '..\..\auth-lifecycle\tests\test_job_membership_native_qualification.py'
)
$expected=@('7a4e7fb24b704c36acd140f2ea8a34c36693dfd8071445240fffb88e0b9d6786','c14b42ec885ce32c8def1fc801f50b6a9715bd43e908eadb92fb2619b5340607','708734e9457e37f32d35eefd4fb569a73d2319021c8c74c06ea676af8f64a786','bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73')
for($i=0;$i -lt 4;$i++){if($source[$i].sha256 -cne $expected[$i]){throw 'Engineering source transition conflict'}}
$entry=[ordered]@{
 schema='cc02-formal-host-protected-root-and-token-gate-progress-v1';at=[DateTimeOffset]::Now.ToString('o');schedulerStatusObserved='active'
 objective='复用合成实验的已验证接口，接入正式 Windows 宿主，再完成 CC02 两案恢复验收'
 formalHost='DRAFT_IMPLEMENTED_NOT_RUNTIME_QUALIFIED';formalCases=[ordered]@{CASE_A='NOT_RUN';CASE_B='NOT_RUN'}
 formalStarts=0;formalInputBodyReads=0;formalGrantEvents=0;formalAttemptEvents=0;credentialReads=0;nativeJobCreates=0
 currentSources=$source;protectedSourceBinding=$binding
 sourceReview=[ordered]@{P='UNCHANGED';R62='UNCHANGED';S='EXACT_FOUR_CHANGE_AST_PASS_V1_REUSED';H='AST_COMPILED_V7';fullRuntimeAcceptance='PENDING';oldSRawSnapshot='CC02_FORMAL_HOST_S_ORIGINAL_9a30f3703fa9ff30.py.bin'}
 protectedRoot=[ordered]@{path='D:\G2-CC02-FormalRecovery-V1';identity=$rootFacts.foundation.root_identity;createdProtected=$rootFacts.foundation.created_protected;ordinaryWriteDenial='PASS';protections=$rootFacts.protections;latestCensus=$rootFacts.storage_census}
 administratorConsole=$rootFacts.existing_console
 ordinaryDesktopPrimary=$public.runtimeEvidence.ordinary_primary_origin
 publicQualification=[ordered]@{state='UNKNOWN';formalCertificate=$false;knownSuccessfulPart='Twelve-name standard environment, actual ordinary desktop primary and protected storage';currentStop='CreateProcessAsUserW returned Win32 1314 before process creation';rawEvidence='CC02_FORMAL_PUBLIC_RUNTIME_ADMIN_ACTUAL_V6.json';oldUnknownsPreserved=$true;zeroCredentials=$true;lowerElevationGateKept=$true}
 R7=[ordered]@{cap=2097152;physicalProtectedRootBytes=$rootFacts.storage_census.retained_bytes;physicalRootMargin=(2097152-$rootFacts.storage_census.retained_bytes);completeTwoCaseNormalFailureCapacity='NOT_PROVEN';capUnchanged=$true}
 remainingEngineering=@('Qualified ordinary creation bridge with original handle handoff; preserve actual elevation-zero AppContainer','Independent original-manager lifetime observer and final releases','Actual loading provenance and complete joint R1-R8, including explicit filesystem checks and failure paths','Full metadata bound and two-case runtime evidence capacity before formal Grant')
 syntheticAcceptance='ATTEMPT10_V41_PASS_REUSED_NO_RERUN';broaderG2Complete=$false;goalComplete=$false
 priorPreparationWrappers=[ordered]@{V1='Exited without receipt; root observed absent before V3';V2='Zero-byte draft from failed byte-array write; preserved';V3='PREPARED';V4throughV9='PREPARED_SOURCE_VERSIONS_PRESERVED'}
}
$key='cc02_formal_host_protected_root_and_token_gate_progress_v1'
Write-NewRecord 'CC02_FORMAL_HOST_PREPARATION_AND_TOKEN_GATE_REVIEW_V1.json' $entry
$files=@(Get-ChildItem -LiteralPath $root -File -Filter 'CC02_FORMAL*' | Where-Object {$_.LastWriteTime -ge [datetime]'2026-11-27T13:00:00'} | Sort-Object Name | ForEach-Object {Get-Lock $_.Name})
$goalChange=Add-LedgerProperty 'GOAL_STATE.json' $key $entry
$lock=[ordered]@{at=$entry.at;goalEntry=$key;files=$files;currentEngineeringSources=$source;goalUpdate=$goalChange;historicalBytesExactlyRecoverable=$true;formalStarts=0;goalComplete=$false}
$sourceChange=Add-LedgerProperty 'SOURCE_LOCK.json' $key $lock
Write-NewRecord 'CC02_FORMAL_HOST_PROGRESS_REGISTRATION_RECEIPT_V1.json' ([ordered]@{at=$entry.at;goal=$goalChange;source=$sourceChange;filesLocked=$files.Count;formalStarts=0;goalComplete=$false})
[ordered]@{registered=$key;filesLocked=$files.Count;sourceBytes=$source[0].bytes;sourceSha256=$source[0].sha256;rootIdentity=$rootFacts.foundation.root_identity;physicalRootBytes=$rootFacts.storage_census.retained_bytes;formalStarts=0;goalComplete=$false}|ConvertTo-Json -Compress