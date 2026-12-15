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
$actual=Read-Record 'CC02_FORMAL_SERIAL_LOADER_INTEGRATION_ACTUAL_V1.json'
$static=Read-Record 'CC02_FORMAL_V16_STATIC_PRESERVATION_V1.json'
$abi=Read-Record 'CC02_FORMAL_PUBLIC_LOADER_ABI_READONLY_ACTUAL_V1.json'
$symbols=Read-Record 'CC02_FORMAL_PUBLIC_SYMBOL_FETCH_ACTUAL_V1.json'
if($actual.state -cne 'PASS' -or $actual.process.exit -ne 0 -or -not $actual.process.stdout_eof -or -not $actual.process.stderr_eof -or $actual.counter.live_handles -ne 0 -or $actual.retained_ownership){throw 'Integrated native public result'}
$hostLock=Get-Lock '..\..\auth-lifecycle\scripts\cc02_windows_host.py'
if($hostLock.sha256 -cne '5289227f7b3833c092cedb64ce9fbb477ea7a1e905f6dd6f082e5a9b8c384fe4'){throw 'V16 host source'}
$entry=[ordered]@{
 schema='cc02-formal-v16-native-interface-and-metadata-gate-progress-v1';at=[DateTimeOffset]::Now.ToString('o');schedulerStatusObserved='active'
 objective='复用合成实验的已验证接口，接入正式 Windows 宿主，再完成 CC02 两案恢复验收'
 currentEngineeringHost=$hostLock;candidateVersion='V16';protectedCandidateLatest='V7 remains historical; V16 has not been published or run as a formal session'
 standingResearcherAuthorization='INHERITED_ALL_TASK_AUTHORIZATION';newApprovalRequested=$false
 creatorQualification=[ordered]@{state='PUBLIC_INTEGRATION_PASS';source='CC02_FORMAL_SERIAL_LOADER_INTEGRATION_ACTUAL_V1.json';actualParent=$actual.parent;actualChild=$actual.child_before_resume;actualToken=$actual.child_token;creator=$actual.creation_primary_origin;loader=$actual.loader_configuration;threads=$actual.waiting_thread_observations;terminal=$actual.process;publicRead=$actual.report;counter=$actual.counter;counterScope='Typed native facade only; qualification source/configuration/wrapper I/O are preparation costs';jobFreeFormalHostCertified=$false}
 nativeFindings=[ordered]@{
  originalEntry1314='Resolved for public native interface by own LUA restricted primary, with explicit owned token access; no new account/credential/service'
  ordinaryCreatorControls='0x8B WithToken handle returned 5 both inside and outside Job; four distinct 0xF01FF suspended controls created and were stopped without resume'
  runtimeObjectDefaults='Measured ordinary runtime default enabled full loading; original filtered administrator object default led to DLL initialization failure'
  initialThread='Explicit private security attributes at creation; original main observed unchanged'
  auxiliaryThreadCounterexample='V15 observation: auxiliary thread 54360 had maximum access 0x1fffff for ordinary and same-package subjects; candidate rejected before formal execution'
  serialControl='Exact OS build 26300, pinned ntdll SHA, matching Microsoft PDB fields, owned pre-resume four-byte parameter setting 0->1; public control and integrated implementation passed'
  osIdentity='Native OS build 26300 and ntdll component file version 26100.9818 recorded as distinct facts'
 }
 sourcePreservation=$static;matchingPublicAbi=$abi
 metadata=[ordered]@{cap=4096;staticResult='PASS_STATIC_ONLY';source='CC02_FORMAL_V12_METADATA_ADMISSION_STATIC_V1.json';helperAstReused=$true;currentShapeBytes=4068;currentWorstPidAndFiletimeWithWorstSourceBinding=4096;allUint64ClockShapeBytes=4126;oversizeAction='Reject before Grant, Attempt directory and Policy capture';actualCaseMetadata='NOT_MEASURED'}
 formalCases=[ordered]@{CASE_A='NOT_RUN';CASE_B='NOT_RUN'};formalStarts=0;formalGrantEvents=0;formalAttemptEvents=0;formalInputBodyReads=0;approvalBodyReads=0;credentialReads=0;nativeJobCreates=0
 launchDecisions=[ordered]@{CASE_A='NOT_ISSUED_POSTCOMMIT_L_REQUIRED';CASE_B='NOT_ISSUED_POSTCOMMIT_L_REQUIRED'}
 R1_R8='JOINT_NORMAL_FAILURE_FINAL_REPORT_ACCOUNT_NOT_YET_FROZEN';R7=[ordered]@{cap=2097152;lastProtectedRootCensusBytes=1716917;newProtectedSourceCopiesThisStage=0;fullThreeFileCopyBytes=263537;marginAfterSuchCopyBeforeNewManifestAndEvidence=116698;hostOnlyCopyBytes=157724;marginAfterHostOnlyCopyBeforeManifestAndEvidence=222511;completeEvidenceCapacity='PENDING';capUnchanged=$true}
 remainingEngineering=@('Complete shared deadlines, per-owner global R1-R8 reservation and actual final I/O accounting','Freeze compact exact request totals with original control frames/raw streams preserved; reuse immutable protected P/S for source publication capacity','Connect independent original-manager observer and final lifetime peaks/releases','Freeze current source/runtime admission; execute the two actual cases only after all gates pass, with real post-Commit independent L')
 historicalUnknowns='PRESERVED_ORIGINAL_BYTES';historicalV3='PRESERVED_NO_RERUN';syntheticMilestone='ATTEMPT10_V41_PASS_REUSED';broaderG2Complete=$false;goalComplete=$false
}
$key='cc02_formal_v16_native_interface_and_metadata_admission_progress_v1'
Write-NewRecord 'CC02_FORMAL_V16_NATIVE_INTERFACE_AND_ADMISSION_REVIEW_V1.json' $entry
$files=@(Get-ChildItem -LiteralPath $root -File -Filter 'CC02_FORMAL*'|Where-Object {$_.LastWriteTime -ge [datetime]'2026-11-27T14:57:00'}|Sort-Object Name|ForEach-Object {Get-Lock $_.Name})
$pdbLock=Get-Lock 'CC02_FORMAL_PUBLIC_SYMBOLS_V1\ntdll.pdb'
if($pdbLock.sha256 -cne $symbols.sha256){throw 'Public symbol source'}
$files+=$pdbLock
$goalChange=Add-LedgerProperty 'GOAL_STATE.json' $key $entry
$sourceChange=Add-LedgerProperty 'SOURCE_LOCK.json' $key ([ordered]@{at=$entry.at;goalEntry=$key;files=$files;engineeringHost=$hostLock;goalUpdate=$goalChange;priorBytesExactlyRecoverable=$true;formalStarts=0;goalComplete=$false})
Write-NewRecord 'CC02_FORMAL_V16_PROGRESS_REGISTRATION_RECEIPT_V1.json' ([ordered]@{goal=$goalChange;source=$sourceChange;filesLocked=$files.Count;nativePublicIntegration='PASS';formalStarts=0;goalComplete=$false})
[ordered]@{registered=$key;filesLocked=$files.Count;hostBytes=$hostLock.bytes;hostSha256=$hostLock.sha256;nativePublicIntegration='PASS';formalStarts=0;goalComplete=$false}|ConvertTo-Json -Compress