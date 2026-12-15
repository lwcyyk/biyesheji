#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Out=Join-Path $g2Base 'G2_FORMAL_ENTRY_PURE_ADMISSION_ACTUAL_V1.json'
if(Test-Path -LiteralPath $g2Out){throw 'PURE_TEST_ALREADY_RECORDED'}
$g2Dll=Join-Path $g2Base 'G2_NATIVE_FORMAL_AUTHORITY_BUILD_V2\G2FormalNativeAuthorityV2.dll'
$g2Bytes=[IO.File]::ReadAllBytes($g2Dll);$g2Sha=[Security.Cryptography.SHA256]::Create()
try{$g2Digest=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()}finally{$g2Sha.Dispose()}
if($g2Bytes.Length -ne 62976 -or $g2Digest -cne '855c8b26f5f8f77e928c46f1828e7fa6da1d65c5d92aa3ca3c6a9ba899e0568f'){throw 'PURE_TEST_DLL_BINDING'}
$g2Assembly=[Reflection.Assembly]::Load($g2Bytes);$g2Type=$g2Assembly.GetType('G2FormalNativeAuthorityV2',$true)
$g2AdmissionType=$g2Type.GetNestedType('Admission');$g2BindingType=$g2Type.GetNestedType('Binding')
$g2Checks=New-Object 'System.Collections.Generic.List[object]'
function New-G2SyntheticAdmission {
 $a=[Activator]::CreateInstance($g2AdmissionType)
 foreach($n in @('Approved','FullG4','FullBH','AllR1R8','RemainingOneAttempt','AllOwnersPriced')){$g2AdmissionType.GetField($n).SetValue($a,$true)}
 $a.ControlRoot=$g2Base+'\G2_NATIVE_FORMAL_ATTEMPT_5_ROOT';$a.ControlId=('1'*48);$a.InputDirectoryId=('2'*48);$a.ManifestSha=('3'*64);$a.ManifestId=('3'*48);$a.RootId=('4'*48);$a.EntrySourceSha=('4'*64);$a.ManifestBytes=4096;$a.RootBytes=224768;$a.AuthoritativeEpoch=1
 $a.FinalDocuments=[Array]::CreateInstance($g2BindingType,3)
 $names=@('joint_proof.json','runtime_certificate.json','capacity_certificate.json')
 for($i=0;$i -lt 3;$i++){$b=[Activator]::CreateInstance($g2BindingType);$b.Path=$g2Base+'\G2_NATIVE_FORMAL_ATTEMPT_5\'+$names[$i];$b.Id=([string]($i+5))*48;$b.Sha=([string]($i+5))*64;$b.Bytes=2048;$a.FinalDocuments[$i]=$b}
 return $a
}
function Test-G2Pure([string]$Name,$Admission,[bool]$Accept) {
 $ok=$false;$issue=$null;$args=[object[]]::new(1);$args[0]=$Admission
 try{$value=$g2Type.GetMethod('ValidateAdmission').Invoke($null,$args);$ok=$Accept -and [string]$value -like 'SHAPES_AND_FLAGS_ONLY*'}catch{$issue=$_.Exception.GetBaseException().Message;$ok=-not $Accept}
 $g2Checks.Add([ordered]@{name=$Name;state=if($ok){'PASS'}else{'FAIL'};issue=$issue})
 if(-not $ok){throw ('PURE_ADMISSION_CASE_'+$Name)}
}
Test-G2Pure 'Synthetic_shapes_only_valid_is_not_authorization' (New-G2SyntheticAdmission) $true
foreach($n in @('Approved','FullG4','FullBH','AllR1R8','RemainingOneAttempt','AllOwnersPriced')){$a=New-G2SyntheticAdmission;$g2AdmissionType.GetField($n).SetValue($a,$false);Test-G2Pure ('reject_'+$n) $a $false}
$a=New-G2SyntheticAdmission;$a.ControlRoot=$g2Base+'\G2_NATIVE_FORMAL_ATTEMPT_.._ROOT';Test-G2Pure 'reject_parent_traversal_ordinal' $a $false
$a=New-G2SyntheticAdmission;$a.ControlRoot='C:\Temp\G2_NATIVE_FORMAL_ATTEMPT_5_ROOT';Test-G2Pure 'reject_external_root' $a $false
$a=New-G2SyntheticAdmission;$a.ManifestId=$null;Test-G2Pure 'reject_missing_manifest_id' $a $false
$a=New-G2SyntheticAdmission;$a.RootId='0'*48;Test-G2Pure 'reject_zero_id' $a $false
$a=New-G2SyntheticAdmission;$a.FinalDocuments[1].Id=$a.FinalDocuments[0].Id;Test-G2Pure 'reject_duplicate_document_id' $a $false
$a=New-G2SyntheticAdmission;$a.FinalDocuments[0].Id=$a.ManifestId;Test-G2Pure 'reject_document_manifest_alias' $a $false
$a=New-G2SyntheticAdmission;$a.FinalDocuments[1].Path='C:\Windows\win.ini';Test-G2Pure 'reject_document_path_outside_exact_input' $a $false
$a=New-G2SyntheticAdmission;$a.FinalDocuments[2].Sha='x'*64;Test-G2Pure 'reject_bad_digest' $a $false
$a=New-G2SyntheticAdmission;$a.FinalDocuments[1].Bytes=65537;Test-G2Pure 'reject_document_length' $a $false
$a=New-G2SyntheticAdmission;$a.RootBytes=224769;Test-G2Pure 'reject_root_PE_length' $a $false
$a=New-G2SyntheticAdmission;$a.ManifestBytes=32769;Test-G2Pure 'reject_manifest_length' $a $false
$a=New-G2SyntheticAdmission;$a.AuthoritativeEpoch=0;Test-G2Pure 'reject_missing_epoch' $a $false
$a=New-G2SyntheticAdmission;$args=[object[]]::new(1);$args[0]=$a
$freeze=$g2Type.GetMethod('FreezeAdmission',[Reflection.BindingFlags]'NonPublic,Static');$frozen=$freeze.Invoke($null,$args)
$a.ControlRoot='changed';$a.FinalDocuments[0].Id='changed'
if($frozen.ControlRoot -eq 'changed' -or $frozen.FinalDocuments[0].Id -eq 'changed'){throw 'ADMISSION_NOT_DEEP_FROZEN'}
$g2Checks.Add([ordered]@{name='deep_copy_prevents_binding_mutation';state='PASS'})
# A rejected Run has no attempt bit or explicit native effects.
$a=New-G2SyntheticAdmission;$a.Approved=$false;$args[0]=$a;$runRejected=$false
try{$null=$g2Type.GetMethod('Run').Invoke($null,$args)}catch{$runRejected=$_.Exception.GetBaseException().Message -ceq 'FORMAL_QUALIFICATION_OR_AUTHORITY_PENDING'}
if(-not $runRejected -or [bool]$g2Type.GetMethod('ReadAttempted').Invoke($null,@()) -or [int]$g2Type.GetMethod('ReadExplicitCallCount').Invoke($null,@()) -ne 0){throw 'REJECTED_RUN_HAD_EFFECT_OR_CONSUMED_ATTEMPT'}
$g2Checks.Add([ordered]@{name='Run_reject_before_attempt_and_PInvoke';state='PASS'})
$result=[ordered]@{schema='g2-formal-entry-managed-admission-boundary-tests/1';state='PASS_SHAPE_AND_REJECTION_BOUNDARIES_ONLY';checks=@($g2Checks.ToArray());synthetic_true_flags='PURE_VALIDATOR_FIXTURE_ONLY; no authority, Grant or real qualification inferred';approved_Run_calls=0;rejected_Run_calls=1;explicit_class_PInvoke_calls=0;attempt_consumed=$false;Root_starts=0;formal_Native_starts=0;loader_actual_qualified_execution=0;framework_runtime_costs='Separate; no claim of all-native-operation zero';G2_GOAL_COMPLETED=$false}
$raw=[Text.UTF8Encoding]::new($false).GetBytes(($result|ConvertTo-Json -Depth 7))
$f=[IO.File]::Open($g2Out,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$f.Write($raw,0,$raw.Length);$f.Flush($true)}finally{$f.Dispose()}
[pscustomobject]@{State=$result.state;Checks=$g2Checks.Count;RootCreate=0;ExplicitPInvoke=0;AttemptConsumed=$false}|ConvertTo-Json
