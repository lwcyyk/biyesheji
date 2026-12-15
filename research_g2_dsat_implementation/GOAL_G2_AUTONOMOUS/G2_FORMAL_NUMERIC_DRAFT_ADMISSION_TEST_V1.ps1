#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Out=Join-Path $g2Base 'G2_FORMAL_NUMERIC_DRAFT_ADMISSION_ACTUAL_V1.json'
if(Test-Path -LiteralPath $g2Out){throw 'AUDIT_ALREADY_RECORDED'}
$g2Bytes=[IO.File]::ReadAllBytes((Join-Path $g2Base 'G2_NATIVE_FORMAL_AUTHORITY_BUILD_V2\G2FormalNativeAuthorityV2.dll'))
$g2Sha=[Security.Cryptography.SHA256]::Create()
try{$g2Hash=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()}finally{$g2Sha.Dispose()}
if($g2Bytes.Length -ne 62976 -or $g2Hash -cne '855c8b26f5f8f77e928c46f1828e7fa6da1d65c5d92aa3ca3c6a9ba899e0568f'){throw 'DLL_CHANGED'}
$g2Assembly=[Reflection.Assembly]::Load($g2Bytes);$g2Type=$g2Assembly.GetType('G2FormalNativeAuthorityV2',$true)
$g2AdmissionType=$g2Type.GetNestedType('Admission');$g2BindingType=$g2Type.GetNestedType('Binding')
$g2Rows=New-Object 'System.Collections.Generic.List[object]'
foreach($g2Version in @(6,7)){
 $g2Draft=Join-Path $g2Base ('G2_NATIVE_INPUT_DRAFT_V'+$g2Version)
 $g2Manifest=Get-Content -LiteralPath (Join-Path $g2Draft 'manifest.json') -Raw|ConvertFrom-Json
 $g2Policy=Get-Content -LiteralPath (Join-Path $g2Draft 'policy_template.json') -Raw|ConvertFrom-Json
 $g2Admission=[Activator]::CreateInstance($g2AdmissionType)
 # Synthetic true flags isolate path-format behavior; source approval stays false.
 foreach($g2Field in @('Approved','FullG4','FullBH','AllR1R8','RemainingOneAttempt','AllOwnersPriced')){$g2AdmissionType.GetField($g2Field).SetValue($g2Admission,$true)}
 $g2Admission.ControlRoot=[string]$g2Manifest.root_control_root;$g2Admission.ControlId='1'*48;$g2Admission.InputDirectoryId='2'*48
 $g2Admission.ManifestSha='3'*64;$g2Admission.ManifestId='3'*48;$g2Admission.RootId=[string]$g2Manifest.root_immutable_file_id
 $g2Admission.EntrySourceSha='7d87222d8880a0ab2599de5b96d36398039ebcafa96b442be5f7526771734400'
 $g2Admission.ManifestBytes=[UInt64]([IO.FileInfo]::new((Join-Path $g2Draft 'manifest.json')).Length);$g2Admission.RootBytes=[UInt64]$g2Manifest.root_entry.bytes;$g2Admission.AuthoritativeEpoch=1
 $g2Admission.FinalDocuments=[Array]::CreateInstance($g2BindingType,3)
 $g2Refs=@($g2Manifest.joint_proof,$g2Policy.runtime_certificate,$g2Policy.capacity_certificate)
 for($g2Index=0;$g2Index -lt 3;$g2Index++){
  $g2Binding=[Activator]::CreateInstance($g2BindingType);$g2Binding.Path=[string]$g2Refs[$g2Index].path;$g2Binding.Sha=[string]$g2Refs[$g2Index].sha256;$g2Binding.Bytes=[UInt64]$g2Refs[$g2Index].bytes;$g2Binding.Id=([string]($g2Index+5))*48
  $g2Admission.FinalDocuments[$g2Index]=$g2Binding
 }
 $g2Args=[object[]]::new(1);$g2Args[0]=$g2Admission;$g2Accepted=$false;$g2Issue=$null
 try{$g2Value=$g2Type.GetMethod('ValidateAdmission').Invoke($null,$g2Args);$g2Accepted=([string]$g2Value).StartsWith('SHAPES_AND_FLAGS_ONLY')}catch{$g2Issue=$_.Exception.GetBaseException().Message}
 if($g2Version -eq 6 -and ($g2Accepted -or $g2Issue -cne 'FORMAL_CONTROL_ORDINAL')){throw 'EXPECTED_OLD_DRAFT_ORDINAL_REJECTION'}
 if($g2Version -eq 7 -and -not $g2Accepted){throw 'EXPECTED_NUMERIC_DRAFT_SHAPE_ACCEPTANCE'}
 $g2Rows.Add([ordered]@{version=$g2Version;control_root=$g2Admission.ControlRoot;shape_accepted=$g2Accepted;issue=$g2Issue;source_approved=$g2Manifest.approved;identity_fields='SYNTHETIC_SHAPE_ONLY'})
}
$g2Calls=[int]$g2Type.GetMethod('ReadExplicitCallCount').Invoke($null,@())
$g2Attempted=[bool]$g2Type.GetMethod('ReadAttempted').Invoke($null,@())
if($g2Calls -ne 0 -or $g2Attempted){throw 'PURE_VALIDATOR_TOUCHED_NATIVE_RUN'}
$g2Result=[ordered]@{schema='g2-actual-pure-validator-numeric-draft/1';state='PASS_PATH_SHAPES_ONLY';rows=$g2Rows;explicit_class_PInvoke_calls=$g2Calls;attempted=$g2Attempted;Run_calls=0;formal_Native_starts=0;actual_identity_qualified=$false;full_R1_R8=$false;G2_GOAL_COMPLETED=$false}
$g2Output=[Text.UTF8Encoding]::new($false).GetBytes(($g2Result|ConvertTo-Json -Depth 8))
$g2File=[IO.FileStream]::new($g2Out,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$g2File.Write($g2Output,0,$g2Output.Length);$g2File.Flush($true)}finally{$g2File.Dispose()}
$g2Result|ConvertTo-Json -Depth 8
