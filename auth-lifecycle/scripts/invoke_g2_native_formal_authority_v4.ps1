#requires -Version 5.1
[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$PlanPath,
 [Parameter(Mandatory=$true)][string]$ExpectedPlanSha256,
 [switch]$ExecuteQualifiedPlan,
 [long]$AuthoritativeEpochQpc=0
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Code='D:\G2-CC02-FormalHostCode-V1'
$g2Pins=New-Object 'System.Collections.Generic.List[System.IDisposable]'
function Read-G2FormalPinned([string]$Path,[int]$Maximum,[string]$ExpectedSha) {
 if($ExpectedSha -cnotmatch '^[0-9a-f]{64}$'){throw 'PINNED_SHA_REQUIRED'}
 if([IO.Path]::GetFullPath($Path) -cne $Path){throw 'PINNED_CANONICAL_PATH'}
 if(-not ($Path.StartsWith($g2Base+'\',[StringComparison]::Ordinal) -or $Path.StartsWith($g2Code+'\',[StringComparison]::Ordinal))){throw 'PINNED_SCOPE'}
 $g2Stream=[IO.FileStream]::new($Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
 $g2Pins.Add($g2Stream)
 if($g2Stream.Length -lt 1 -or $g2Stream.Length -gt $Maximum){throw 'PINNED_LENGTH'}
 $g2Bytes=[byte[]]::new([int]$g2Stream.Length);$g2Offset=0
 while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset);if($g2Read -le 0){throw 'PINNED_SHORT'};$g2Offset+=$g2Read}
 $g2Sha=[Security.Cryptography.SHA256]::Create()
 try{$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()}finally{$g2Sha.Dispose()}
 if($g2Actual -cne $ExpectedSha){throw 'PINNED_FULL_SHA'}
 return ,$g2Bytes
}
function Read-G2FormalJsonReference($Reference,[int]$Maximum) {
 $g2Raw=Read-G2FormalPinned ([string]$Reference.path) $Maximum ([string]$Reference.sha256)
 if($g2Raw.Length -ne [int]$Reference.bytes){throw 'REFERENCE_EXACT_LENGTH'}
 return ([Text.UTF8Encoding]::new($false,$true).GetString($g2Raw)|ConvertFrom-Json)
}
try {
 $g2RawPlan=Read-G2FormalPinned $PlanPath 32768 $ExpectedPlanSha256
 $g2Plan=[Text.UTF8Encoding]::new($false,$true).GetString($g2RawPlan)|ConvertFrom-Json
 if($g2Plan.schema -cne 'g2-qualified-formal-execution-plan/1' -or $g2Plan.approved -ne $true -or $g2Plan.runs -ne 1 -or $g2Plan.automatic_reruns -ne 0){throw 'FORMAL_EXECUTION_PLAN_NOT_QUALIFIED'}
 foreach($g2Gate in @('full_G4','full_B_H','all_R1_R8','remaining_one_attempt','all_owners_priced')){
  if($g2Plan.qualification.$g2Gate -ne $true){throw ('FORMAL_QUALIFICATION_PENDING_'+$g2Gate)}
 }
 if($g2Plan.authority_source_sha256 -cne '91bc8d71b704920cff43516931e219984423e405960a941bf9c761c05ea93182'){throw 'FORMAL_AUTHORITY_SOURCE'}
 if($g2Plan.authority.path -cne ($g2Code+'\g2_native_formal_authority_v4.dll') -or $g2Plan.authority.sha256 -cne '1d84f1ac9ff3ffa25feffb0fa7732914cc482e41fef928b392ddaa4cde85b586' -or $g2Plan.authority.bytes -ne 63488){throw 'FROZEN_AUTHORITY_COPY_REQUIRED'}
 if($PID -ne 14132 -or $PSVersionTable.PSEdition -cne 'Desktop' -or -not [Environment]::Is64BitProcess){throw 'ACTUAL_FROZEN_AUTHORITY_HOST_REQUIRED'}
 $g2Manifest=Read-G2FormalJsonReference $g2Plan.manifest 32768
 $g2Joint=Read-G2FormalJsonReference $g2Manifest.joint_proof 65536
 $g2Auth=Read-G2FormalJsonReference $g2Manifest.authorization_record 65536
 $g2RootProof=Read-G2FormalJsonReference $g2Manifest.root_runtime_and_resource_proof 65536
 $g2Policy=Read-G2FormalJsonReference $g2Manifest.policy_template 65536
 $g2Runtime=Read-G2FormalJsonReference $g2Policy.runtime_certificate 65536
 $g2Capacity=Read-G2FormalJsonReference $g2Policy.capacity_certificate 65536
 foreach($g2Document in @($g2Manifest,$g2Joint,$g2Auth,$g2RootProof,$g2Policy,$g2Runtime,$g2Capacity)){
  if($g2Document.approved -ne $true){throw 'FINAL_PROTOCOL_APPROVAL_PENDING'}
 }
 foreach($g2Gate in @('G4_bootstrap_to_shutdown','ordinary_role_and_peer_access','full_B_H_capacity','R1_R8_all_reachable_paths','precise_R5_contract','outer_terminal_and_tail','source_namespace_authority','remaining_one_attempt','all_external_costs_charged','external_guardian_scope_approved')){
  if($g2Joint.$g2Gate -ne $true){throw ('JOINT_PROOF_PENDING_'+$g2Gate)}
 }
 foreach($g2Gate in @('ROOT_bootstrap_origin_qualified','ROOT_runtime_memory_contract_qualified','ROOT_full_normal_failure_costs_qualified','ROOT_checked_deadline_and_unknown_custody_qualified','ROOT_single_raw_objects_qualified','ROOT_scope_and_actor_counts_approved')){
  if($g2RootProof.$g2Gate -ne $true){throw ('ROOT_PROOF_PENDING_'+$g2Gate)}
 }
 foreach($g2Gate in @('closure_verified','physical_origin_verified','bootstrap_and_shutdown_included','documented_API_prerequisites_approved')){
  if($g2Runtime.$g2Gate -ne $true){throw ('RUNTIME_PROOF_PENDING_'+$g2Gate)}
 }
 foreach($g2Gate in @('normal_complete','failure_complete','P37_complete','whole_process_memory_bound','pre_P_bootstrap_covered','controller_tail_covered','pipe_acceptance_bound','reader_thread_costs_bound','strict_deadline_failure_model_approved')){
  if($g2Capacity.$g2Gate -ne $true){throw ('CAPACITY_PROOF_PENDING_'+$g2Gate)}
 }
 if(@($g2Policy.resources).Count -ne 8 -or @($g2Policy.resources|Where-Object {$_.approval_status -cne 'APPROVED'}).Count -ne 0){throw 'EIGHT_FINAL_ROWS_PENDING'}
 if($g2Policy.execution_authorized -ne $true -or $g2Policy.native_probe_authorized -ne $true -or $g2Policy.external_launch_coverage_approved -ne $true){throw 'FINAL_POLICY_SCOPE_PENDING'}
 if($g2Plan.manifest.path -cne ($g2Manifest.root_control_root.Substring(0,$g2Manifest.root_control_root.Length-5)+'\manifest.json')){throw 'FORMAL_MANIFEST_DIRECTORY_BINDING'}
 if($g2Plan.Root.identity -cne $g2Manifest.root_immutable_file_id -or $g2Plan.Root.sha256 -cne $g2Manifest.root_entry.sha256 -or $g2Plan.Root.path -cne $g2Manifest.root_entry.path -or $g2Plan.Root.bytes -ne $g2Manifest.root_entry.bytes){throw 'ROOT_FINAL_BINDING'}
 $g2Dll=Read-G2FormalPinned ([string]$g2Plan.authority.path) 131072 ([string]$g2Plan.authority.sha256)
 if($g2Dll.Length -ne [int]$g2Plan.authority.bytes){throw 'EXACT_FORMAL_AUTHORITY_BYTES'}
 $g2Assembly=[Reflection.Assembly]::Load($g2Dll);$g2Type=$g2Assembly.GetType('G2FormalNativeAuthorityV4',$true)
 if($g2Type.GetField('BuildId').GetRawConstantValue() -cne 'G2-FORMAL-NATIVE-AUTHORITY-V4-20261129'){throw 'EXACT_FORMAL_AUTHORITY_BUILD'}
 $g2AdmissionType=$g2Type.GetNestedType('Admission');$g2BindingType=$g2Type.GetNestedType('Binding')
 $g2Admission=[Activator]::CreateInstance($g2AdmissionType)
 $g2Admission.Approved=$true;$g2Admission.FullG4=$true;$g2Admission.FullBH=$true;$g2Admission.AllR1R8=$true;$g2Admission.RemainingOneAttempt=$true;$g2Admission.AllOwnersPriced=$true
 $g2Admission.ControlRoot=[string]$g2Manifest.root_control_root;$g2Admission.ControlId=[string]$g2Plan.control_directory.identity;$g2Admission.InputDirectoryId=[string]$g2Plan.input_directory.identity
 $g2Admission.ManifestSha=[string]$g2Plan.manifest.sha256;$g2Admission.ManifestId=[string]$g2Plan.manifest.identity;$g2Admission.ManifestBytes=[UInt64]$g2Plan.manifest.bytes
 $g2Admission.RootId=[string]$g2Plan.Root.identity;$g2Admission.RootBytes=[UInt64]$g2Plan.Root.bytes;$g2Admission.EntrySourceSha=[string]$g2Plan.authority_source_sha256
 if($AuthoritativeEpochQpc -le 0){$AuthoritativeEpochQpc=[Diagnostics.Stopwatch]::GetTimestamp()}
 $g2Admission.AuthoritativeEpoch=$AuthoritativeEpochQpc
 $g2Admission.FinalDocuments=[Array]::CreateInstance($g2BindingType,3)
 $g2References=@($g2Manifest.joint_proof,$g2Policy.runtime_certificate,$g2Policy.capacity_certificate)
 if(@($g2Plan.final_document_bindings).Count -ne 3){throw 'FINAL_BINDING_VECTOR_REQUIRED'}
 for($g2Index=0;$g2Index -lt 3;$g2Index++){
  $g2Source=$g2Plan.final_document_bindings[$g2Index];$g2Expected=$g2References[$g2Index]
  if($g2Source.path -cne $g2Expected.path -or $g2Source.sha256 -cne $g2Expected.sha256 -or $g2Source.bytes -ne $g2Expected.bytes){throw 'FINAL_DOCUMENT_PLAN_MISMATCH'}
  $g2Binding=[Activator]::CreateInstance($g2BindingType);$g2Binding.Path=[string]$g2Source.path;$g2Binding.Id=[string]$g2Source.identity;$g2Binding.Sha=[string]$g2Source.sha256;$g2Binding.Bytes=[UInt64]$g2Source.bytes
  $g2Admission.FinalDocuments[$g2Index]=$g2Binding
 }
 $g2Args=[object[]]::new(1);$g2Args[0]=$g2Admission
 $g2Validation=$g2Type.GetMethod('ValidateAdmission').Invoke($null,$g2Args)
 if(-not $ExecuteQualifiedPlan){[pscustomobject]@{State='SHAPES_ONLY_NOT_EXECUTED';Detail=$g2Validation;RootCreate=0;FormalNativeCreate=0};return}
 $g2Result=$g2Type.GetMethod('Run').Invoke($null,$g2Args)
 if($g2Result.OriginalTerminal -and $g2Result.YActive -eq 0){
  $g2Prefix=[Text.UTF8Encoding]::new($false).GetBytes(($g2Result|ConvertTo-Json -Depth 8 -Compress))
  if($g2Prefix.Length -gt [int]$g2Type.GetMethod('ReadPrefixCap').Invoke($null,@())){throw 'FORMAL_PREFIX_CAP'}
  $g2Seal=[object[]]::new(1);$g2Seal[0]=$g2Prefix;$null=$g2Type.GetMethod('SealRecord').Invoke($null,$g2Seal)
 }
 $g2Reply=[string]$g2Type.GetMethod('ReadFinalPacketJson').Invoke($null,@())
 if([Text.Encoding]::UTF8.GetByteCount($g2Reply) -gt [int]$g2Type.GetMethod('ReadReplyCap').Invoke($null,@())){throw 'FORMAL_REPLY_CAP'}
 $g2Reply
} finally {
 for($g2Index=$g2Pins.Count-1;$g2Index -ge 0;$g2Index--){$g2Pins[$g2Index].Dispose()}
}
